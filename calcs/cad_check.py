"""Check the team's CAD against the design docs.

Reads the Onshape assembly snapshot in cad/ and measures the parts that set how the pump works: rotor, cam ring,
vanes, side gaps, kidney ports, under-vane grooves, draft on the end plates, housing ports, bushings, containment can,
magnetic coupling and motor face. From those sizes it works out the eccentricity, the swept volume and flow
(calcs/displacement.py), the containment can's stress at the design pressure (calcs/pressure_cases.py), which parts
share volume, whether each bolted joint has a screw in every hole, and how tight each dowel sits in its holes.

For the sand-cast parts (housing, front cover, motor adapter: docs/manufacturing.md, process routes) it lists the
draft on every wall along the pull (Y), which way each wall draws, the walls with no draft, and the radius of every
round, to set against the team's casting rules. It also measures the front cover's O-ring gland: squeeze, stretch,
groove fill and where the O-ring sits in its groove; the motor adapter's pilot bore, its draft and its fit on the
motor's spigot, and whether its face at the housing joint is a whole ring or cut into pads by the side windows; and
the inner hub's seat and nut: how far the hub stands proud of its shaft step, the thread left
past the nut and the room to the can end.

Parts are found by their Onshape names, with or without the leading part number, and features by their geometry. The
shaft axis is Y and the rotor centre is at X = Z = 0. Angles are measured from +Z (the top, where the rotor comes
closest to the ring) towards +X. Ports and grooves are measured where the end plate meets the ring and rotor (its
sealing face), so draft on their walls doesn't move them.

The can stresses are thin-shell and flat-plate hand formulas (Roark, Table 11.2 cases 10a and 10b), not FEA.

Prints Markdown tables quoted in docs/functional-design.md (CAD check). Takes about a minute. With --parts, it also
compares the team's parts-only export with the assembly, part by part. With --swap, it measures the assembly with
each part that a later parts-only export has changed put in its place, for an export that comes without its assembly.
With --against, it compares the assembly with another snapshot, part by part: volume, place, and the total area of
each plane, cylinder, cone and torus by size and place, so a redesign shows and a re-export doesn't.

It reads both of Onshape's STEP writers (load()): the older one, and the newer one of the later export of 2026-12-21,
which names its parts differently and splits some round faces at their seams.

    uv run calcs/cad_check.py [assembly.step] [--parts parts.step] [--swap parts.step] [--against assembly.step]
"""
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import build123d as bd
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Sphere, GeomAbs_Torus
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_AsciiString, TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.TopAbs import TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.collections import Sequence_TDF_Label

from displacement import ROTOR_DIA_IN, gpm, single_lobe_in3
from pressure_cases import DESIGN_PSIG
from vane_pocket_model import SLOT_GAP_IN

# The assembly as handed in (D51): the 2026-12-10 snapshot, exported again that day
STEP = Path(__file__).resolve().parent.parent / "submission" / "CAD Models (STEP)" / "Mag_pump_assembly.step"
CAST = ("01 Housing", "02 Front Cover", "13 Motor Adapter")    # sand cast (docs/manufacturing.md, process routes)
WALL = math.sin(math.radians(15))    # a face whose normal is within 15° of square to the pull (Y) is a wall
ROUND_MAX = 0.6                      # in: a part-cylinder smaller than this is a round, not a feature
MM = 25.4                    # build123d works in mm; everything printed is in inches
TOL = 1e-4                   # in, for matching radii and positions
SLIP_RPM = 3450              # a 2-pole induction motor under load (Q4)
POISSON = 0.3                # steel
YIELD_316_PSI = 30_000       # 316 stainless, annealed: ASTM A240 minimum yield (check)
NEMA_56C = {"pilot (AK)": 4.500, "bolt circle (AJ)": 5.875, "shaft (U)": 0.625}   # NEMA MG 1 (check)
# Model reference pump and its smallest passing size (docs/functional-design.md, vane-pocket model)
REFERENCE = "e = 0.05 in, L = 1.0 in, 8 vanes: 14.1 GPM"
MODEL_SIDE_GAP_IN = 0.0005


# ---------- geometry helpers ----------

def angle(x, z):
    """Degrees from +Z towards +X, 0-360."""
    return math.degrees(math.atan2(x, z)) % 360


def apart(solid, least=0.05):
    """Distances between parallel flat walls along Y (slots, keyways), more than `least` in apart."""
    walls = [(f, n) for f, n in planes(solid) if abs(n[1]) < 1e-6]
    out = []
    for i, (f, n) in enumerate(walls):
        for g, k in walls[i + 1:]:
            if abs(n[0] * k[0] + n[2] * k[2]) > 0.9999:
                d = abs((g.center().X - f.center().X) * n[0] + (g.center().Z - f.center().Z) * n[2]) / MM
                if d > least:
                    out.append(d)
    return out


def ybox(solid):
    bb = solid.bounding_box()
    return bb.min.Y / MM, bb.max.Y / MM


def cylinders(solid, cones_at=None):
    """Cylindrical faces. With cones_at (a Y in inches), drafted walls too: cones along Y, with their radius at
    that Y."""
    out = []
    for f in solid.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            r = c.Radius() / MM
        elif s.GetType() == GeomAbs_Cone and cones_at is not None:
            c = s.Cone()
            if abs(c.Axis().Direction().Y()) < 0.999:
                continue
            v = (cones_at - c.Location().Y() / MM) * c.Axis().Direction().Y()   # along the cone's axis
            r = c.RefRadius() / MM + v * math.tan(c.SemiAngle())
        else:
            continue
        d, p = c.Axis().Direction(), c.Axis().Location()
        bb, cen = f.bounding_box(), f.center()
        along_y, along_x = abs(d.Y()) > 0.999, abs(d.X()) > 0.999
        out.append({
            "r": r,
            "along_y": along_y,
            "along_x": along_x,
            "oblique": not (along_y or along_x or abs(d.Z()) > 0.999),
            "x": p.X() / MM if along_y else None,     # axis position, for cylinders along Y
            "z": p.Z() / MM if along_y else None,
            "ay": p.Y() / MM if along_x else None,    # axis position, for cylinders along X
            "az": p.Z() / MM if along_x else None,
            "x0": bb.min.X / MM,
            "x1": bb.max.X / MM,
            "y0": bb.min.Y / MM,
            "y1": bb.max.Y / MM,
            "span": math.degrees(s.LastUParameter() - s.FirstUParameter()),
            "mid": angle(cen.X, cen.Z),
            "cx": cen.X / MM,
        })
    return out


def sealing_face(plate, y):
    """The end plate's flat face at Y = y that closes the ring and rotor: the largest face there."""
    return max((f for f, n in planes(plate) if abs(n[1]) > 0.999 and abs(f.center().Y / MM - y) < TOL),
               key=lambda f: f.area)


def face_arcs(face):
    """Circular edges of a face, with the same keys as cylinders() for the ones that matter here."""
    out = []
    for e in face.edges():
        c = BRepAdaptor_Curve(e.wrapped)
        if c.GetType() != GeomAbs_Circle:
            continue
        circ, t0, t1 = c.Circle(), c.FirstParameter(), c.LastParameter()
        p, mid = circ.Location(), c.Value((t0 + t1) / 2)
        out.append({"r": circ.Radius() / MM, "along_y": True, "x": p.X() / MM, "z": p.Z() / MM,
                    "span": math.degrees(t1 - t0), "mid": angle(mid.X(), mid.Z())})
    return out


def on_axis(c):
    return c["along_y"] and math.hypot(c["x"], c["z"]) < TOL


def planes(solid):
    for f in solid.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Plane:
            n = s.Plane().Axis().Direction()
            yield f, (n.X(), n.Y(), n.Z())


def arcs(faces):
    """Arc faces as (start, end, span) in degrees, sorted by start."""
    out = []
    for c in faces:
        if c["span"] < 359:
            out.append(((c["mid"] - c["span"] / 2) % 360, (c["mid"] + c["span"] / 2) % 360, c["span"]))
    return sorted(out)


def join(arc_list, gap):
    """Arcs at one radius joined across gaps narrower than `gap` degrees, such as a notch cut through a port's edge."""
    out = list(arc_list)
    i = 0
    while len(out) > 1 and i < len(out):
        (s0, e0, w0), (s1, e1, w1) = out[i], out[(i + 1) % len(out)]
        between = (s1 - e0) % 360
        if between < gap:
            out[i] = (s0, e1, w0 + between + w1)
            del out[(i + 1) % len(out)]
            out.sort()
            i = 0
        else:
            i += 1
    return out


def lands(arc_list):
    """Gaps between consecutive arcs, as (centre, width) in degrees."""
    out = []
    for (s0, e0, _), (s1, _, _) in zip(arc_list, arc_list[1:] + arc_list[:1]):
        width = (s1 - e0) % 360
        out.append(((e0 + width / 2) % 360, width))
    return out


def covers(arc, a):
    start, _, span = arc
    return (a - start) % 360 <= span


def side(a):
    return "+X" if 0 < a < 180 else "−X"


def base(name):
    """A part name without its leading Onshape part number: "01 Housing" and "Housing" are both "Housing"."""
    return re.sub(r"^\d+[a-z]? ", "", name)


def named(parts, name):
    return [s for n, ss in parts.items() if base(n) == base(name) for s in ss]


def one(parts, name):
    found = named(parts, name)
    if len(found) != 1:
        raise ValueError(f"expected one {name!r}, found {len(found)}")
    return found[0]


UNNAMED = {"", "0", "COMPOUND"}   # what a part is called when its name hasn't come through


def solid_names(path):
    """For each shape representation in a STEP file that holds solids directly, the names of its solids in file order.

    Onshape's newer export (HOOPS Exchange, the later export of 2026-12-21) names every product "0" and lists each
    part used once as a bare solid in the assembly's own shape representation. Their names are only on the
    MANIFOLD_SOLID_BREP entities, which the STEP reader keeps in that order."""
    text = Path(path).read_text(errors="replace")
    entities = dict(re.findall(r"#(\d+)\s*=\s*(.*?);\s*(?=#\d+\s*=|ENDSEC)", text, re.S))
    breps = {k: re.match(r"MANIFOLD_SOLID_BREP\s*\(\s*'([^']*)'", v).group(1)
             for k, v in entities.items() if v.startswith("MANIFOLD_SOLID_BREP")}
    out = []
    for v in entities.values():
        if re.match(r"(ADVANCED_BREP_)?SHAPE_REPRESENTATION\s*\(", v):
            items = re.match(r"[A-Z_]+\s*\(\s*'[^']*'\s*,\s*\(([^)]*)\)", v).group(1)
            names = [breps[i] for i in re.findall(r"#(\d+)", items) if i in breps]
            if len(names) > 1:
                out.append(names)
    return out


def merged(solid):
    """The solid with the faces that lie on one surface joined into one face. Onshape's newer export splits some
    round faces at their seams (the vane tip, the under-vane grooves, many rounds), which the measurements below would
    otherwise count as two."""
    unify = ShapeUpgrade_UnifySameDomain(solid.wrapped, True, True, False)
    unify.Build()
    return bd.Shape.cast(unify.Shape())


def load(path):
    """Every solid of an assembly STEP, placed, by part name.

    A part takes the name of its product; where Onshape's newer export calls that "0", the name of its instance; and
    where it gathers parts into one unnamed compound, the names of solid_names() in order. Faces split by the export
    are joined (merged())."""
    doc = TDocStd_Document(TCollection_ExtendedString("XCAF"))
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.ReadFile(str(path))
    reader.Transfer(doc)
    lists = None

    def label_name(label):
        attr = TDataStd_Name()
        if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
            name = TCollection_AsciiString(attr.Get()).ToCString()
            return "" if name.startswith("=>[") else name    # the reader's own name for a nameless instance
        return ""

    def walk(labels, loc, parts):
        nonlocal lists
        for i in range(1, labels.Length() + 1):
            label, ref = labels.Value(i), TDF_Label()
            if not XCAFDoc_ShapeTool.GetReferredShape_s(label, ref):
                ref = label
            here = loc * XCAFDoc_ShapeTool.GetLocation_s(label)
            name = label_name(ref)
            if name in UNNAMED:
                name = label_name(label)
            if XCAFDoc_ShapeTool.IsAssembly_s(ref):
                children = Sequence_TDF_Label()
                XCAFDoc_ShapeTool.GetComponents_s(ref, children)
                walk(children, here, parts)
                continue
            solids = bd.Shape.cast(XCAFDoc_ShapeTool.GetShape_s(ref).Moved(here)).solids()
            if name in UNNAMED and len(solids) > 1:
                lists = solid_names(path) if lists is None else lists
                names = next((n for n in lists if len(n) == len(solids)), None)
                if names is None:
                    raise ValueError(f"{Path(path).name}: no names for a compound of {len(solids)} solids")
                pairs = zip(names, solids)
            else:
                pairs = ((name, s) for s in solids)
            for raw, solid in pairs:
                solid = merged(solid)
                # Spaces, brackets and points become "_" as build123d writes them, then the points between digits
                # come back, so names read as they did from the older exports: "... dowel pin 3/16 x 1.5"
                label = raw.translate(str.maketrans(" .()", "____"))
                clean = re.sub(r"(?<=\d)_(?=\d)", ".", label).replace("_", " ")
                solid.label = label
                parts[" ".join(clean.split())].append(solid)

    free = Sequence_TDF_Label()
    tool.GetFreeShapes(free)
    parts = defaultdict(list)
    walk(free, TopLoc_Location(), parts)
    return dict(parts)


# ---------- measurements ----------

def pumping_element(parts):
    rotor, ring = one(parts, "06 Rotor"), one(parts, "04 Cam Ring")
    front, rear = one(parts, "03 Front End Plate"), one(parts, "05 Rear End Plate")
    m = {}
    m["r_rotor"] = max(c["r"] for c in cylinders(rotor) if on_axis(c))
    assert abs(2 * m["r_rotor"] - ROTOR_DIA_IN) < 1e-3, "rotor diameter is not the 3.1 in of D5"
    ry0, ry1 = ybox(rotor)
    m["L_rotor"] = ry1 - ry0
    root = [c for c in cylinders(rotor) if c["along_y"] and not on_axis(c)]
    m["slot_root_holes"] = len(root)
    m["slot_root_d"] = 2 * root[0]["r"]
    m["slot_root_radius"] = sum(math.hypot(c["x"], c["z"]) for c in root) / len(root)

    bore = max((c for c in cylinders(ring) if c["along_y"] and not on_axis(c) and c["r"] > m["r_rotor"]),
               key=lambda c: c["r"])
    m["r_bore"] = bore["r"]
    m["e"] = math.hypot(bore["x"], bore["z"])
    m["ring_centre_angle"] = angle(bore["x"], bore["z"])
    gy0, gy1 = ybox(ring)
    m["ring_t"] = gy1 - gy0
    m["seal_gap"] = m["r_bore"] - m["e"] - m["r_rotor"]
    m["max_protrusion"] = m["r_bore"] + m["e"] - m["r_rotor"]

    # end plates must close the ring faces, and their port edges follow the ring bore where they meet it
    assert abs(ybox(front)[1] - gy0) < 1e-5 and abs(ybox(rear)[0] - gy1) < 1e-5, "end plates don't touch the ring"
    m["face_y"] = {"front": gy0, "rear": gy1}
    for plate, y in ((front, gy0), (rear, gy1)):
        edge = [c for c in face_arcs(sealing_face(plate, y)) if abs(c["r"] - m["r_bore"]) < TOL]
        assert edge and all(abs(math.hypot(c["x"], c["z"]) - m["e"]) < TOL for c in edge), "ports don't follow bore"
    m["gap_front"] = ry0 - gy0
    m["gap_rear"] = gy1 - ry1

    vanes = named(parts, "07 Vane")
    m["z"] = len(vanes)
    v = vanes[0]
    big = sorted(((f, n) for f, n in planes(v) if abs(n[1]) < 0.5), key=lambda fn: fn[0].area)[-2:]
    n = big[1][1]
    c0, c1 = big[0][0].center(), big[1][0].center()
    m["t_vane"] = abs((c1.X - c0.X) * n[0] + (c1.Y - c0.Y) * n[1] + (c1.Z - c0.Z) * n[2]) / MM
    tip = cylinders(v)[0]
    m["r_tip"] = tip["r"]
    d = (-n[2], 0.0, n[0])                       # along the vane, in the XZ plane
    proj = [(p.X * d[0] + p.Z * d[2]) / MM for p in v.vertices()]
    ax = tip["x"] * d[0] + tip["z"] * d[2]
    if ax < sum(proj) / len(proj):
        proj, ax = [-p for p in proj], -ax
    m["h_vane"] = max(max(proj), ax + m["r_tip"]) - min(proj)
    vy0, vy1 = ybox(v)
    m["L_vane"] = vy1 - vy0
    m["vane_angle"] = math.degrees(2 * math.asin(m["t_vane"] / (2 * m["r_rotor"])))   # a vane's width at the rim
    m["slot_w"] = min(apart(rotor))
    m["vane_end_gap"] = (m["ring_t"] - m["L_vane"]) / 2
    m["pitch"] = 360 / m["z"]

    m["swept"] = single_lobe_in3(m["e"], m["L_rotor"], z=m["z"], t=m["t_vane"])
    m["gpm"] = gpm(m["swept"])
    m["gpm_slip"] = gpm(m["swept"], SLIP_RPM)
    return m


def plate_porting(plate, r_rotor, face_y, vane_angle):
    """Kidney ports (arcs at the rotor radius) and under-vane groove (shallow arcs inside it) of one end plate, as they
    meet its sealing face. The groove's spans come from its inner edge, which the notches to the ports don't break."""
    edges = [c for c in face_arcs(sealing_face(plate, face_y)) if on_axis(c)]
    ports = join(arcs([c for c in edges if abs(c["r"] - r_rotor) < TOL]), vane_angle)    # a notch is no land
    groove = [c for c in edges if 0.6 < c["r"] < r_rotor - 0.1]
    r_out = max(c["r"] for c in groove)
    r_in = min(c["r"] for c in groove)
    walls = [c for c in cylinders(plate, cones_at=face_y)
             if on_axis(c) and abs(c["r"] - r_out) < TOL and c["y1"] - c["y0"] < 0.1]
    return ports, arcs([c for c in groove if abs(c["r"] - r_in) < TOL]), r_in, r_out, walls[0]["y1"] - walls[0]["y0"]


def port_lands(plate, face_y, ports, m):
    """Each land between two ports at the sealing face, as (centre, width, width left between the tips of any relief
    notches cut into it from the ports). A notch shows as face corners inside the land, out by the rotor's rim."""
    face = sealing_face(plate, face_y)
    corners = [(math.hypot(v.X, v.Z) / MM, angle(v.X, v.Z)) for v in face.vertices()]
    r_lo, r_hi = m["r_rotor"] - 0.05, m["r_bore"] + m["e"] + TOL
    out = []
    for (_, e0, _), (s1, _, _) in zip(ports, ports[1:] + ports[:1]):
        width = (s1 - e0) % 360
        inside = [(a - e0) % 360 for r, a in corners if r_lo < r < r_hi and 1e-3 < (a - e0) % 360 < width - 1e-3]
        from_a = max([d for d in inside if d < width / 2], default=0.0)
        from_b = max([width - d for d in inside if d >= width / 2], default=0.0)
        out.append(((e0 + width / 2) % 360, width, width - from_a - from_b))
    return out


def plate_draft(plate, face_y, m, r_groove_out):
    """Draft of every port, groove and notch wall that meets the sealing face, as (kind, angle, draft in degrees).
    The plate's rim, the bushing bore and the dowel holes are left out."""
    rim = max(c["r"] for c in cylinders(plate) if on_axis(c))
    out = []
    for f in plate.faces():
        bb = f.bounding_box()
        if min(abs(bb.min.Y / MM - face_y), abs(bb.max.Y / MM - face_y)) > TOL:
            continue
        s = BRepAdaptor_Surface(f.wrapped)
        kind = s.GetType()
        if kind == GeomAbs_Plane:
            n = s.Plane().Axis().Direction()
            if abs(n.Y()) > 0.999:
                continue
            draft = math.degrees(math.asin(min(1.0, abs(n.Y()))))
        elif kind in (GeomAbs_Cylinder, GeomAbs_Cone):
            c = s.Cylinder() if kind == GeomAbs_Cylinder else s.Cone()
            p, r = c.Axis().Location(), c.Radius() if kind == GeomAbs_Cylinder else c.RefRadius()
            off = math.hypot(p.X(), p.Z()) / MM
            if (off < TOL and (r / MM > rim - TOL or r / MM < 0.6)) or off > m["e"] + TOL:
                continue
            draft = 0.0 if kind == GeomAbs_Cylinder else abs(math.degrees(c.SemiAngle()))
        else:
            continue
        cen = f.center()
        rc = math.hypot(cen.X, cen.Z) / MM
        where = "groove" if rc < r_groove_out + TOL else "port" if rc > m["r_rotor"] - 0.05 else "notch"
        out.append((where, round(angle(cen.X, cen.Z)), round(draft, 1)))
    return sorted(out)


def porting(parts, m):
    plates = {"front": one(parts, "03 Front End Plate"), "rear": one(parts, "05 Rear End Plate")}
    front, rear = (plate_porting(plates[k], m["r_rotor"], m["face_y"][k], m["vane_angle"])
                   for k in ("front", "rear"))
    flat = lambda p: [round(x, 1) for arc in p[0] + p[1] for x in arc] + [round(x, 4) for x in p[2:]]
    assert flat(front) == flat(rear), "front and rear end plates are ported differently"
    ports, g_arcs, r_in, r_out, depth = front
    seal = [port_lands(plates[k], m["face_y"][k], ports, m) for k in ("front", "rear")]
    assert [[round(x, 1) for x in land] for land in seal[0]] == [[round(x, 1) for x in land] for land in seal[1]], \
        "front and rear end plates are notched differently"
    seal = seal[0]
    draft = [plate_draft(plates[k], m["face_y"][k], m, r_out) for k in ("front", "rear")]
    assert draft[0] == draft[1], "front and rear end plates are drafted differently"
    housing = one(parts, "01 Housing")
    hc = cylinders(housing)
    # the rear flange's front face: the frontmost flat face square to Y that reaches out to the housing's widest point,
    # less the rounds on the ears' edges
    hb = housing.bounding_box()
    reach = max(hb.max.X, -hb.min.X, hb.max.Z, -hb.min.Z) / MM - 0.25
    flange_y = min(f.center().Y / MM for f, n in planes(housing) if abs(n[1]) > 0.999 and max(
        f.bounding_box().max.X, -f.bounding_box().min.X, f.bounding_box().max.Z, -f.bounding_box().min.Z) / MM > reach)
    hports = {}
    for s in ("−X", "+X"):
        faces = [c for c in hc if c["along_x"] and (c["cx"] < 0) == (s == "−X")]
        through = [c for c in faces if c["span"] > 359 and math.hypot(c["ay"], c["az"]) < TOL]   # bore, spot face
        bore = min(through, key=lambda c: c["r"])
        steps = sorted({round(2 * c["r"], 4) for c in through})
        boss = 2 * max(c["r"] for c in faces)
        mouth = max(abs(c["x0"] if s == "−X" else c["x1"]) for c in through)     # the port's outer end
        ends = [f for f, n in planes(housing) if abs(n[0]) > 0.999 and (f.center().X < 0) == (s == "−X")
                and abs(abs(f.center().X) / MM - mouth) < 0.05]                  # the boss face round it
        end = max(ends, key=lambda f: abs(f.center().X))
        eb = end.bounding_box()
        hports[s] = (steps, boss, bore["x1"] - bore["x0"], abs(end.center().X) / MM, eb.min.Y / MM, eb.max.Y / MM)
    drains = [c for c in hc if c["oblique"] and c["span"] > 359]       # drilled holes, not rounds
    return {
        "ports": ports, "seal": seal, "groove_arcs": g_arcs, "groove_lands": lands(g_arcs),
        "groove_r": (r_in, r_out), "groove_depth": depth, "draft": draft[0],
        "housing_ports": hports, "flange_y": flange_y,
        "drains": (len(drains), 2 * drains[0]["r"] if drains else 0,
                   min(c["y0"] for c in drains) if drains else 0, max(c["y1"] for c in drains) if drains else 0,
                   sorted("−X" if c["cx"] < 0 else "+X" for c in drains)),
    }


def drive(parts):
    m = {}
    bushings = named(parts, "09 Bushing")
    bc = cylinders(bushings[0])
    m["bushings"] = len(bushings)
    m["bush_bore"] = 2 * min(c["r"] for c in bc)
    m["bush_od"] = sorted({round(2 * c["r"], 4) for c in bc})[1:]
    by0, by1 = ybox(bushings[0])
    m["bush_len"] = by1 - by0
    centres = sorted(sum(ybox(b)) / 2 for b in bushings)
    m["bush_span"] = centres[-1] - centres[0]
    shaft = one(parts, "08 Shaft")
    journal = max(c["r"] for c in cylinders(shaft) if on_axis(c) and c["r"] <= m["bush_bore"] / 2)
    m["journal"] = 2 * journal
    m["bush_clearance"] = m["bush_bore"] - m["journal"]
    steps = []                                         # (dia, y0, y1) front to rear, split faces joined
    for c in sorted((c for c in cylinders(shaft) if on_axis(c)), key=lambda c: c["y0"]):
        if steps and abs(steps[-1][0] - 2 * c["r"]) < TOL and c["y0"] - steps[-1][2] < 0.01:
            steps[-1] = (steps[-1][0], steps[-1][1], c["y1"])
        else:
            steps.append((2 * c["r"], c["y0"], c["y1"]))
    m["shaft_steps"] = steps

    can = one(parts, "11 Containment CAN")
    cc = [c for c in cylinders(can) if on_axis(c)]
    tube = [c for c in cc if c["y1"] - c["y0"] > 1.0]
    m["can_ri"], m["can_ro"] = min(c["r"] for c in tube), max(c["r"] for c in tube)
    flange = max(cc, key=lambda c: c["r"])
    m["can_flange_t"] = flange["y1"] - flange["y0"]
    ends = sorted(f.center().Y / MM for f, n in planes(can)
                  if abs(n[1]) > 0.999 and f.bounding_box().size.X / MM / 2 <= m["can_ro"] + TOL)
    m["can_end_t"] = ends[-1] - ends[-2]
    curved = [f for f in can.faces()
              if BRepAdaptor_Surface(f.wrapped).GetType() not in (GeomAbs_Plane, GeomAbs_Cylinder)]
    m["can_flat_end"] = not curved

    inner, outer = one(parts, "10 Inner Magnet Hub"), one(parts, "12 Outer Magnet Hub")
    m["inner_od"] = 2 * max(c["r"] for c in cylinders(inner) if on_axis(c))
    m["inner_y"] = ybox(inner)
    m["inner_bore"] = 2 * min(c["r"] for c in cylinders(inner) if on_axis(c))
    m["hub_seat"], seat_end = next((d, y1) for d, y0, y1 in steps      # the shaft step the hub sits on
                                   if y0 <= m["inner_y"][0] + TOL and y1 >= m["inner_y"][1] - TOL)
    m["hub_proud"] = m["inner_y"][1] - seat_end      # > 0: a nut on the step's end clamps the hub, not the step
    m["hub_keyway"] = any(abs(n[1]) < TOL for _, n in planes(inner))   # a flat wall along Y
    key = one(parts, "15b Hub Key")
    kc = key.center()
    ux, uz = kc.X / math.hypot(kc.X, kc.Z), kc.Z / math.hypot(kc.X, kc.Z)    # the key's radial direction
    m["hub_key_top"] = max(v.X * ux + v.Z * uz for v in key.vertices()) / MM   # its top, from the axis
    obore = min((c for c in cylinders(outer) if on_axis(c) and c["r"] > m["can_ro"]), key=lambda c: c["r"])
    m["outer_bore"] = 2 * obore["r"]
    m["outer_y"] = (obore["y0"], obore["y1"])
    m["gap_inner"] = m["can_ri"] - m["inner_od"] / 2
    m["gap_outer"] = obore["r"] - m["can_ro"]
    m["gap_total"] = obore["r"] - m["inner_od"] / 2
    m["magnet_overlap"] = min(m["inner_y"][1], m["outer_y"][1]) - max(m["inner_y"][0], m["outer_y"][0])
    m["hub_overhang"] = sum(m["inner_y"]) / 2 - centres[-1]
    m["room_inside"] = ends[-2] - m["inner_y"][1]      # inner hub's end face to the can end
    m["room_outside"] = obore["y1"] - ends[-1]         # can end to the bottom of the outer hub's bore
    nut = [(n, s) for n, ss in parts.items() if re.search(r"\bnut\b", n.lower()) for s in ss]
    washer = [(n, s) for n, ss in parts.items() if "washer" in n.lower() for s in ss]
    m["hub_nut"] = None
    if nut:
        ny0, ny1 = ybox(nut[0][1])
        m["hub_nut"] = {"nut": nut[0][0], "washer": washer[0][0] if washer else None,
                        "y0": ybox(washer[0][1])[0] if washer else ny0, "y1": ny1,
                        "thread_past": steps[-1][2] - ny1,      # the shaft's last step is its thread
                        "to_can": ends[-2] - ny1}

    adapter, motor = one(parts, "13 Motor Adapter"), one(parts, "14 Motor")
    m["pilot"] = pilot(adapter, motor)
    ac = cylinders(adapter)
    amid = sum(ybox(adapter)) / 2
    bolts = [c for c in ac if c["along_y"] and not on_axis(c) and c["y0"] > amid]
    m["bolt_circle"] = 2 * sum(math.hypot(c["x"], c["z"]) for c in bolts) / len(bolts)
    m["motor_shaft"] = 2 * min(c["r"] for c in cylinders(motor) if on_axis(c))
    return m


def pilot(adapter, motor):
    """The adapter's pilot bore, the smallest on-axis bore that opens at its motor face: its diameter at the face and
    at the bottom of the bore, its draft, and the motor spigot that enters it, with the diametral clearance between
    them at the tightest point (less than zero: they overlap)."""
    face = ybox(adapter)[1]
    bore = lambda y: 2 * min(c["r"] for c in cylinders(adapter, cones_at=y) if on_axis(c) and abs(c["y1"] - face) < TOL)
    y0 = min((c for c in cylinders(adapter, cones_at=face) if on_axis(c) and abs(c["y1"] - face) < TOL),
             key=lambda c: c["r"])["y0"]
    p = {"face": bore(face), "bottom": bore(y0), "depth": face - y0}
    p["draft"] = math.degrees(math.atan(abs(p["bottom"] - p["face"]) / 2 / p["depth"]))
    a0 = ybox(adapter)[0]
    spigots = [c for c in cylinders(motor) if on_axis(c) and c["r"] > 1.0 and c["y0"] >= a0 and c["y1"] <= face + TOL]
    p["spigot"] = None
    if spigots:
        s = max(spigots, key=lambda c: c["r"])
        p["spigot"] = 2 * s["r"]
        p["spigot_len"] = s["y1"] - s["y0"]
        p["fit"] = min(bore(max(s["y0"], y0)), bore(face)) - p["spigot"]
    return p


def can_stress(m):
    p, t, t_end = DESIGN_PSIG, m["can_ro"] - m["can_ri"], m["can_end_t"]
    r_mean, a = (m["can_ri"] + m["can_ro"]) / 2, m["can_ri"]
    return {
        "p": p, "t": t, "t_end": t_end, "r_mean": r_mean, "a": a,
        "hoop": p * r_mean / t,
        "axial": p * r_mean / (2 * t),
        "flat_clamped": 3 * p * a**2 / (4 * t_end**2),                       # Roark 10b, at the edge
        "flat_simple": 3 * (3 + POISSON) * p * a**2 / (8 * t_end**2),        # Roark 10a, at the centre
        "t_clamped": a * math.sqrt(3 * p / (4 * YIELD_316_PSI)),
        "t_simple": a * math.sqrt(3 * (3 + POISSON) * p / (8 * YIELD_316_PSI)),
        "hemi": p * r_mean / (2 * t_end),
    }


def fasteners(parts):
    """For each screw type: the part it passes through, that part's matching holes and the circle they sit on, the
    screws in them, and the part it threads into: its tap-drill hole, how much of the screw's length lies in that hole,
    and how deep the hole is drilled."""
    cache = {name: [cylinders(s) for s in solids] for name, solids in parts.items()
             if "screw" not in name.lower() and "dowel" not in name.lower()}
    rows = []
    for name, screws in parts.items():
        if "screw" not in name.lower():
            continue
        shank_r = min(c["r"] for c in cylinders(screws[0]) if c["along_y"])
        found = defaultdict(set)
        hole_r, tapped = {}, {}
        for i, s in enumerate(screws):
            sc = next(c for c in cylinders(s) if c["along_y"] and abs(c["r"] - shank_r) < TOL)
            sy0, sy1 = ybox(s)
            for pname, per_solid in cache.items():
                for cyls in per_solid:
                    for h in cyls:
                        if not (h["along_y"] and not on_axis(h) and h["y0"] < sy1 and h["y1"] > sy0
                                and math.hypot(h["x"] - sc["x"], h["z"] - sc["z"]) < 0.005):
                            continue
                        if shank_r < h["r"] <= shank_r + 0.06:
                            found[pname].add(i)
                            hole_r[pname] = (h["r"], h["y0"])
                        elif 0.6 * shank_r < h["r"] < shank_r and i not in tapped:
                            tapped[i] = (pname, 2 * h["r"], min(sy1, h["y1"]) - max(sy0, h["y0"]), h["y1"] - h["y0"])
        for pname, placed in found.items():
            r, y0 = hole_r[pname]
            holes = {(round(h["x"], 3), round(h["z"], 3)) for cyls in cache[pname] for h in cyls
                     if h["along_y"] and abs(h["r"] - r) < TOL and abs(h["y0"] - y0) < TOL}
            circle = 2 * sum(math.hypot(x, z) for x, z in holes) / len(holes)
            into = next((tapped[i] for i in sorted(placed) if i in tapped), ("none: no tapped hole", 0, 0, 0))
            rows.append((name, pname, 2 * r, circle, len(holes), len(placed)) + into)
    return sorted(rows, key=lambda row: row[1])


def dowels(parts):
    """For each dowel type and each part it enters: where the pins are, the pin and hole diameters, and how far the
    pin goes in."""
    cache = {name: [cylinders(s) for s in solids] for name, solids in parts.items() if "dowel" not in name.lower()}
    rows, where = defaultdict(list), defaultdict(list)
    for name, pins in parts.items():
        if "dowel" not in name.lower():
            continue
        for pin in pins:
            shank = max((c for c in cylinders(pin) if c["along_y"]), key=lambda c: c["y1"] - c["y0"])
            where[name].append((math.hypot(shank["x"], shank["z"]), angle(shank["x"], shank["z"])))
            py0, py1 = ybox(pin)
            for pname, per_solid in cache.items():
                for cyls in per_solid:
                    for h in cyls:
                        if (h["along_y"] and not on_axis(h) and h["r"] < shank["r"] + 0.01
                                and math.hypot(h["x"] - shank["x"], h["z"] - shank["z"]) < 0.005
                                and h["y0"] < py1 and h["y1"] > py0):
                            rows[(name, pname)].append((2 * shank["r"], 2 * h["r"],
                                                        min(py1, h["y1"]) - max(py0, h["y0"]), h["y0"]))
    out = []
    for (name, pname), found in rows.items():
        assert len({tuple(round(x, 4) for x in f) for f in found}) == 1, f"{name} sits differently in {pname}"
        radius = sum(r for r, _ in where[name]) / len(where[name])
        at = f"{radius:.3f} at " + ", ".join(f"{a:.0f}°" for _, a in sorted(where[name], key=lambda w: w[1]))
        out.append((name, len(found), at, pname) + found[0])
    return [row[:-1] for row in sorted(out, key=lambda row: (row[0], row[-1]))]


def overlaps(parts):
    solids = [(name, s) for name, ss in parts.items() for s in ss]
    boxes = [s.bounding_box() for _, s in solids]
    found = defaultdict(list)
    for i in range(len(solids)):
        for j in range(i + 1, len(solids)):
            a, b = boxes[i], boxes[j]
            if (a.min.X >= b.max.X or b.min.X >= a.max.X or a.min.Y >= b.max.Y or b.min.Y >= a.max.Y
                    or a.min.Z >= b.max.Z or b.min.Z >= a.max.Z):
                continue
            common = solids[i][1].intersect(solids[j][1])
            pieces = list(common) if isinstance(common, (list, bd.ShapeList)) else [common] if common else []
            vol = sum(piece.volume for piece in pieces) / MM**3
            if vol < 1e-7:
                continue
            names = tuple(sorted((solids[i][0], solids[j][0])))
            text = " ".join(names).lower()
            shared = bd.Compound(pieces)
            cy0, cy1 = ybox(shared)
            if "Motor" in map(base, names) and "screw" in text:
                kind = "Motor drawn as a solid block with no tapped holes (expected)"
            elif re.search(r"\bnut\b", text) and "Shaft" in map(base, names):
                kind = "Nut drawn with a plain bore at its thread's minor diameter; the thread isn't drawn (expected)"
            elif "screw" in text:
                screw = solids[i][1] if "screw" in solids[i][0].lower() else solids[j][1]
                head = max((c for c in cylinders(screw) if c["along_y"]), key=lambda c: c["r"])
                if cy0 > head["y0"] - TOL and cy1 < head["y1"] + TOL:
                    c = shared.center()
                    kind = (f"**Clash**: the screw head sits {cy1 - cy0:.4f} in into the part, "
                            f"{math.hypot(c.X, c.Z) / MM:.3f} in from the axis")
                else:
                    kind = "Screw drawn at full size in a tapped hole (expected)"
            elif "dowel" in text:
                kind = "Dowel press fit (expected)"
            elif "o-ring" in text:
                kind = "O-ring drawn at its free size (see the O-ring gland)"
            else:
                radii = [c["r"] for c in cylinders(shared) if on_axis(c)]
                where = f"Y {cy0:.3f} to {cy1:.3f} in"
                if len(radii) > 1:
                    kind = (f"**Clash**: {max(radii) - min(radii):.4f} in deep on the radius, from "
                            f"{2 * min(radii):.3f} to {2 * max(radii):.3f} in diameter, {where}")
                else:
                    r = [math.hypot(v.X, v.Z) / MM for v in shared.vertices()]
                    kind = f"**Clash**: from {min(r):.3f} to {max(r):.3f} in from the axis, {where}"
            found[(names, kind)].append(vol)
    return found


def cast_part(solid):
    """Walls of a cast part and their draft, and its rounds.

    A wall is a flat or conical face, or a cylinder along Y, whose outward normal is within 15° of square to the
    pull (Y). Its draft is the angle of that normal off square, and it draws towards +Y if the normal leans to -Y (the
    pattern can leave it by moving towards +Y), and the other way round. Rounds are tori, spheres and part-cylinders
    under 0.6 in radius. Left out: blends (B-spline faces, whose draft varies across them), holes and bores across
    the pull (ports, drillings), and the curved ends of bosses."""
    drafted, plain, rounds = defaultdict(list), defaultdict(int), defaultdict(int)
    for f in solid.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = s.GetType()
        if t in (GeomAbs_Torus, GeomAbs_Sphere):
            r = s.Torus().MinorRadius() if t == GeomAbs_Torus else s.Sphere().Radius()
            rounds[round(r / MM, 3)] += 1
            continue
        if t == GeomAbs_Cylinder:
            r = s.Cylinder().Radius() / MM
            if math.degrees(s.LastUParameter() - s.FirstUParameter()) < 359:
                if r < ROUND_MAX:
                    rounds[round(r, 3)] += 1
                continue
            if abs(s.Cylinder().Axis().Direction().Y()) < 0.999:
                continue
            plain[f"Ø{2 * r:.3f}"] += 1
            continue
        if t not in (GeomAbs_Plane, GeomAbs_Cone):
            continue
        if t == GeomAbs_Cone and abs(s.Cone().Axis().Direction().Y()) < 0.999:
            continue
        n = f.normal_at()                                # outward, at the middle of the face
        if abs(n.Y) > WALL:
            continue
        if abs(n.Y) < 1e-6:
            c = f.center()
            plain[f"flat, {math.hypot(c.X, c.Z) / MM:.2f} from the axis"] += 1
            continue
        bb, c = f.bounding_box(), f.center()
        drafted[(round(math.degrees(math.asin(abs(n.Y))), 1), "+Y" if n.Y < 0 else "−Y")].append(
            (math.hypot(c.X, c.Z) / MM, bb.min.Y / MM, bb.max.Y / MM))
    return drafted, plain, rounds


def oring_gland(parts):
    """The front cover's O-ring in its groove and the housing bore it seals against."""
    rings = [s for n, ss in parts.items() if n.lower().startswith("o-ring") for s in ss]
    if not rings:
        return None
    ring = rings[0]
    t = BRepAdaptor_Surface(ring.faces()[0].wrapped).Torus()
    R, r = t.MajorRadius() / MM, t.MinorRadius() / MM
    ring_y = t.Location().Y() / MM
    cover, housing = one(parts, "02 Front Cover"), one(parts, "01 Housing")
    cc = [c for c in cylinders(cover) if on_axis(c)]
    root = min((c for c in cc if c["r"] > 1.0), key=lambda c: c["r"])
    spigot = max((c for c in cc if c["r"] > root["r"]), key=lambda c: c["y1"] - c["y0"])
    bore = min((c for c in cylinders(housing) if on_axis(c) and c["r"] > spigot["r"] - TOL), key=lambda c: c["r"])
    width = root["y1"] - root["y0"]
    depth = bore["r"] - root["r"]                    # gland depth: groove root to the bore
    return {
        "name": next(n for n in parts if n.lower().startswith("o-ring")),
        "cs": 2 * r, "id": 2 * (R - r), "root": 2 * root["r"], "spigot": 2 * spigot["r"], "bore": 2 * bore["r"],
        "width": width, "depth": depth, "squeeze": 1 - depth / (2 * r), "stretch": root["r"] / (R - r) - 1,
        "fill": math.pi * r**2 / (width * depth), "gap": bore["r"] - spigot["r"],
        "groove_y": (root["y0"], root["y1"]), "ring_y": ring_y,
        "offset": ring_y - (root["y0"] + root["y1"]) / 2,
        "flange_to_end": ybox(cover)[1] - spigot["y0"],   # the flange face the spigot starts from, to its end
    }


def housing_seal_faces(parts):
    """Is there a lead-in chamfer at the front of the housing's cartridge bore, and what on-axis features cut its rear
    face (where a face groove for the can O-ring would go)?"""
    housing = one(parts, "01 Housing")
    y0, y1 = ybox(housing)
    bore = min((c for c in cylinders(housing) if on_axis(c) and c["y0"] - y0 < 0.25 and c["r"] > 1.0),
               key=lambda c: c["r"])                 # the cartridge bore, behind any chamfer; not an outside face
    lead = []                                        # cones at the bore's mouth, as (angle to the axis, length)
    for f in housing.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cone and abs(s.Cone().Axis().Direction().Y()) > 0.999:
            p, bb = s.Cone().Axis().Location(), f.bounding_box()
            if (math.hypot(p.X(), p.Z()) / MM < TOL and abs(bb.min.Y / MM - y0) < TOL
                    and bb.max.X / MM < bore["r"] + 0.25):
                lead.append((abs(math.degrees(s.Cone().SemiAngle())), bb.max.Y / MM - y0))
    rear = sorted({round(2 * c["r"], 3) for c in cylinders(housing)
                   if on_axis(c) and abs(c["y1"] - y1) < TOL and c["r"] < bore["r"]})     # inside the outer rim
    return {"bore": 2 * bore["r"], "lead_in": lead, "rear": rear, "rear_y": y1}


def adapter_joint(parts):
    """The motor adapter's front face, which bolts to the housing: how many separate pads it is made of (one if it is
    a whole ring; more if the side windows run out through it), their area, and how far its inner edge is from the
    axis, sampled along the edges."""
    adapter = one(parts, "13 Motor Adapter")
    y0 = ybox(adapter)[0]
    pads = [f for f, n in planes(adapter) if abs(n[1]) > 0.999 and abs(f.center().Y / MM - y0) < TOL]
    inner = []
    for f in pads:
        for e in f.edges():
            c = BRepAdaptor_Curve(e.wrapped)
            t0, t1 = c.FirstParameter(), c.LastParameter()
            inner.append(min(math.hypot(c.Value(t0 + (t1 - t0) * i / 20).X(), c.Value(t0 + (t1 - t0) * i / 20).Z())
                             for i in range(21)) / MM)
    return {"y": y0, "pads": len(pads), "area": sum(f.area for f in pads) / MM ** 2, "inner": min(inner)}


# ---------- output ----------

def surfaces(solid):
    """Total area, in², of each analytic surface of a solid, keyed by its kind, size and place to 0.001 in. Blends
    (B-spline faces) are left out. Two snapshots of a part that key alike, area for area, are the same design."""
    out = defaultdict(float)
    for f in solid.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = s.GetType()
        if t == GeomAbs_Plane:
            ax = s.Plane().Axis()
            n, o = ax.Direction(), ax.Location()
            sign = -1 if f.wrapped.Orientation() == TopAbs_REVERSED else 1
            d = (n.X() * o.X() + n.Y() * o.Y() + n.Z() * o.Z()) / MM
            key = ("plane", *(round(sign * v, 3) for v in (n.X(), n.Y(), n.Z())), round(sign * d, 3))
        elif t == GeomAbs_Cylinder:
            ax = s.Cylinder().Axis()
            u, o = ax.Direction(), ax.Location()
            if u.X() + u.Y() + u.Z() < 0:                # one direction per axis
                u = u.Reversed()
            k = o.X() * u.X() + o.Y() * u.Y() + o.Z() * u.Z()
            foot = (o.X() - k * u.X(), o.Y() - k * u.Y(), o.Z() - k * u.Z())   # the axis's point nearest the origin
            key = ("cylinder", *(round(v, 3) for v in (u.X(), u.Y(), u.Z())), *(round(v / MM, 3) for v in foot),
                   round(s.Cylinder().Radius() / MM, 3))
        elif t == GeomAbs_Cone:
            cone = s.Cone()
            u, apex = cone.Axis().Direction(), cone.Apex()
            if u.X() + u.Y() + u.Z() < 0:
                u = u.Reversed()
            key = ("cone", *(round(v, 3) for v in (u.X(), u.Y(), u.Z())),
                   *(round(v / MM, 3) for v in (apex.X(), apex.Y(), apex.Z())),
                   round(math.degrees(abs(cone.SemiAngle())), 3))
        elif t == GeomAbs_Torus:
            tor = s.Torus()
            c = tor.Location()
            key = ("torus", *(round(v / MM, 3) for v in (c.X(), c.Y(), c.Z())), round(tor.MajorRadius() / MM, 3),
                   round(tor.MinorRadius() / MM, 3))
        else:
            continue
        out[key] += f.area / MM**2
    return out


def unmatched(sa, sb, tol=0.002):
    """The surfaces of two surfaces() tallies that have no match in the other: the same kind, each size and place
    within tol (in, or degrees), and the same area within 0.001 in². Rounding to 0.001 in can put one surface under
    two neighbouring keys."""
    sa, sb = dict(sa), dict(sb)
    for k in list(sa):
        for j in list(sb):
            if (k[0] == j[0] and len(k) == len(j) and all(abs(u - v) <= tol for u, v in zip(k[1:], j[1:]))
                    and abs(sa[k] - sb[j]) <= 0.001):
                del sa[k], sb[j]
                break
    return sa, sb


def against(parts, path):
    """Each part against the same part in another snapshot: volumes, and the analytic surfaces that differ."""
    others = load(path)
    print(f"\n### Against {Path(path).name}\n")
    print("| Part | Count, here and there | Volume here, in³ | Volume there, in³ | Analytic surfaces that differ |")
    print("|---|---|---|---|---|")
    for name in sorted(set(parts) | set(others)):
        a, b = parts.get(name, []), others.get(name, [])
        if not a or not b:
            print(f"| {name} | {len(a)}, {len(b)} | — | — | only {'here' if a else 'there'} |")
            continue
        sa, sb = unmatched(surfaces(a[0]), surfaces(b[0]))
        diff = sorted(set(sa) | set(sb))
        what = "; ".join(f"{k[0]}, {sa.get(k, 0):.3f} in² here, {sb.get(k, 0):.3f} there" for k in diff[:4])
        ca = sorted((s.center().X / MM, s.center().Y / MM, s.center().Z / MM) for s in a)
        cb = sorted((s.center().X / MM, s.center().Y / MM, s.center().Z / MM) for s in b)
        moved = any(abs(u - v) > 0.002 for p, q in zip(ca, cb) for u, v in zip(p, q))
        if moved and not diff:
            what = "placed differently (centres more than 0.002 in apart)"
        print(f"| {name} | {len(a)}, {len(b)} | {a[0].volume / MM**3:.4f} | {b[0].volume / MM**3:.4f} | "
              f"{what or 'none'} |")


def swap_in(parts, path):
    """Put in place of the assembly's part each part of a parts file that has changed: one in the assembly, a
    different volume in the parts file, and drawn where the assembly has it along Y. Returns the names swapped."""
    swapped = []
    for name, solids in load(path).items():
        mine = parts.get(name, [])
        if len(mine) != 1 or abs(solids[0].volume - mine[0].volume) <= 1e-4 * MM**3:
            continue
        if any(abs(a - b) > 0.01 for a, b in zip(ybox(solids[0]), ybox(mine[0]))):
            sys.exit(f"{name} in {Path(path).name} isn't where the assembly has it")
        parts[name] = solids
        swapped.append(name)
    return swapped


def main(path, parts_path=None, swap_path=None, against_path=None):
    parts = load(path)
    swapped = swap_in(parts, swap_path) if swap_path else []
    pe = pumping_element(parts)
    po = porting(parts, pe)
    dr = drive(parts)
    st = can_stress(dr)

    print(f"## CAD check: {Path(path).name}\n")
    if swap_path:
        print(f"With the parts changed in {Path(swap_path).name} put in place of the assembly's: "
              f"{', '.join(swapped) or 'none'}.\n")
    print(f"{len(parts)} distinct parts, {sum(len(v) for v in parts.values())} in all. Lengths in inches.\n")
    print("### Parts\n")
    print("| Part | Count | Volume of one, in³ |")
    print("|---|---|---|")
    for name in sorted(parts):
        print(f"| {name} | {len(parts[name])} | {parts[name][0].volume / MM**3:.3f} |")

    if parts_path:
        others = load(parts_path)
        print(f"\n### The parts file, {Path(parts_path).name}, against the assembly\n")
        print("| Part | In the parts file | In the assembly | Volume, parts file against assembly, in³ |")
        print("|---|---|---|---|")
        for name in sorted(set(parts) | set(others), key=lambda n: (n not in others, n)):
            a, b = parts.get(name, []), others.get(name, [])
            vol = (f"{b[0].volume / MM**3:.4f} against {a[0].volume / MM**3:.4f}" if a and b else "—")
            print(f"| {name} | {len(b)} | {len(a)} | {vol} |")

    if against_path:
        against(parts, against_path)

    print("\n### Pumping element\n")
    print("| Item | CAD | Docs |")
    print("|---|---|---|")
    print(f"| Rotor diameter | {2 * pe['r_rotor']:.4f} | 3.1 ([D5](decisions.md)) |")
    print(f"| Rotor length L | {pe['L_rotor']:.4f} | Model reference: {REFERENCE} |")
    print(f"| Cam ring bore | {2 * pe['r_bore']:.4f}, round (single-lobe) | Layout open ([D7](decisions.md)) |")
    print(f"| Eccentricity e | {pe['e']:.4f}; ring centre at {pe['ring_centre_angle']:.0f}° | — |")
    print(f"| Rotor to ring at the top | {pe['seal_gap']:.4f} | Model and displacement.py take 0 |")
    print(f"| Vane stroke (2e) and largest protrusion | {2 * pe['e']:.4f}, {pe['max_protrusion']:.4f} | — |")
    print(f"| Vanes | {pe['z']}, pitch {pe['pitch']:.1f}° | Model swept 6–12; reference 8 |")
    print(f"| Vane thickness × height × length | {pe['t_vane']:.4f} × {pe['h_vane']:.3f} × {pe['L_vane']:.4f} "
          f"| displacement.py placeholder t = 0.10 |")
    print(f"| Vane tip radius | {pe['r_tip']:.3f} | — |")
    print(f"| Rotor slot width, vane-to-slot clearance | {pe['slot_w']:.4f}, {pe['slot_w'] - pe['t_vane']:.4f} | "
          f"Model {SLOT_GAP_IN} at 68 °F |")
    held = pe['h_vane'] - pe['max_protrusion']
    print(f"| Vane left in its slot at full protrusion | {held:.3f} ({held / pe['h_vane']:.0%} of its height) | — |")
    print(f"| Slot-root holes | {pe['slot_root_holes']} × {pe['slot_root_d']:.3f} dia at radius "
          f"{pe['slot_root_radius']:.3f} | — |")
    print(f"| Ring thickness | {pe['ring_t']:.4f} | — |")
    print(f"| Side gap, rotor (front, rear) | {pe['gap_front']:.4f}, {pe['gap_rear']:.4f} | Model reference "
          f"{MODEL_SIDE_GAP_IN} ([Q31](open-questions.md)) |")
    print(f"| Side gap, vane ends (each) | {pe['vane_end_gap']:.4f} | — |")
    print(f"| Swept volume, displacement.py's formula | {pe['swept']:.3f} in³/rev | First-order, vanes giving nothing "
          f"back; counted exactly by calcs/swept_volume.py ([swept volume](#swept-volume-of-the-cad)) |")
    print(f"| Ideal flow, the same formula | {pe['gpm']:.2f} GPM at 3600 RPM, {pe['gpm_slip']:.2f} at {SLIP_RPM} | "
          f"Smallest passing pump 2.0–4.8 GPM at a 0.0005 in side gap ([Q2](open-questions.md)) |")

    print("\n### Ports and under-vane grooves (the front and rear end plates match)\n")
    print("| Item | CAD |")
    print("|---|---|")
    for s, e, span in po["ports"]:
        print(f"| Kidney port, {side((s + span / 2) % 360)} side | {s:.0f}° to {e:.0f}° ({span:.0f}°) |")
    r_far = pe["r_bore"] + pe["e"]                       # where a vane is thinnest in angle
    opening = pe["pitch"] - math.degrees(2 * math.asin(pe["t_vane"] / (2 * r_far)))
    for c, w, plain in po["seal"]:
        edges = "plain edges" if w - plain < 0.05 else f"{plain:.1f}° between the tips of relief notches cut into it"
        fit = (f"sealed for {plain - opening:.1f}° as it crosses" if plain >= opening
               else f"**open to both ports for {opening - plain:.1f}°**")
        print(f"| Sealing land at {round(c) % 360}° | {w:.1f}°, {edges}, against a pocket opening of up to {opening:.1f}° "
              f"(one {pe['pitch']:.1f}° pitch less a vane's thickness): {fit} |")
    r_in, r_out = po["groove_r"]
    print(f"| Under-vane groove | {2 * r_in:.3f} to {2 * r_out:.3f} dia, {po['groove_depth']:.3f} deep; slot-root "
          f"holes at radius {pe['slot_root_radius']:.3f} sit over it |")
    for arc in po["groove_arcs"]:
        s, e, span = arc
        seals = [f"{round(c) % 360}°" for c, _, _ in po["seal"] if covers(arc, c)]
        where = f"covers the sealing lands at {', '.join(seals)}" if seals else "covers no sealing land"
        print(f"| Groove arc, {side((s + span / 2) % 360)} side | {s:.0f}° to {e:.0f}° ({span:.0f}°), {where} |")
    for c, w in po["groove_lands"]:
        print(f"| Groove break at {c:.0f}° | {w:.0f}° |")
    drafted = [w for w in po["draft"] if w[2] > 0]
    plain = ", ".join(f"the {kind} wall at {a}°" for kind, a, d in po["draft"] if d == 0)
    angles = "/".join(f"{d:g}°" for d in sorted({d for _, _, d in drafted})) or "none"
    print(f"| Draft on the port, groove and notch walls at the sealing face | " + (
        f"{angles} on {len(drafted)} of {len(po['draft'])} walls" + (f"; none on {plain}" if plain else "")
        if drafted else f"none on any of the {len(po['draft'])} walls") + " |")
    for s, (steps, boss, depth, x_face, y0, y1) in po["housing_ports"].items():
        spot = f", spot face {steps[1]:.3f}" if len(steps) > 1 else ", no spot face"
        print(f"| Housing port, {s} side | bore {steps[0]:.3f} dia, {depth:.3f} long{spot}; boss {boss:.3f} wide, its "
              f"face {x_face:.3f} from the axis and from Y {y0:.2f} to {y1:.2f} (the rear flange starts at "
              f"{po['flange_y']:.2f}) |")
    n, d, y0, y1, sides = po["drains"]
    print(f"| Drilled holes from the can space to the side passages | {n} × {d:.3f} dia, Y {y0:.2f} to {y1:.2f}, "
          f"on the {' and '.join(sides)} sides |")

    print("\n### Shaft, bushings, coupling and motor\n")
    print("| Item | CAD | Docs |")
    print("|---|---|---|")
    print(f"| Bushings | {dr['bushings']} flanged sleeves, bore {dr['bush_bore']:.4f}, OD "
          f"{' / '.join(f'{x:.3f}' for x in dr['bush_od'])}, {dr['bush_len']:.3f} long | Sleeve option of "
          f"[D16](decisions.md), settled by D51 |")
    print(f"| Shaft journal, diametral clearance | {dr['journal']:.4f}, {dr['bush_clearance']:.4f} | — |")
    print("| Shaft diameters, front to rear | " + "; ".join(f"{d:.3f} from Y {y0:.2f} to {y1:.2f}"
                                                         for d, y0, y1 in dr["shaft_steps"]) + " | — |")
    print(f"| Bushing centres apart; inner hub centre beyond the rear bushing | {dr['bush_span']:.3f}, "
          f"{dr['hub_overhang']:.3f} | For step 5 (bearing load) |")
    print(f"| Containment can | ID {2 * dr['can_ri']:.3f}, OD {2 * dr['can_ro']:.3f}, wall "
          f"{dr['can_ro'] - dr['can_ri']:.3f}, {'flat' if dr['can_flat_end'] else 'curved'} end "
          f"{dr['can_end_t']:.3f} thick, flange {dr['can_flange_t']:.3f} | Material open "
          f"([Q28](open-questions.md)) |")
    print(f"| Inner magnet hub | OD {dr['inner_od']:.3f}, Y {dr['inner_y'][0]:.2f} to {dr['inner_y'][1]:.2f} | "
          f"Magnets not drawn |")
    print(f"| Inner hub bore on the shaft step under it; radial gap; keyway | {dr['inner_bore']:.3f} on "
          f"{dr['hub_seat']:.3f}; {(dr['inner_bore'] - dr['hub_seat']) / 2:.3f}; "
          f"{'yes' if dr['hub_keyway'] else 'none'} | — |")
    print(f"| Hub key: top above the shaft, top below the hub bore | "
          f"{dr['hub_key_top'] - dr['hub_seat'] / 2:.4f}, {dr['inner_bore'] / 2 - dr['hub_key_top']:.4f} | — |")
    proud = round(dr['hub_proud'], 3) + 0               # + 0 turns -0.000 into 0.000
    print(f"| Inner hub's rear end proud of the end of its shaft step | {proud:.3f} | More than 0 for a nut "
          f"to clamp the hub |")
    hn = dr["hub_nut"]
    if hn:
        print(f"| Hub nut and washer: Y; shaft thread left past the nut; room from the nut to the can end | "
              f"{hn['nut']}, {hn['washer'] or 'no washer'}: Y {hn['y0']:.3f} to {hn['y1']:.3f}; "
              f"{hn['thread_past']:.3f}; {hn['to_can']:.3f} | — |")
    else:
        print("| Hub nut and washer | Not drawn | — |")
    print(f"| Outer magnet hub bore | {dr['outer_bore']:.3f}, Y {dr['outer_y'][0]:.2f} to {dr['outer_y'][1]:.2f} | "
          f"Magnets not drawn |")
    print(f"| Radial gaps: inner hub to can, can to outer hub, total | {dr['gap_inner']:.3f}, {dr['gap_outer']:.3f}, "
          f"{dr['gap_total']:.3f} | — |")
    print(f"| Axial overlap of the two hubs | {dr['magnet_overlap']:.3f} | — |")
    print(f"| Axial room at the can end: inside (to the inner hub), outside (to the outer hub) | "
          f"{dr['room_inside']:.3f}, {dr['room_outside']:.3f} | — |")
    pl = dr["pilot"]
    print(f"| Motor face: pilot, bolt circle, shaft | {pl['face']:.3f}, {dr['bolt_circle']:.3f}, "
          f"{dr['motor_shaft']:.3f} | NEMA 56C: " + ", ".join(f"{k} {v:.3f}" for k, v in NEMA_56C.items()) + " |")
    spigot = (f"; the motor's Ø{pl['spigot']:.3f} spigot goes {pl['spigot_len']:.3f} in, diametral clearance "
              f"{pl['fit']:.4f} at the tightest point" if pl["spigot"] else "; the motor has no spigot drawn")
    print(f"| Adapter pilot bore: at the motor face, at its bottom, depth, draft; motor spigot | "
          f"Ø{pl['face']:.4f}, Ø{pl['bottom']:.4f}, {pl['depth']:.3f}, {pl['draft']:.1f}°{spigot} | "
          f"Pilot 4.505/4.503, machined ([manufacturing.md](manufacturing.md)) |")

    print(f"\n### Containment can at the {st['p']:.0f} psig design pressure ([D32](decisions.md))\n")
    print(f"Wall {st['t']:.3f} in at mean radius {st['r_mean']:.3f} in; end {st['t_end']:.3f} in thick over radius "
          f"{st['a']:.3f} in. Compared with the {YIELD_316_PSI:,} psi minimum yield of annealed 316 stainless (check), "
          f"with no safety factor.\n")
    print("| Stress | psi | Times the 316 yield |")
    print("|---|---|---|")
    rows = [("Tube, hoop (p·r/t)", st["hoop"]), ("Tube, axial (p·r/2t)", st["axial"]),
            ("Flat end, edge held fixed (3pa²/4t²)", st["flat_clamped"]),
            ("Flat end, edge simply supported (3(3+ν)pa²/8t²), at the centre", st["flat_simple"]),
            (f"Hemispherical end of the same {st['t_end']:.3f} in (p·r/2t)", st["hemi"])]
    for label, s in rows:
        print(f"| {label} | {s:,.0f} | {s / YIELD_316_PSI:.2f} |")
    print(f"\nA flat end reaches the yield stress at {st['t_clamped']:.3f} in thick with a fixed edge, or "
          f"{st['t_simple']:.3f} in simply supported.")

    print("\n### Bolted joints\n")
    print("| Screw | Through | Hole dia | On a circle of | Holes | Screws placed | Threads into | Tap drill | "
          "Screw length in the tapped hole | Tapped hole depth |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, pname, d, circle, holes, placed, tname, tap, engaged, depth in fasteners(parts):
        print(f"| {name} | {pname} | {d:.3f} | {circle:.3f} | {holes} | {placed} | {tname} | {tap:.3f} | "
              f"{engaged:.3f} | {depth:.3f} |")

    print("\n### Dowels\n")
    print("| Dowel | Pins | Radius and angle | Into | Pin dia | Hole dia | Interference | Length in the hole |")
    print("|---|---|---|---|---|---|---|---|")
    for name, n, at, pname, d_pin, d_hole, engaged in dowels(parts):
        print(f"| {name} | {n} | {at} | {pname} | {d_pin:.4f} | {d_hole:.4f} | {d_pin - d_hole:.4f} | {engaged:.3f} |")

    print("\n### Cast parts\n")
    print("Walls are faces along the pull (Y). A wall that draws to +Y leaves the pattern as it moves to the rear "
          "(+Y); one that draws to −Y, as it moves to the front. Blends and holes across the pull are left out.\n")
    print("| Part | Walls with draft: angle, which way it draws, how many, how far from the axis, Y | "
          "Walls with no draft | Rounds |")
    print("|---|---|---|---|")
    for name in CAST:
        drafted, plain, rounds = cast_part(one(parts, name))
        walls = "; ".join(
            f"{a:g}° to {d}, {len(w)}, {min(x[0] for x in w):.2f}–{max(x[0] for x in w):.2f}, "
            f"Y {min(x[1] for x in w):.2f} to {max(x[2] for x in w):.2f}"
            for (a, d), w in sorted(drafted.items(), key=lambda kv: (-kv[0][0], kv[0][1]))) or "none"
        flat = "; ".join(f"{n} × {k}" if n > 1 else k for k, n in sorted(plain.items())) or "none"
        rnd = ", ".join(f"R{r:g} × {n}" for r, n in sorted(rounds.items())) or "none"
        print(f"| {name} | {walls} | {flat} | {rnd} |")
    hs = housing_seal_faces(parts)
    lead = ", ".join(f"{a:.0f}° to the axis, {length:.3f} long" for a, length in hs["lead_in"]) or "none"
    print(f"\nHousing: lead-in chamfer at the front of the Ø{hs['bore']:.3f} bore: {lead}. On-axis features in the "
          f"rear face (Y {hs['rear_y']:.2f}): " + ", ".join(f"Ø{d:.3f}" for d in hs["rear"]) + ".")
    aj = adapter_joint(parts)
    shape = "one whole ring" if aj["pads"] == 1 else f"{aj['pads']} separate pads"
    print(f"\nMotor adapter: its face at the housing joint (Y {aj['y']:.2f}) is {shape}, {aj['area']:.2f} in² in all, "
          f"with its inner edge {aj['inner']:.2f} from the axis.")

    gl = oring_gland(parts)
    if gl:
        print("\n### Front cover O-ring gland\n")
        print(f"{gl['name']}: {gl['cs']:.3f} cross-section, {gl['id']:.3f} ID, as drawn.\n")
        print("| Item | CAD |")
        print("|---|---|")
        print(f"| Groove in the cover's spigot | root Ø{gl['root']:.3f}, {gl['width']:.3f} wide, "
              f"Y {gl['groove_y'][0]:.3f} to {gl['groove_y'][1]:.3f} |")
        print(f"| Housing bore; cover spigot; radial gap | Ø{gl['bore']:.3f}; Ø{gl['spigot']:.3f}; {gl['gap']:.4f} |")
        print(f"| Gland depth (bore to groove root, on the radius) | {gl['depth']:.4f} |")
        print(f"| Squeeze (cross-section less gland depth, over cross-section) | {gl['squeeze']:.1%} |")
        print(f"| Stretch of the ID onto the groove root | {gl['stretch']:.1%} |")
        print(f"| Groove fill (O-ring section over groove section) | {gl['fill']:.0%} |")
        print(f"| O-ring centre against the groove centre, along Y | {gl['offset']:+.3f} (O-ring at Y "
              f"{gl['ring_y']:.3f}) |")
        print(f"| Cover flange face to spigot end (stack S5 assumes 0.885) | {gl['flange_to_end']:.3f} |")

    print("\n### Parts that share volume\n")
    print("| Parts | Pairs | in³ each | What it is |")
    print("|---|---|---|---|")
    found = overlaps(parts)
    for (names, kind), vols in sorted(found.items(), key=lambda kv: ("Clash" not in kv[0][1], kv[0][0])):
        each = f"{max(vols):.5f}" if max(vols) >= 1e-5 else f"{max(vols):.1e}"
        print(f"| {names[0]} / {names[1]} | {len(vols)} | {each} | {kind} |")


if __name__ == "__main__":
    args = sys.argv[1:]
    files = {}
    for flag in ("--parts", "--swap", "--against"):
        if flag in args:
            i = args.index(flag)
            files[flag] = args[i + 1]
            del args[i:i + 2]
    main(args[0] if args else STEP, files.get("--parts"), files.get("--swap"), files.get("--against"))
