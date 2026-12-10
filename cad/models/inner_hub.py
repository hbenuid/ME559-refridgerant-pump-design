"""The inner magnet hub refitted to the shaft, shared by the running model and the CFD.

The team's STEP of 2026-12-08 draws the inner magnet hub with a plain 0.700 in bore on the shaft's 0.500 in step,
0.100 in loose all round; the 2026-12-09 one closes the bore to 0.500 in. Neither has a keyway for the 1/8 in hub
key, which stands 0.0625 in above the shaft (CAD check point 2). fit_inner_hub makes the bore 0.500 in (nominal,
line to line; the fit is not set) and cuts a keyway right through the hub, as wide as the key and as deep as its
top, so the key fills it with no gap. ANSI B17.1 hub keyways allow some clearance over the key (check). Onshape
stays the master: the STEP keeps the hub as received.

Used by cad/models/pump_running.py, which draws it, and by the CFD (calcs/cfd_ports.py and the scripts built on it),
which on the 2026-12-08 file would otherwise carry liquid through the loose bore. Units are millimetres, as build123d
reads the STEP.
"""
import math

import build123d as bd

IN = 25.4
HUB_BORE = 0.500 * IN        # inner hub bore, to fit the shaft's 0.500 in step (the 2026-12-08 STEP drew 0.700 in)
KEYWAY_CLEARANCE = 0.0       # hub keyway bottom beyond the hub key's top: none, the key fills the keyway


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
