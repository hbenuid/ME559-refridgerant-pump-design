"""WEG 00236ET3E56C-S, the motor of D35, seated on the team's motor adapter. Shared by pump_running.py and motor_fit.py.

The STEP is WEG's, downloaded from AutomationDirect on 2026-12-01 and kept as received in cad/vendor/. The motor is set
on the adapter by its C-face:

- its 4.500 in pilot on the shaft axis, and the flat face the pilot stands on against the adapter's motor face;
- feet down (-Z in the assembly), so its 3/8-16 holes sit at 45°, 135°, 225° and 315°, where the adapter's holes are.

The pilot and mounting face are found from the motor's geometry, not typed in.
"""
from pathlib import Path

import build123d as bd
from cad import step
from cad.build123d import leaves

MOTOR_STEP = Path(__file__).resolve().parent / ".." / "vendor" / "00236ET3E56C-S.STEP"
MOTOR_LABEL = "WEG 00236ET3E56C-S"
MOTOR_COLOUR = "#2f5d8a"
PILOT_IN = 4.500             # NEMA 56C pilot (AK)
MM = 25.4


def cylinders(part):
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
    for f, r, d, p in cylinders(motor):
        if abs(r - PILOT_IN * MM / 2) < 0.05 and abs(abs(d[0]) - 1) < 1e-6:
            return p[1], p[2], f.bounding_box().min.X
    raise ValueError("no 4.500 in pilot along X in the motor STEP")


def weg_motor(face_y):
    """The motor's parts, seated on the adapter's motor face at Y = face_y (mm), shaft towards -Y."""
    motor_parts = leaves(step.read(MOTOR_STEP))
    motor = bd.Compound(children=[p.moved(bd.Location()) for p in motor_parts])
    py, pz, face_x = pilot(motor)
    # Motor +X (shaft) -> assembly -Y, motor +Y (up) -> assembly +Z, motor +Z -> assembly -X
    seat = bd.Location(bd.Plane(origin=(0, face_y, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
    place = seat * bd.Location((-face_x, -py, -pz))
    out = []
    for i, p in enumerate(motor_parts):
        placed = p.moved(place)
        placed.label = MOTOR_LABEL if len(motor_parts) == 1 else f"{MOTOR_LABEL} {i + 1}"
        placed.color = MOTOR_COLOUR
        out.append(placed)
    return out
