"""The team's pump assembly (Onshape, 2026-12-09), running.

Reads the assembly STEP in cad/ and adds the mechanism: the shaft, rotor, keys, inner magnet hub and its nut and
washer turn as one; the
outer magnet hub turns with them through the magnetic coupling (1:1, slip ignored); each vane slides in its slot so
its tip stays on the cam ring bore. WEG's motor (cad/vendor/, D35) replaces the team's placeholder block, seated on
the adapter by its C-face, feet down (cad/models/weg_motor.py). The motor is one solid, so only the outer hub turns on the motor side.

The vanes are radial. The 2026-12-03 STEP draws them all pushed in; the 2026-12-08 and 2026-12-09 ones draw four too
deep and two out into the ring. Here each vane is moved along its slot to where its 0.25 in tip radius touches the
ring: the tip centre sits R_bore - r_tip from the ring centre. Ring, rotor and vane sizes are measured
from the STEP, as calcs/cad_check.py measures them.

The inner magnet hub gets the keyway it lacks. The 2026-12-09 STEP draws its bore at 0.500 in, line to line on the
shaft's 0.500 in step (the 2026-12-08 one drew 0.700 in), but with no keyway for the 1/8 in hub key, which stands
0.0625 in above the shaft and so runs into the hub. Here the bore is made 0.500 in (nominal, line to line; the fit is
not set) and a keyway is cut right through the hub, as wide as the key and as deep as its top, so the key fills it
with no gap. ANSI B17.1 hub keyways allow some clearance over the key (check). Onshape stays the master: this shows
the fix for the team, and the hub as received stays in the STEP.

Direction of turn: counterclockwise seen from the front cover (-Y), so the chambers grow on the -X side. That follows
the working assumption of Q34, that the -X housing port is the inlet. Set TURN to +1 to reverse it if the team
says otherwise.

The motion "running" is one revolution in 3 s, 1/180 of real speed (3600 RPM). Two models:

- pump_running: the whole assembly.
- pump_running_open: the front cover, front end plate, front bushing and cover screws left off, to look into the
  pumping element from the front.

Play the motion on each model's page (the view: link the run prints). With --gif, the run also draws one turn of the
open model from the front into docs/figures/pump_running.gif (frames in tmp/, about 10 s).

    cad run cad/models/pump_running.py [--gif]
"""
import math
import json
import subprocess
import sys
from pathlib import Path

import build123d as bd
from cad import model, step
from cad.build123d import configuration_sequence, gear_pair, leaves, mechanism_state

from weg_motor import weg_motor

HERE = Path(__file__).resolve().parent
STEP = HERE / ".." / "2026-12-09__Mag_pump_assembly.step"

TURN = -1                    # -1: counterclockwise from the front cover (Q34 working assumption)
REV_SECONDS = 3.0            # one revolution of the animation
STEP_DEG = 2                 # waypoint spacing; linear between them

IN = 25.4
HUB_BORE = 0.500 * IN        # inner hub bore, to fit the shaft's 0.500 in step (the 2026-12-08 STEP drew 0.700 in)
KEYWAY_CLEARANCE = 0.0       # hub keyway bottom beyond the hub key's top: none, the key fills the keyway

ROTATING = {"08 Shaft", "06 Rotor", "15a Rotor Key", "15b Hub Key", "10 Inner Magnet Hub",
            "Hex jam nut 3/8-24", "Type A flat washer 3/8 Narrow"}       # the hub nut and washer: 2026-12-09 on
FRONT = {"02 Front Cover", "03 Front End Plate", "Socket head cap screw with low head 5/16-18 x 1.25"}

COLOURS = {
    "Housing": "#b9bec5",
    "01 Housing": "#b9bec5",
    "02 Front Cover": "#c8ccd2",
    "03 Front End Plate": "#a3aab3",
    "05 Rear End Plate": "#a3aab3",
    "04 Cam Ring": "#6f7883",
    "06 Rotor": "#3f6fb0",
    "07 Vane": "#e8892c",
    "08 Shaft": "#59636e",
    "09 Bushing": "#2f3338",
    "10 Inner Magnet Hub": "#7d5ba6",
    "12 Outer Magnet Hub": "#7d5ba6",
    "11 Containment CAN": "#d6c08a",
    "13 Motor Adapter": "#b9bec5",
    "14 Motor": "#3b4048",
    "15a Rotor Key": "#59636e",
    "15b Hub Key": "#59636e",
}
FASTENER_COLOUR = "#2b2e33"
O_RING_COLOUR = "#1d1f22"


def onshape_name(label):
    """Onshape names reach the file with "_" for spaces and for the point in "1.5"."""
    out = []
    for i, ch in enumerate(label):
        if ch == "_" and 0 < i < len(label) - 1 and label[i - 1].isdigit() and label[i + 1].isdigit():
            out.append(".")
        else:
            out.append(" " if ch == "_" else ch)
    return "".join(out)


def cylinders_along_y(solid):
    """(radius, x, z) of each cylindrical face whose axis runs along Y, in mm."""
    out = []
    for f in solid.faces():
        if f.geom_type != bd.GeomType.CYLINDER:
            continue
        circles = [e for e in f.edges() if e.geom_type == bd.GeomType.CIRCLE]
        if circles and abs(abs(circles[0].normal().Y) - 1) < 1e-6:     # its end circles face Y
            c = circles[0].arc_center
            out.append((circles[0].radius, c.X, c.Z))
    return out


def snap(v):
    return 0.0 if abs(v) < 1e-9 else v


def tip_centre_radius(theta, ring_x, ring_z, reach):
    """Distance from the rotor axis, along the radial line at theta (degrees from +Z towards +X), to the centre of a
    vane tip that touches the ring bore. reach = R_bore - r_tip."""
    ux, uz = math.sin(math.radians(theta)), math.cos(math.radians(theta))
    uc = ux * ring_x + uz * ring_z
    return uc + math.sqrt(reach**2 - (ring_x**2 + ring_z**2) + uc**2)


def on_axis_radii(solid, y0, y1):
    """Radii of the cylindrical faces on the Y axis that lie between y0 and y1, in mm."""
    out = set()
    for f in solid.faces():
        bb = f.bounding_box()
        if f.geom_type != bd.GeomType.CYLINDER or bb.min.Y < y0 - 1e-3 or bb.max.Y > y1 + 1e-3:
            continue
        for e in f.edges():
            if e.geom_type == bd.GeomType.CIRCLE and math.hypot(e.arc_center.X, e.arc_center.Z) < 1e-3:
                out.add(round(e.radius, 4))
    return out


def fit_inner_hub(hub, shaft, key):
    """The inner magnet hub with its bore closed to HUB_BORE and a keyway for the hub key cut right through it.

    The STEP turns the hub, shaft and key together about Y, so the work is done in the hub's own frame and the new hub
    goes back where the STEP puts the old one."""
    home = hub.location.inverse()
    local, key_local, shaft_local = hub.moved(home), key.moved(home), shaft.moved(home)
    bb = local.bounding_box()
    y0, y1 = bb.min.Y, bb.max.Y
    length, mid = y1 - y0, (y0 + y1) / 2
    under = on_axis_radii(shaft_local, y0, y1)
    assert under == {round(HUB_BORE / 2, 4)}, f"shaft under the hub is {sorted(2 * r / IN for r in under)} in"
    old_bore = min(on_axis_radii(local, y0, y1))

    # The key: its radial direction u, its width across w, its top's distance from the axis
    c = key_local.center()
    u = bd.Vector(c.X, 0, c.Z).normalized()
    w = bd.Vector(-u.Z, 0, u.X)
    points = [bd.Vector(v.X, v.Y, v.Z) for v in key_local.vertices()]
    across = [p.dot(w) for p in points]
    width, top = max(across) - min(across), max(p.dot(u) for p in points)
    depth = top + KEYWAY_CLEARANCE

    along_y = bd.Rot(90, 0, 0)
    fill = bd.Pos(0, mid, 0) * along_y * bd.Cylinder(old_bore + 1.0, length)
    bore = bd.Pos(0, mid, 0) * along_y * bd.Cylinder(HUB_BORE / 2, length + 2)
    slot = (bd.Pos(u.X * depth / 2, mid, u.Z * depth / 2) * bd.Rot(0, math.degrees(math.atan2(-u.Z, u.X)), 0)
            * bd.Box(depth, length + 2, width))
    (fitted,) = ((local + fill) - bore - slot).solids()

    assert min(on_axis_radii(fitted, y0, y1)) == round(HUB_BORE / 2, 4), "hub bore is not HUB_BORE"
    shared = fitted & key_local                    # None when nothing is shared
    assert shared is None or shared.volume < 1e-6, "the keyway misses the hub key"
    bottom = max(f.center().dot(u) for f in fitted.faces()                  # the keyway's bottom, from the axis
                 if f.geom_type == bd.GeomType.PLANE and abs(abs(f.normal_at().dot(u)) - 1) < 1e-6)
    assert abs(bottom - top - KEYWAY_CLEARANCE) < 1e-6, f"{(bottom - top) / IN:.4f} in over the hub key"
    fitted = fitted.moved(hub.location)
    fitted.label, fitted.color = hub.label, hub.color
    return fitted


def running_pump(open_front):
    tree = step.read(STEP)
    parts = []
    by_name = {}
    for leaf in leaves(tree):
        name = onshape_name(leaf.label)
        o_ring = name.startswith("O-ring")            # the cover's O-ring, on the front cover's spigot
        if name == "14 Motor" or (open_front and (name in FRONT or o_ring
                                                  or (name == "09 Bushing" and leaf.center().Y < 0))):
            continue                                  # the placeholder motor gives way to WEG's
        leaf.color = O_RING_COLOUR if o_ring else COLOURS.get(name, FASTENER_COLOUR)
        parts.append(leaf)
        by_name.setdefault(name, []).append(leaf)

    def one(name):
        (part,) = by_name[name]
        return part

    housing = one("01 Housing" if "01 Housing" in by_name else "Housing")     # "Housing" in the 2026-12-03 file
    rotor, ring, shaft = one("06 Rotor"), one("04 Cam Ring"), one("08 Shaft")
    drawn_hub = one("10 Inner Magnet Hub")
    hub = fit_inner_hub(drawn_hub, shaft, one("15b Hub Key"))
    parts = [hub if p is drawn_hub else p for p in parts]
    by_name["10 Inner Magnet Hub"] = [hub]
    (motor,) = weg_motor(one("13 Motor Adapter").bounding_box().max.Y)
    parts.append(motor)
    outer_hub = one("12 Outer Magnet Hub")

    # Pumping element, measured
    r_rotor = max(r for r, x, z in cylinders_along_y(rotor) if math.hypot(x, z) < 1e-3)
    r_bore, ring_x, ring_z = max((c for c in cylinders_along_y(ring) if math.hypot(c[1], c[2]) > 1e-3
                                  and c[0] > r_rotor), key=lambda c: c[0])
    vanes = by_name["07 Vane"]
    r_tip, *_ = cylinders_along_y(vanes[0])[0]
    reach = r_bore - r_tip

    # Shaft group turns about Y; the outer hub turns with it through the coupling
    axis = bd.Axis((0, 0, 0), (0, 1, 0))
    shaft_joint = bd.RevoluteJoint("shaft", housing, axis=axis, angular_range=(-360, 360))
    bd.RigidJoint("shaft", shaft, shaft_joint.location)
    shaft_joint.connect_to(shaft.joints["shaft"], angle=0)
    for name in sorted((ROTATING - {"08 Shaft"}) & set(by_name)):
        part = one(name)
        label = "fix_" + name.split()[0]
        bd.RigidJoint(label, shaft, bd.Location())
        bd.RigidJoint(label, part, bd.Location())
        shaft.joints[label].connect_to(part.joints[label])

    motor_joint = bd.RevoluteJoint("motor", motor, axis=axis, angular_range=(-360, 360))
    bd.RigidJoint("motor", outer_hub, motor_joint.location)
    motor_joint.connect_to(outer_hub.joints["motor"], angle=0)

    # Vanes slide along their radial slots; numbered from the top towards +X
    slides = []
    for vane in vanes:
        c = vane.center()
        theta0 = math.degrees(math.atan2(c.X, c.Z)) % 360
        slides.append((theta0, vane))
    slides.sort(key=lambda s: s[0])
    vane_poses = []
    for i, (theta0, vane) in enumerate(slides, start=1):
        _, tx, tz = cylinders_along_y(vane)[0]
        drawn = math.hypot(tx, tz)                    # tip centre radius as the STEP draws it
        u = (snap(math.sin(math.radians(theta0))), 0.0, snap(math.cos(math.radians(theta0))))
        label = f"vane_{i}"
        slide = bd.Axis((tx, 0, tz), u)
        e = math.hypot(ring_x, ring_z)
        # The tip centre runs from reach - e to reach + e; the slide is measured from where the STEP draws the vane,
        # which need not be pushed fully in (the 2026-12-08 and -09 files draw some deeper than the slot, some out)
        guide = bd.LinearJoint(label, rotor, axis=slide,
                               linear_range=(reach - e - drawn - 1.0, reach + e - drawn + 1.0))
        # The STEP places the rotor turned about Y, so the vane's frame takes the rotor's orientation
        bd.RigidJoint(label, vane, rotor.location * bd.Location(guide.relative_axis.position))
        as_built = tip_centre_radius(theta0, ring_x, ring_z, reach) - drawn
        rotor.joints[label].connect_to(vane.joints[label], position=as_built)
        vane_poses.append((label, theta0, drawn))
        vane.label = label

    pump = bd.Compound(children=parts, label="pump")
    gear_pair(pump, "drive", shaft=1.0, motor=1.0)    # the magnetic coupling: synchronous, slip ignored

    def pose(angle):
        values = {"drive": angle}
        for label, theta0, drawn in vane_poses:
            values[label] = tip_centre_radius(theta0 + angle, ring_x, ring_z, reach) - drawn
        return values

    steps = 360 // STEP_DEG
    waypoints = [(REV_SECONDS * k / steps, pose(TURN * STEP_DEG * k)) for k in range(steps + 1)]
    mechanism_state(pump, "quarter_turn", **pose(TURN * 90))
    return configuration_sequence(pump, "running", waypoints, ease="linear")


@model
def pump_running():
    return running_pump(open_front=False)


@model
def pump_running_open():
    return running_pump(open_front=True)


def draw_gif(doc, frames=45):
    """One turn of the open model, from the front, as a looping GIF with its labels."""
    from PIL import Image, ImageDraw, ImageFont

    root = HERE.parent.parent
    tmp = root / "tmp" / "pump_running_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    jobs = [{"input": doc.id, "camera": "front", "jointValues": f"running@{REV_SECONDS * k / frames:.4f}",
             "outputs": [{"path": str(tmp / f"f{k:02d}.png"), "width": 900, "height": 900}]}
            for k in range(frames)]
    (tmp / "jobs.json").write_text(json.dumps(jobs))
    subprocess.run(["cad", "model", "snapshot", "--job", str(tmp / "jobs.json")], check=True, capture_output=True)

    font, small = ImageFont.load_default(size=21), ImageFont.load_default(size=16)
    dark, grey = (40, 44, 52), (90, 96, 106)
    out = []
    for k in range(frames):
        pic = Image.open(tmp / f"f{k:02d}.png").convert("RGB").resize((560, 560), Image.LANCZOS)
        im = Image.new("RGB", (560, 664), (240, 243, 247))
        im.paste(pic, (0, 70))
        d = ImageDraw.Draw(im)
        d.text((12, 10), f"Team CAD {STEP.name[:10]}, seen from the front", fill=dark, font=font)
        d.text((12, 40), "Cover and end plate off. 1/180 speed. Direction assumed (Q34)", fill=grey, font=small)
        d.text((12, 634), "inlet (-X)", fill=dark, font=font)
        d.text((430, 634), "outlet (+X)", fill=dark, font=font)
        out.append(im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    gif = root / "docs" / "figures" / "pump_running.gif"
    out[0].save(gif, save_all=True, append_images=out[1:], duration=int(1000 * REV_SECONDS / frames), loop=0,
                optimize=True)
    print(f"wrote {gif.relative_to(root)}")


if __name__ == "__main__":
    pump_running()
    opened = pump_running_open()
    if "--gif" in sys.argv:
        draw_gif(opened)
