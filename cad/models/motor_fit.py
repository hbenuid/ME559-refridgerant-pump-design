"""The team's pump (Onshape, 2026-11-19) with the WEG 00236ET3E56C-S motor in place of the placeholder block.

The motor is the example model of D35: 2 hp, 2-pole, 56HC frame (C-face and feet), TEFC. Its STEP is WEG's, downloaded
from AutomationDirect on 2026-12-01 and kept as received in cad/vendor/. The placeholder "14 Motor" is left out and
the WEG motor is set on the adapter by its C-face:

- its 4.500 in pilot on the shaft axis, and the flat face the pilot stands on against the adapter's motor face;
- feet down (-Z in the assembly), so its 3/8-16 holes sit at 45°, 135°, 225° and 315°, where the adapter's holes are.

The pilot and mounting face are found from the motor's geometry, not typed in.

With --check, the run also measures the fit and prints a Markdown table quoted in docs/functional-design.md (Motor):
the motor against the adapter, the adapter screws and the outer magnet hub, and its feet against the lowest point of
the pump. The check has been seen to fail on a planted fault (the hub moved 1 in onto the motor).

    cad run cad/models/motor_fit.py [--check]
    cad model interference <id>
"""
import math
import sys
from pathlib import Path

import build123d as bd
from cad import model, step
from cad.build123d import leaves

from pump_running import COLOURS, FASTENER_COLOUR, onshape_name

HERE = Path(__file__).resolve().parent
TEAM_STEP = HERE / ".." / "2026-11-19__Mag_pump_assembly.step"
MOTOR_STEP = HERE / ".." / "vendor" / "00236ET3E56C-S.STEP"
MOTOR_LABEL = "WEG 00236ET3E56C-S"
PILOT_IN = 4.500             # NEMA 56C pilot (AK)
MM = 25.4


def _cylinders(part):
    """(face, radius, axis direction, axis point) of each cylindrical face, in mm."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder

    out = []
    for f in part.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            d, p = c.Axis().Direction(), c.Axis().Location()
            out.append((f, c.Radius(), (d.X(), d.Y(), d.Z()), (p.X(), p.Y(), p.Z())))
    return out


def pilot(motor):
    """The pilot's axis point (y, z) and the mounting face's x, in the motor's own frame (mm). The shaft runs along +X
    and the feet are at -Y in WEG's file."""
    for f, r, d, p in _cylinders(motor):
        if abs(r - PILOT_IN * MM / 2) < 0.05 and abs(abs(d[0]) - 1) < 1e-6:
            return p[1], p[2], f.bounding_box().min.X
    raise ValueError("no 4.500 in pilot along X in the motor STEP")


@model
def pump_weg_motor():
    parts, adapter = [], None
    for leaf in leaves(step.read(TEAM_STEP)):
        name = onshape_name(leaf.label)
        if name == "14 Motor":
            continue
        leaf.color = COLOURS.get(name, FASTENER_COLOUR)
        parts.append(leaf)
        if name == "13 Motor Adapter":
            adapter = leaf
    face_y = adapter.bounding_box().max.Y                    # the adapter's motor face

    motor_parts = leaves(step.read(MOTOR_STEP))
    motor = bd.Compound(children=[p.moved(bd.Location()) for p in motor_parts])
    py, pz, face_x = pilot(motor)
    # Motor +X (shaft) -> assembly -Y, motor +Y (up) -> assembly +Z, motor +Z -> assembly -X
    seat = bd.Location(bd.Plane(origin=(0, face_y, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
    place = seat * bd.Location((-face_x, -py, -pz))
    for i, p in enumerate(motor_parts):
        placed = p.moved(place)
        placed.label = MOTOR_LABEL if len(motor_parts) == 1 else f"{MOTOR_LABEL} {i + 1}"
        placed.color = "#2f5d8a"
        parts.append(placed)
    return bd.Compound(children=parts, label="pump")


# ---------- check ----------

def _solid(x):
    if x is None:
        return None
    return bd.Compound(list(x)) if isinstance(x, list) else x


def _y_holes(part, dia_in):
    """(pitch-circle diameter, angle from +Z towards +X, Y extent) of cylinders of one diameter parallel to Y, off
    the axis, in inches."""
    out = []
    for f, r, d, p in _cylinders(part):
        if abs(2 * r / MM - dia_in) > 0.002 or abs(abs(d[1]) - 1) > 1e-6 or math.hypot(p[0], p[2]) < 1:
            continue
        bb = f.bounding_box()
        out.append((2 * math.hypot(p[0], p[2]) / MM, math.degrees(math.atan2(p[0], p[2])) % 360,
                    bb.min.Y / MM, bb.max.Y / MM))
    return out


def _low_z(part):
    """Lowest point of a part, in inches, from its mesh. WEG's fan cover is an invalid solid whose exact bounding box
    follows the untrimmed surface 0.22 in below the feet, so the mesh is the honest measure here."""
    vertices, _ = part.tessellate(0.01)
    return min(v.Z for v in vertices) / MM


def _band(y0, y1, r0, r1):
    """An annulus about the shaft axis between Y y0 and y1 (mm), radii r0 to r1 (mm)."""
    return bd.Pos(0, (y0 + y1) / 2, 0) * bd.Rot(90, 0, 0) * (bd.Cylinder(r1, y1 - y0) - bd.Cylinder(r0, y1 - y0))


def check():
    pump = pump_weg_motor().shape
    by = {}
    for p in pump.children:
        by.setdefault(onshape_name(p.label), []).append(p)
    (motor,), (adapter,), (hub,) = by[MOTOR_LABEL], by["13 Motor Adapter"], by["12 Outer Magnet Hub"]
    screws = by["Socket head cap screw 3/8-16 x 1"]
    face = adapter.bounding_box(optimal=True).max.Y / MM
    rows = []

    clash = _solid(adapter.intersect(motor))
    rows.append(("Motor against the adapter (pilot and face)", "Shared volume",
                 f"{clash.volume / MM**3:.4f} in³" if clash else "none"))
    m_holes, a_holes = _y_holes(motor, 0.3125), _y_holes(adapter, 0.4062)
    m_holes = [h for h in m_holes if h[3] > face - 1.5]
    a_holes = [h for h in a_holes if h[3] > face - 0.6]
    fmt = lambda hs: (f"{len({round(h[1]) for h in hs})} on {sum(h[0] for h in hs) / len(hs):.3f} in, at "
                      + ", ".join(f"{a:.0f}°" for a in sorted({round(h[1]) for h in hs})))
    rows.append(("Motor's tapped holes (0.3125 in tap drill)", "Count, circle, angles", fmt(m_holes)))
    rows.append(("Adapter's clearance holes (0.406 in)", "Count, circle, angles", fmt(a_holes)))
    hole_depth = max(h[3] for h in m_holes) - face
    reach = max(s.bounding_box(optimal=True).max.Y / MM for s in screws if s.center().Y / MM > face - 1) - face
    rows.append(("Adapter screws 3/8-16 × 1 into the motor", "Thread engagement; drilled depth",
                 f"{reach:.3f} in ({reach / 0.375:.2f} × diameter); {hole_depth:.3f} in"))

    tip = motor.bounding_box(optimal=True).min.Y / MM
    bore = [f for f, r, d, p in _cylinders(hub) if abs(2 * r / MM - 0.625) < 0.002]
    b0, b1 = min(f.bounding_box().min.Y for f in bore) / MM, max(f.bounding_box().max.Y for f in bore) / MM
    rows.append(("Motor shaft beyond the mounting face", "Length", f"{face - tip:.3f} in"))
    rows.append(("Motor shaft in the outer hub's 0.625 in bore", "Engaged length; tip to the bore's inner end",
                 f"{b1 - tip:.3f} in; {tip - b0:.3f} in"))
    key = _solid(hub.intersect(motor))
    if key:
        kb = key.bounding_box(optimal=True)
        rows.append(("Motor's shaft key against the outer hub", "Shared volume; width × length",
                     f"{key.volume / MM**3:.4f} in³; {kb.size.X / MM:.3f} × {kb.size.Y / MM:.3f} in"))
    else:
        rows.append(("Motor's shaft key against the outer hub", "Shared volume", "none"))
    hub_face = hub.bounding_box(optimal=True).max.Y / MM
    near = _solid(motor.intersect(_band(hub_face * MM, face * MM + 1, 0.35 * MM, 2.0 * MM)))
    rows.append(("Outer hub's end face to the motor (off the shaft)", "Axial gap",
                 f"{near.bounding_box(optimal=True).min.Y / MM - hub_face:.3f} in"))

    feet = _low_z(motor)
    low_name, low = min(((n, min(_low_z(p) for p in ps)) for n, ps in by.items() if n != MOTOR_LABEL),
                        key=lambda t: t[1])
    rows.append(("Motor feet below the shaft axis", "Depth", f"{-feet:.3f} in"))
    rows.append((f"Lowest pump part ({low_name})", "Depth below the axis; below the feet",
                 f"{-low:.3f} in; {feet - low:.3f} in"))

    print(f"### WEG 00236ET3E56C-S on the team's adapter (motor face at Y = {face:.3f} in)\n")
    print("| Item | Measure | Value |")
    print("|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print()


if __name__ == "__main__":
    pump_weg_motor()
    if "--check" in sys.argv:
        check()
