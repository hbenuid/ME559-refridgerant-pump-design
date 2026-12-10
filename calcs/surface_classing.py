"""Surface classing of the parts the team makes: check it, finish it and write it back as a STEP.

The team's export of 2026-12-10 (cad/2026-12-10__Mag_pump_parts_classing.step, one of each of the 12 parts the team
makes) colours every face by class. The team hasn't written its key down (Q41), so this script reads the colours with
the key below. The key follows how the team used the colours, and ties "critical" to the tolerance stacks S1-S8
(docs/manufacturing.md, tolerance analysis), the seals and the drawing datums:

    orange  critical: a face that seals, runs against another part, locates a part (a datum, pilot, press or dowel
            fit), or whose size or position is in one of the stacks S1-S8
    yellow  machined, general tolerance: every other machined face
    blue    as-cast, formed by the pattern: not machined
    amber   as-cast, formed by a core: not machined

Chamfers and small rounds keep the team's colour, as do the faces the key leaves open (bolt holes not in a stack).

The fixes are listed in FIXES, each with its reason. Each must find exactly the faces it expects, or the script stops,
so a changed part is caught. The result is checked three ways, on the team's file and on the classed one:

- every face has one of the four colours;
- faces repeated round the shaft axis (same kind, area, distance from the axis and place along it) share a class;
- faces of two parts that touch or run together (the same plane or cylinder, facing each other, within 0.002 in)
  share a class.

It then writes cad/2026-12-10__Mag_pump_parts_classed.step: the team's file with only its face styles changed. A face
that already has its own style is pointed at the new colour, and a face that took its part's colour gets a style of
its own; every geometric entity is left as it was, byte for byte. Each face's STEP entity is found through the
reader, and the colour this script reads from the file's text must match the CAD reader's for all 602 faces, so the
mapping is checked. The written file is read back, and every face's class and every part's volume must come out as
meant.

Prints Markdown tables quoted in docs/manufacturing.md (surface classing). Takes a few seconds.

    uv run calcs/surface_classing.py
"""
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Sphere, GeomAbs_Torus
from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
from OCP.IFSelect import IFSelect_RetDone
from OCP.Quantity import Quantity_Color
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_ChildIterator
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_ON, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_ColorSurf, XCAFDoc_DocumentTool
from OCP.gp import gp_Pnt2d

ROOT = Path(__file__).resolve().parent.parent
TEAM = ROOT / "cad" / "2026-12-10__Mag_pump_parts_classing.step"
OUT = ROOT / "cad" / "2026-12-10__Mag_pump_parts_classed.step"
MM = 25.4                      # OCCT works in mm; everything here is in inches

# The team's colours, as sRGB 0-255 in the file, and what each means here
CLASSES = {
    "orange": ((223, 114, 81), "Critical: seals, runs against another part, locates a part, or is in a stack S1-S8"),
    "yellow": ((250, 203, 67), "Machined, general tolerance"),
    "blue": ((83, 135, 192), "As-cast, formed by the pattern: not machined"),
    "amber": ((250, 182, 1), "As-cast, formed by a core: not machined"),
}
OTHER = {(230, 230, 230): "grey"}   # in the team's file, but not a class
CONTACT_GAP = 0.002            # in: faces this close, facing each other, touch or run together
KIND = {GeomAbs_Plane: "plane", GeomAbs_Cylinder: "cylinder", GeomAbs_Cone: "cone", GeomAbs_Torus: "torus",
        GeomAbs_Sphere: "sphere"}


@dataclass
class Face:
    part: str
    face: object
    kind: str
    area: float                # in²
    c: tuple                   # centroid, in
    r: float                   # centroid's distance from the shaft axis (Y), in
    y0: float
    y1: float
    n: tuple = None            # outward normal of a plane
    d: float = None            # diameter of a cylinder
    axis: tuple = None         # axis direction of a cylinder or cone
    cls: str = ""
    sid: int = 0               # its ADVANCED_FACE entity in the STEP file
    box: object = field(default=None, repr=False)

    def ny(self):
        return abs(self.n[1]) if self.n else 0.0


def colour_name(c):
    rgb = tuple(round(Quantity_Color.Convert_LinearRGB_To_sRGB_s(v) * 255) for v in (c.Red(), c.Green(), c.Blue()))
    for name, (value, _) in CLASSES.items():
        if value == rgb:
            return name
    return OTHER.get(rgb, f"rgb{rgb}")


def describe(part, f):
    s = BRepAdaptor_Surface(f)
    t = s.GetType()
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(f, p)
    g = p.CentreOfMass()
    b = Bnd_Box()
    BRepBndLib.Add_s(f, b)
    face = Face(part, f, KIND.get(t, "blend"), p.Mass() / MM**2, (g.X() / MM, g.Y() / MM, g.Z() / MM),
                math.hypot(g.X(), g.Z()) / MM, b.CornerMin().Y() / MM, b.CornerMax().Y() / MM, box=b)
    if t == GeomAbs_Plane:
        d = s.Plane().Axis().Direction()
        sign = -1 if f.Orientation() == TopAbs_REVERSED else 1
        face.n = (sign * d.X(), sign * d.Y(), sign * d.Z())
    elif t == GeomAbs_Cylinder:
        cyl = s.Cylinder()
        face.d = 2 * cyl.Radius() / MM
        a = cyl.Axis().Direction()
        face.axis = (a.X(), a.Y(), a.Z())
    elif t == GeomAbs_Cone:
        a = s.Cone().Axis().Direction()
        face.axis = (a.X(), a.Y(), a.Z())
    return face


def read(path):
    """The parts in a coloured STEP: {name: (label, shape, [Face])}, each face with its class."""
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    reader = STEPCAFControl_Reader()
    reader.SetColorMode(True)
    reader.SetNameMode(True)
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        sys.exit(f"can't read {path}")
    reader.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    # The model holds the file's entities in file order. Keeping every entity's wrapper alive makes the binding hand
    # back the same object for the entity a face came from, so the face's place in the file can be looked up.
    ids = [int(i) for i in re.findall(r"^#(\d+)=", Path(path).read_text(), re.M)]
    model = reader.Reader().StepModel()
    transfer = reader.Reader().WS().TransferReader()
    entities = [model.Value(i) for i in range(1, model.NbEntities() + 1)]
    if len(entities) != len(ids):
        sys.exit(f"{path}: {len(ids)} entities in the text, {len(entities)} read")
    place = {id(e): n for e, n in zip(entities, ids)}
    parts = {}
    it = TDF_ChildIterator(st.Label(), False)
    while it.More():
        label = it.Value()
        it.Next()
        if not st.IsSimpleShape_s(label) or st.IsSubShape_s(label):
            continue
        name = TDataStd_Name()
        if not label.FindAttribute(TDataStd_Name.GetID_s(), name):
            continue
        name = name.Get().ToExtString()
        shape = st.GetShape_s(label)
        body = Quantity_Color()
        has_body = ct.GetColor(shape, XCAFDoc_ColorSurf, body) or ct.GetColor(shape, XCAFDoc_ColorGen, body)
        out = []
        ex = TopExp_Explorer(shape, TopAbs_FACE)
        while ex.More():
            f = TopoDS.Face(ex.Current())
            ex.Next()
            face = describe(name, f)
            face.sid = place.get(id(transfer.EntityFromShapeResult(f, -1)), 0)
            c = Quantity_Color()
            if ct.GetColor(f, XCAFDoc_ColorSurf, c) or ct.GetColor(f, XCAFDoc_ColorGen, c):
                face.cls = colour_name(c)
            else:
                face.cls = colour_name(body) if has_body else "none"
            out.append(face)
        parts[name] = (label, shape, out)
    return parts


def near(a, b, tol):
    return a is not None and abs(a - b) <= tol


def ay(f, y, tol=0.006):
    """A face lying at Y = y (both ends of its box)."""
    return near(f.y0, y, tol) and near(f.y1, y, tol)


# ---------- the fixes ----------
# (parts, what, test, faces it must find, class, why). "parts" is one name or a tuple of names; the count is per part.

def flat_end(y, least):
    return lambda f: f.kind == "plane" and f.ny() > 0.999 and ay(f, y) and f.area > least


FIXES = [
    ("04 Cam Ring", "End faces", lambda f: f.kind == "plane" and f.ny() > 0.999 and near(abs(f.c[1]), 0.290, 0.002),
     2, "orange", "Its thickness is the largest share of both side clearances (S1, S2) and is in the cover clamp (S5); "
     "the end plates seal on them"),
    ("04 Cam Ring", "Outside diameter, Ø4.375", lambda f: f.kind == "cylinder" and near(f.d, 4.375, 0.001), 1,
     "orange", "The cartridge's outside diameter in stack S6, a fit in the housing bore"),
    ("04 Cam Ring", "Dowel holes, Ø0.1881", lambda f: f.kind == "cylinder" and near(f.d, 0.1881, 0.0002), 2, "orange",
     "Datum B; the dowels' float in them is the largest share of stack S3"),
    ("04 Cam Ring", "Notch in the outside diameter", lambda f: f.kind == "plane" and near(f.c[2], 2.16, 0.02), 2,
     "yellow", "A machined mark; grey isn't one of the four classes"),
    (("03 Front End Plate", "05 Rear End Plate"), "Outer face",
     lambda f: f.kind == "plane" and f.ny() > 0.999 and near(abs(f.c[1]), 1.290, 0.002) and f.area > 8, 1, "orange",
     "Plate thickness is in stack S5. The rear plate seats on the housing's rear wall (its datum A, stack S7); the "
     "cover's spigot clamps the front plate and seals its outer-face pockets"),
    (("03 Front End Plate", "05 Rear End Plate"), "Outside diameter, Ø4.375",
     lambda f: f.kind == "cylinder" and near(f.d, 4.375, 0.001), 1, "orange", "The cartridge's outside diameter in "
     "stack S6"),
    (("03 Front End Plate", "05 Rear End Plate"), "Bushing bore, Ø0.875",
     lambda f: f.kind == "cylinder" and near(f.d, 0.875, 0.001), 1, "orange", "The bushing's press fit; its position "
     "to the dowel holes is in stack S3"),
    (("03 Front End Plate", "05 Rear End Plate"), "Dowel holes, Ø0.1881",
     lambda f: f.kind == "cylinder" and near(f.d, 0.1881, 0.0002), 2, "orange", "The dowels' float in them is in "
     "stack S3"),
    (("03 Front End Plate", "05 Rear End Plate"), "Seat for the bushing's flange",
     lambda f: f.kind == "plane" and f.ny() > 0.999 and near(abs(f.c[1]), 1.165, 0.002) and near(f.area, 0.41, 0.01),
     1, "orange", "The bushing's flange seats on it (the bushing's datum A); in the rear plate, the shaft's thrust goes "
     "through it (Q35)"),
    ("05 Rear End Plate", "Anti-rotation pin hole and its floor",
     lambda f: near(f.r, 1.30, 0.02) and abs(f.c[0]) < 0.01 and (
         (f.kind == "cylinder" and near(f.d, 0.1873, 0.0002)) or (f.kind == "plane" and ay(f, 1.040))),
     2, "orange", "The hole's size, position and depth are in stacks S6 and S7"),
    ("09 Bushing", "Outside diameter, Ø0.875", lambda f: f.kind == "cylinder" and near(f.d, 0.875, 0.001), 1, "orange",
     "Its press fit in the end plate, and its datum B; its wall variation is in stack S3"),
    ("09 Bushing", "Flange's outer face", lambda f: f.kind == "plane" and ay(f, 1.290) and near(f.area, 0.593, 0.01),
     1, "orange", "The thrust face for the shaft's collar (Q35); it also bears on the housing's rear wall"),
    ("09 Bushing", "Flange's underside", lambda f: f.kind == "plane" and ay(f, 1.165) and near(f.area, 0.384, 0.01),
     1, "orange", "It seats on the end plate: the bushing's datum A"),
    ("06 Rotor", "Bore, Ø0.6255", lambda f: f.kind == "cylinder" and near(f.d, 0.6255, 0.0002), 1, "orange",
     "Datum B: the outside diameter's runout to it is in stack S3, and it fits the shaft's rotor seat"),
    ("08 Shaft", "Shoulder at Y 2.20", lambda f: f.kind == "plane" and ay(f, 2.200) and f.ny() > 0.999, 1, "orange",
     "The inner magnet hub seats against it, and the hub nut clamps the hub to it (Q35)"),
    ("08 Shaft", "Keyseats for the rotor key and the hub key",
     lambda f: (f.kind == "plane" and (abs(f.n[0]) > 0.999 or abs(f.n[2]) > 0.999))
     or (f.kind == "cylinder" and abs(f.axis[2]) > 0.999), 10, "yellow",
     "To match the rotor's keyway and the keys, which the team made yellow: a standard key fit, in no stack"),
    ("08 Shaft", "Free diameters, thread and ends",
     lambda f: (f.kind == "cylinder" and abs(f.axis[1]) > 0.999 and (
         (near(f.d, 0.625, 0.0005) and 1.40 < f.y0 and f.y1 < 2.25) or near(f.d, 0.875, 0.001)
         or near(f.d, 0.375, 0.001)))
     or (f.kind == "plane" and f.ny() > 0.999 and (ay(f, -1.240) or ay(f, 3.850))), 5, "yellow",
     "No fit, seal or running face: the Ø0.625 between the collar and the hub seat, the collar's outside, the 3/8-24 "
     "thread and the two ends"),
    ("02 Front Cover", "O-ring groove",
     lambda f: (f.kind == "cylinder" and near(f.d, 4.155, 0.001))
     or (f.kind == "plane" and (ay(f, -1.452) or ay(f, -1.640)) and near(f.area, 1.46, 0.02)), 3, "orange",
     "The gland of the O-ring that seals the front joint"),
    ("02 Front Cover", "Flange face", lambda f: f.kind == "plane" and ay(f, -2.175, 0.008) and f.area > 12, 1, "orange",
     "Its distance from the spigot's end face is the largest share of stack S5"),
    ("01 Housing", "Galleries",
     lambda f: 1.9 < f.r < 2.6 and f.y0 > -1.30 and f.y1 < 1.30 and f.area > 0.005 and f.cls != "orange", 28, "amber",
     "As-cast from the core: the galleries draw the other way from the outside, so the core forms them (CAD check, "
     "cast parts). The drilled Ø0.125 holes to the can space stay yellow"),
    ("13 Motor Adapter", "Motor face", lambda f: f.kind == "plane" and ay(f, 6.450) and f.area > 20, 1, "orange",
     "The motor's C-face seats on it: parallel within 0.002 to A"),
    ("13 Motor Adapter", "Pilot bore", lambda f: f.kind == "cone" and f.r < 0.01 and near(f.c[1], 6.24, 0.02), 1,
     "orange", "It centres the motor: position Ø0.004 to A and B, stack S8. It must become a straight machined bore "
     "(CAD check, point 1)"),
    ("13 Motor Adapter", "Faces that bolt to the housing",
     lambda f: f.kind == "plane" and ay(f, 2.040) and f.ny() > 0.999, 4, "orange",
     "Datum A: they seat on the housing's rear face, which is orange"),
    ("13 Motor Adapter", "Window walls, corners and blends, and the rounds inside",
     lambda f: (f.kind == "plane" and near(f.area, 1.422, 0.01))
     or (f.kind == "cylinder" and near(f.d, 1.000, 0.002) and f.c[1] > 5)
     or (f.kind == "blend" and 2.8 < f.r < 3.3 and f.c[1] > 3.5)
     or (f.kind == "torus" and near(f.r, 2.78, 0.02)), 44, "amber",
     "As-cast from the core: the inside and the four side windows draw to the rear, the other way from the outside "
     "(CAD check, cast parts). The team had begun this: 2 of each set of 8 window blends were amber"),
]


def apply_fixes(parts):
    """Apply FIXES; return [(part, what, found, changed, from-classes, class, why)]."""
    log = []
    for names, what, test, count, cls, why in FIXES:
        for name in (names,) if isinstance(names, str) else names:
            hit = [f for f in parts[name][2] if test(f)]
            if len(hit) != count:
                sys.exit(f"{name}, {what}: found {len(hit)} faces, expected {count}")
            before = Counter(f.cls for f in hit if f.cls != cls)
            for f in hit:
                f.cls = cls
            log.append((name, what, len(hit), sum(before.values()), before, cls, why))
    return log


# ---------- checks ----------

def unclassed(parts):
    return [(n, f.cls) for n, (_, _, faces) in parts.items() for f in faces if f.cls not in CLASSES]


def repeats(parts):
    """Sets of faces repeated round the shaft axis whose classes differ."""
    out = []
    for name, (_, _, faces) in parts.items():
        groups = defaultdict(list)
        for f in faces:
            groups[(f.kind, round(f.area, 3), round(f.r, 2), round(f.y0, 2), round(f.y1, 2),
                    round(f.d, 4) if f.d else None)].append(f)
        for key, fs in groups.items():
            classes = Counter(f.cls for f in fs)
            if len(fs) > 1 and len(classes) > 1:
                out.append((name, key, classes))
    return out


def samples(f, n=12):
    """Points inside face f, on an n × n grid of its (u, v) bounds."""
    s = BRepAdaptor_Surface(f.face)
    u0, u1, v0, v1 = BRepTools.UVBounds_s(f.face)
    clf = BRepClass_FaceClassifier()
    pts = []
    for i in range(n):
        for j in range(n):
            u = u0 + (i + 0.5) * (u1 - u0) / n
            v = v0 + (j + 0.5) * (v1 - v0) / n
            clf.Perform(f.face, gp_Pnt2d(u, v), 1e-7)
            if clf.State() == TopAbs_IN:
                pts.append((s.Value(u, v), normal(s, u, v, f.face)))
    return pts


def normal(s, u, v, face):
    p = BRepLProp_SLProps(s, u, v, 1, 1e-9)
    if not p.IsNormalDefined():
        return None
    n = p.Normal()
    if face.Orientation() == TopAbs_REVERSED:
        n.Reverse()
    return n


def touching(a, b):
    """Share of a's sample points that lie on b, within CONTACT_GAP, with the two faces facing each other."""
    pts = samples(a)
    if not pts:
        return 0.0
    surf = BRep_Tool.Surface_s(b.face)
    sb = BRepAdaptor_Surface(b.face)
    clf = BRepClass_FaceClassifier()
    hits = 0
    for p, n in pts:
        proj = GeomAPI_ProjectPointOnSurf(p, surf)
        if proj.NbPoints() == 0 or proj.LowerDistance() > CONTACT_GAP * MM:
            continue
        u, v = proj.LowerDistanceParameters()
        clf.Perform(b.face, gp_Pnt2d(u, v), 1e-7)
        if clf.State() not in (TopAbs_IN, TopAbs_ON):
            continue
        nb = normal(sb, u, v, b.face)
        if n is not None and nb is not None and n.Dot(nb) < -0.99:
            hits += 1
    return hits / len(pts)


def contacts(parts):
    """Pairs of faces of two parts that touch or run together: [(face a, face b)]."""
    faces = [f for _, _, fs in parts.values() for f in fs if f.kind in ("plane", "cylinder", "cone") and f.area > 0.01]
    gap = CONTACT_GAP * MM
    out = []
    for i, a in enumerate(faces):
        for b in faces[i + 1:]:
            if a.part == b.part or a.kind != b.kind:
                continue
            bb = Bnd_Box()
            bb.Add(b.box)
            bb.Enlarge(gap)
            if a.box.IsOut(bb):
                continue
            if a.kind == "plane" and sum(x * y for x, y in zip(a.n, b.n)) > -0.999:
                continue
            if a.kind == "cylinder" and abs(a.d - b.d) > 2 * CONTACT_GAP:
                continue
            small, large = (a, b) if a.area <= b.area else (b, a)
            if touching(small, large) >= 0.05:
                out.append((a, b))
    return out


def mismatched(pairs):
    return [(a, b) for a, b in pairs if a.cls != b.cls]


def where(f):
    if f.kind == "plane":
        return f"plane at Y {f.c[1]:.3f}" if f.ny() > 0.999 else f"plane {f.r:.2f} from the axis"
    if f.kind == "cylinder":
        return f"Ø{f.d:.4f}"
    return f"{f.kind}, Y {f.y0:.2f} to {f.y1:.2f}"


# ---------- writing ----------

ENTITY = re.compile(r"#(\d+)=((?:[^;']|'[^']*')*);", re.S)
CHAIN = ("SURFACE_STYLE_USAGE", "SURFACE_SIDE_STYLE", "SURFACE_STYLE_FILL_AREA", "FILL_AREA_STYLE",
         "FILL_AREA_STYLE_COLOUR", "COLOUR_RGB")
MDGPR = re.compile(r"(MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION\('[^']*',\()(.*?)(\),\s*#\d+\))$", re.S)


def entities(text):
    """{id: (start, end, body)} for every entity of the file's DATA section."""
    return {int(m.group(1)): (m.start(), m.end(), m.group(2))
            for m in ENTITY.finditer(text, text.index("\nDATA;"))}


def refs(body):
    return [int(i) for i in re.findall(r"#(\d+)", body)]


def styles(text):
    """How the file colours its faces: each face's class, and what is needed to change it."""
    ents = entities(text)
    kind = {i: b.lstrip().split("(", 1)[0] for i, (_, _, b) in ents.items()}
    psa = {}                                   # presentation style -> class
    for i in ents:
        if kind[i] != "PRESENTATION_STYLE_ASSIGNMENT":
            continue
        j = i
        for step in CHAIN:
            j = next(r for r in refs(ents[j][2]) if kind[r] == step)
        rgb = tuple(round(float(v) * 255) for v in ents[j][2].rstrip(")").split(",")[1:4])
        psa[i] = next((n for n, (value, _) in CLASSES.items() if value == rgb), OTHER.get(rgb, f"rgb{rgb}"))
    override, body_style, owner, group = {}, {}, {}, {}
    for i, (_, _, b) in ents.items():
        if kind[i] == "OVER_RIDING_STYLED_ITEM":
            p, face, item = re.fullmatch(r"OVER_RIDING_STYLED_ITEM\('[^']*',\(#(\d+)\),#(\d+),#(\d+)\)",
                                         re.sub(r"\s+", "", b)).groups()
            override[int(face)] = (i, int(p))
        elif kind[i] == "STYLED_ITEM":
            p, item = re.fullmatch(r"STYLED_ITEM\('[^']*',\(#(\d+)\),#(\d+)\)", re.sub(r"\s+", "", b)).groups()
            body_style[int(item)] = (i, int(p))
        elif kind[i] == "MANIFOLD_SOLID_BREP":
            shell = refs(b)[0]
            for face in refs(ents[shell][2]):
                owner[face] = i
        elif kind[i] == "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION":
            for item in refs(MDGPR.fullmatch(b).group(2)):
                group[item] = i
    cls = {face: psa[override[face][1]] if face in override else psa[body_style[owner[face]][1]] for face in owner}
    return ents, psa, override, body_style, owner, group, cls


def restyle(text, faces):
    """The file's text with each face given its class: only style entities change."""
    ents, psa, override, body_style, owner, group, cls = styles(text)
    style_of = {c: min(p for p, k in psa.items() if k == c) for c in CLASSES}
    edits, added, extra = {}, [], defaultdict(list)
    next_id = max(ents) + 1
    for f in faces:
        if cls[f.sid] == f.cls:
            continue
        if f.sid in override:                  # the face has its own style: point it at the new colour
            item, p = override[f.sid]
            edits[item] = ents[item][2].replace(f"(#{p})", f"(#{style_of[f.cls]})", 1)
        else:                                  # it took its part's colour: give it its own style
            styled = body_style[owner[f.sid]][0]
            added.append(f"#{next_id}=OVER_RIDING_STYLED_ITEM('',(#{style_of[f.cls]}),#{f.sid},#{styled});")
            extra[group[styled]].append(next_id)
            next_id += 1
    for g, new in extra.items():
        head, items, tail = MDGPR.fullmatch(ents[g][2]).groups()
        lines = [",".join(f"#{i}" for i in new[k:k + 8]) for k in range(0, len(new), 8)]
        edits[g] = head + items + ",\n" + ",\n".join(lines) + tail
    out = text
    for i in sorted(edits, key=lambda i: ents[i][0], reverse=True):
        start, end, _ = ents[i]
        out = out[:start] + f"#{i}={edits[i]};" + out[end:]
    end_data = out.index("ENDSEC;", out.index("\nDATA;"))
    out = out[:end_data] + "".join(line + "\n" for line in added) + out[end_data:]
    return out, len(edits) - len(extra), len(added)


def signature(parts):
    """Each part's volume, and each face's class keyed by where the face is."""
    vols, classes = {}, {}
    for name, (_, shape, faces) in parts.items():
        p = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, p)
        vols[name] = p.Mass() / MM**3
        for f in faces:
            classes[(name, f.kind, round(f.area, 4), *(round(x, 3) for x in f.c))] = f.cls
    return vols, classes


# ---------- report ----------

def area_table(parts, title):
    print(f"\n### {title}\n")
    print("| Part | Faces | " + " | ".join(f"{c.capitalize()}, in²" for c in CLASSES) + " | Not a class |")
    print("|---|---|" + "---|" * (len(CLASSES) + 1))
    for name in sorted(parts):
        faces = parts[name][2]
        area = defaultdict(float)
        for f in faces:
            area[f.cls if f.cls in CLASSES else "other"] += f.area
        cells = [f"{area[c]:.2f}" if area[c] else "—" for c in CLASSES]
        other = f"{area['other']:.2f}" if area["other"] else "—"
        print(f"| {name} | {len(faces)} | " + " | ".join(cells) + f" | {other} |")


def check_report(parts, pairs, label):
    rep, bad = repeats(parts), mismatched(pairs)
    print(f"\n### Checks, {label}\n")
    print(f"- Faces not in one of the four classes: {len(unclassed(parts))}"
          + (f" ({', '.join(f'{n}: {c}' for n, c in unclassed(parts))})" if unclassed(parts) else ""))
    print(f"- Sets of repeated faces with more than one class: {len(rep)}")
    for name, key, classes in rep:
        kind, area, r, y0, y1, d = key
        what = f"Ø{d}" if d else kind
        print(f"  - {name}: {sum(classes.values())} × {what}, {area} in² each, {r} from the axis, Y {y0} to {y1}: "
              + ", ".join(f"{n} {c}" for c, n in classes.items()))
    print(f"- Faces that touch or run together: {len(pairs)} pairs, {len(bad)} in different classes")
    for a, b in bad:
        print(f"  - {a.part}, {where(a)} ({a.cls}) against {b.part}, {where(b)} ({b.cls})")
    return rep, bad


def main():
    parts = read(TEAM)
    if len(parts) != 12:
        sys.exit(f"expected the 12 parts the team makes, found {len(parts)}")
    text_cls = styles(TEAM.read_text())[-1]
    faces = [f for p in parts.values() for f in p[2]]
    if len({f.sid for f in faces}) != len(faces) or any(text_cls.get(f.sid) != f.cls for f in faces):
        sys.exit("the faces' STEP entities don't match the CAD reader's colours")
    print(f"## Surface classing: {TEAM.name}\n")
    print(f"{len(parts)} parts, {sum(len(p[2]) for p in parts.values())} faces. Areas in in².")
    print("\n### Key\n")
    print("| Colour | Class |")
    print("|---|---|")
    for name, (_, meaning) in CLASSES.items():
        print(f"| {name.capitalize()} | {meaning} |")

    area_table(parts, "As received")
    pairs = contacts(parts)
    check_report(parts, pairs, "as received")

    log = apply_fixes(parts)
    print("\n### Fixes\n")
    print("| Part | Faces | Found | Changed from | To | Why |")
    print("|---|---|---|---|---|---|")
    for name, what, found, changed, before, cls, why in log:
        frm = ", ".join(f"{n} {c}" for c, n in sorted(before.items())) or "none (already right)"
        print(f"| {name} | {what} | {found} | {frm} | {cls} | {why} |")
    total = sum(entry[3] for entry in log)
    print(f"\n{total} faces changed in all.")

    area_table(parts, "Classed")
    rep, bad = check_report(parts, pairs, "classed")
    if unclassed(parts) or rep or bad:
        sys.exit("the classed parts fail a check")

    vols, classes = signature(parts)
    text = TEAM.read_text()
    out, repointed, added = restyle(text, [f for p in parts.values() for f in p[2]])
    OUT.write_text(out)
    old_ents, new_ents = entities(text), entities(out)
    styling = ("OVER_RIDING_STYLED_ITEM", "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION")
    changed = [i for i in old_ents if old_ents[i][2] != new_ents[i][2]]
    if any(not new_ents[i][2].startswith(styling) for i in changed):
        sys.exit("an entity other than a face style changed")
    back = read(OUT)
    vols2, classes2 = signature(back)
    if set(vols) != set(vols2) or any(abs(vols[n] - vols2[n]) > 1e-9 * vols[n] for n in vols):
        sys.exit("the written file's parts differ from the team's")
    if classes != classes2:
        diff = [k for k in classes if classes2.get(k) != classes[k]]
        sys.exit(f"{len(diff)} faces read back with the wrong class, e.g. {diff[:3]}")
    print(f"\nWritten to {OUT.relative_to(ROOT)}: {repointed} face styles pointed at a new colour and {added} added; "
          f"no other entity changed. Read back, the {len(vols)} parts have the same volumes and all {len(classes)} "
          f"faces are in the class meant.")


if __name__ == "__main__":
    main()
