"""Drawings of the bought parts, one B-size sheet each, on the team's own drawing template.

The handout wants a drawing of every part, bought ones included, with fasteners the only exception: overall
dimensions, the maker's name and part number in a note, and our part number in the title block
(docs/requirements.md, "Final deliverables"). D49 has these drawn here, in code, instead of in Onshape like the parts
we make.

Each sheet starts from the team's template (cad/drawings/2026-12-10/template/, kept as received), so it matches the
team's drawings. The title block is filled in, a revision table is added at Initial Release, and the template's notes
are replaced with the part's own. The views are hidden-line projections of a 3D model, in third-angle projection:

- R3-14, the motor: WEG's own STEP (cad/vendor/). Its sizes are measured from the model, not typed in.
- R3-10, R3-11 and R3-12, the KTR MINEX-S SA 60/8 coupling: modelled here from KTR's catalog table (mm, converted).
  KTR gives no wall, flange or magnet thickness, so those are drawn approximately and not dimensioned.
- R3-15a and R3-15b, the keys; R3-16 and R3-17, the dowel pins; R3-18, the cover O-ring: modelled from the
  makers' catalog sizes.
- R3-23 and R3-24, the hub nut and washer: modelled from their standards' sizes (ASME B18.2.2 and B18.21.1). They
  are fasteners, which need no drawing, but are drawn at the user's request (D49, update of 2026-12-10).

Every dimension is reference unless it carries a tolerance: the maker controls the part. The sources are in
docs/references.md and the choices in docs/decisions.md (D49, D50).

Writes cad/drawings/bought/<part number> <title>.pdf and .dxf, and prints what it measured.

    uv run cad/drawings/bought_parts.py            # every part
    uv run cad/drawings/bought_parts.py R3-14      # one or more parts
    uv run cad/drawings/bought_parts.py --compare  # KTR's coupling against the hubs and can in the team's CAD
"""
import math
import re
import textwrap
import sys
from pathlib import Path

import build123d as bd
import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from ezdxf.addons.drawing import Frontend, RenderContext  # noqa: E402
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration  # noqa: E402
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend  # noqa: E402

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "2026-12-10" / "template" / "Drawing_Template.dxf"
OUT = HERE / "bought"
MOTOR_STEP = HERE.parent / "vendor" / "00236ET3E56C-S.STEP"

MM = 25.4
DATE = "12/10/2026"          # the template's date format
DRAWN_BY = ""                # the drafter's name, for the title block
FRAME = (0.525, 0.500, 16.525, 10.500)   # the template's border, in
TEXT = 0.12                  # text and dimension height, in
NOTE_WIDTH = 86              # characters on a line of the notes, which run at 0.10 in beside the title block

# KTR MINEX-S SA 60/8 with a stainless containment shroud: KTR catalog p. 214 and KTR-N 46510 EN Table 1, in mm.
KTR = {
    "DI1": 35.0, "LI1": 36.3,                       # internal rotor: diameter and length
    "di": (12.0, 22.0),                             # internal rotor finish bore, min and max
    "DS1": 59.0, "DS2": 75.0, "DS3": 89.0,          # shroud: cup diameter, bolt circle, flange diameter
    "DS4": 5.5, "ZS": 8, "LS": 50.0,                # shroud: hole diameter, hole count, length
    "da": (9.0, 32.0),                              # external rotor finish bore, min and max
    "DA1": 50.0, "DA2": 94.5,                       # external rotor: hub and body diameters
    "LA1": 66.0, "LA2": 19.0, "LA3": 28.0,          # external rotor: length, hub length, bore length
}
# Not in KTR's tables: drawn only so the parts look right, never dimensioned.
SHROUD_WALL = 1.0 / MM
SHROUD_FLANGE = 6.0 / MM
ROTOR_CAVITY = 64.0 / MM

H7_UP_TO_18MM = 0.0007       # IT7 for 10-18 mm bores is 18 um (ISO 286), so H7 is +.0007/-.0000 in


def inch(x, dec=3):
    """An inch value the ASME way, without a leading zero: .500, 1.429."""
    s = f"{x:.{dec}f}"
    return s[1:] if s.startswith("0.") else s


# --- Views -------------------------------------------------------------------------------------------------------


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _points(e, n):
    """n + 1 points along an edge, evenly in its curve parameter, read straight from OpenCascade's curve over the
    edge's own range. (build123d's position_at walks off the end of hidden-line output edges.) None for a degenerate
    edge."""
    from OCP.BRepAdaptor import BRepAdaptor_Curve

    try:
        c = BRepAdaptor_Curve(e.wrapped)
        u0, u1 = c.FirstParameter(), c.LastParameter()
        out = []
        for i in range(n + 1):
            p = c.Value(u0 + (u1 - u0) * i / n)
            out.append(bd.Vector(p.X(), p.Y(), p.Z()))
        return out
    except Exception:  # OCP raises Standard_Failure, which isn't importable as a class
        return []


def _poly_hlr(shape, toward, right, deflection):
    """Visible and hidden edges by OpenCascade's polygonal hidden-line removal, which works on a mesh of the shape.
    WEG's STEP has spline surfaces whose silhouettes the exact method (project_to_viewport) loses; on a mesh they come
    out whole. The edges are short straight segments, in the same 2D frame as project_to_viewport's."""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.HLRBRep import HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape

    BRepMesh_IncrementalMesh(shape.wrapped, deflection, False, 0.1, True)
    algo = HLRBRep_PolyAlgo(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*toward), gp_Dir(*right))))
    algo.Update()
    hlr = HLRBRep_PolyHLRToShape()
    hlr.Update(algo)

    def edges(*compounds):
        return [e for c in compounds if not c.IsNull() for e in bd.Compound(c).edges()]

    return (edges(hlr.VCompound(), hlr.Rg1LineVCompound(), hlr.OutLineVCompound()),
            edges(hlr.HCompound(), hlr.Rg1LineHCompound(), hlr.OutLineHCompound()))


def _chain(segments, tol=1e-6):
    """Join line segments that meet end to end into runs of points, so a meshed view is a few thousand polylines
    rather than tens of thousands of lines."""
    def key(p):
        return (round(p[0] / tol), round(p[1] / tol))

    ends = {}
    for i, (a, b) in enumerate(segments):
        ends.setdefault(key(a), []).append(i)
        ends.setdefault(key(b), []).append(i)
    used = [False] * len(segments)

    def walk(point, run):
        while True:
            nxt = [j for j in ends[key(point)] if not used[j]]
            if len(nxt) != 1 or len(ends[key(point)]) != 2:
                return
            j = nxt[0]
            used[j] = True
            a, b = segments[j]
            point = b if key(a) == key(point) else a
            run.append(point)

    runs = []
    for i, (a, b) in enumerate(segments):
        if used[i]:
            continue
        used[i] = True
        forward, backward = [a, b], [a]
        walk(b, forward)
        walk(a, backward)
        runs.append(backward[:0:-1] + forward)
    return runs


class View:
    """One orthographic view of a shape, placed on a sheet.

    `toward` points from the part to the viewer and `up` is the model direction that reads upward on the sheet. The
    view's 2D frame is build123d's for project_to_viewport: right = up × toward, so every model point can be placed
    on the sheet the same way the projected edges are.
    """

    def __init__(self, sheet, shape, toward, up, centre, scale, hidden=True, label=None, unit=1.0, mesh=None):
        """`unit` is model units per inch: 25.4 for a model in mm, such as WEG's STEP, which is projected as read
        (build123d measures the edges of a scaled shape wrongly). Model points are then given in mm too. `mesh`, a
        deflection in model units, projects a mesh of the shape instead of its exact surfaces (see _poly_hlr)."""
        self.sheet, self.scale = sheet, scale
        self.k = scale / unit       # sheet inches per model unit
        self.toward = _unit(toward)
        self.right = _unit(_cross(up, self.toward))
        self.up = _cross(self.toward, self.right)
        if mesh:
            visible, hidden_edges = _poly_hlr(shape, self.toward, self.right, mesh)
        else:
            visible, hidden_edges = shape.project_to_viewport(tuple(1000 * c for c in self.toward), up,
                                                              look_at=(0, 0, 0))
        self.skipped = 0
        xs, ys = [], []
        for e in visible:
            for p in _points(e, 4):
                xs.append(p.X)
                ys.append(p.Y)
        self.lo = (min(xs), min(ys))
        self.hi = (max(xs), max(ys))
        mid = ((self.lo[0] + self.hi[0]) / 2, (self.lo[1] + self.hi[1]) / 2)
        self.offset = (centre[0] - self.k * mid[0], centre[1] - self.k * mid[1])
        for layer, edges in (("VISIBLE", visible), ("HIDDEN", hidden_edges if hidden else [])):
            if mesh:
                segments = [((e.start_point().X, e.start_point().Y), (e.end_point().X, e.end_point().Y))
                            for e in edges]
                for run in _chain(segments):
                    self.sheet.msp.add_lwpolyline([self._2d(bd.Vector(*q)) for q in run],
                                                  dxfattribs={"layer": layer})
            else:
                for e in edges:
                    self._edge(e, layer)
        if self.skipped:
            print(f"{sheet.number}: {self.skipped} degenerate edges left out of a view")
        if label:
            x, y = self.sheet_box()[0]
            self.sheet.text(label, (centre[0], y - 0.45), attach=8)

    def to_sheet(self, p):
        """A model point (x, y, z) on the sheet."""
        return (self.offset[0] + self.k * _dot(p, self.right), self.offset[1] + self.k * _dot(p, self.up))

    def sheet_box(self):
        """The view's extent on the sheet: (lower left, upper right)."""
        return ((self.offset[0] + self.k * self.lo[0], self.offset[1] + self.k * self.lo[1]),
                (self.offset[0] + self.k * self.hi[0], self.offset[1] + self.k * self.hi[1]))

    def _2d(self, p):
        return (self.offset[0] + self.k * p.X, self.offset[1] + self.k * p.Y)

    def _edge(self, e, layer):
        msp = self.sheet.msp
        if e.geom_type == bd.GeomType.CIRCLE and e.is_closed:
            msp.add_circle(self._2d(e.arc_center), self.k * e.radius, dxfattribs={"layer": layer})
            return
        if e.geom_type == bd.GeomType.LINE:
            n, points = 1, [e.start_point(), e.end_point()]
        else:
            n = max(8, min(400, int(self.k * e.length / 0.02)))
            points = _points(e, n)
        if not points:
            self.skipped += 1
        elif n == 1:
            msp.add_line(self._2d(points[0]), self._2d(points[1]), dxfattribs={"layer": layer})
        else:
            msp.add_lwpolyline([self._2d(q) for q in points], dxfattribs={"layer": layer})

    # --- Annotation, in model points ---

    def axis(self, p1, p2, extend=0.15):
        """A centre line through two model points, run past each by `extend` (sheet in)."""
        a, b = self.to_sheet(p1), self.to_sheet(p2)
        d = _unit((b[0] - a[0], b[1] - a[1], 0))
        self.sheet.msp.add_line((a[0] - extend * d[0], a[1] - extend * d[1]),
                                (b[0] + extend * d[0], b[1] + extend * d[1]), dxfattribs={"layer": "CENTER"})

    def centre_mark(self, c, r, extend=0.15):
        """Crossed centre lines over a circle of model radius r seen end on."""
        x, y = self.to_sheet(c)
        a = self.k * r + extend
        self.sheet.msp.add_line((x - a, y), (x + a, y), dxfattribs={"layer": "CENTER"})
        self.sheet.msp.add_line((x, y - a), (x, y + a), dxfattribs={"layer": "CENTER"})

    def circle_line(self, c, r):
        """A centre-line circle, such as a bolt circle."""
        self.sheet.msp.add_circle(self.to_sheet(c), self.k * r, dxfattribs={"layer": "CENTER"})

    def dim(self, p1, p2, offset, text="<>", horizontal=None, dec=3, tol=None, limits=None, beside=None):
        """A linear dimension between two model points. `offset` (sheet in) sets the dimension line from the farther
        point: positive is up for a horizontal dimension and right for a vertical one. The value is measured from
        the model; `text` may add to it ("Ø<>"). `tol` is ± and `limits` is (upper, lower) deviation. `beside`
        (sheet in, from the middle of the dimension line) moves the text out of a dimension too narrow to hold it."""
        a, b = self.to_sheet(p1), self.to_sheet(p2)
        if horizontal is None:
            horizontal = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        if horizontal:
            y = (max(a[1], b[1]) if offset > 0 else min(a[1], b[1])) + offset
            base, angle = ((a[0] + b[0]) / 2, y), 0
        else:
            x = (max(a[0], b[0]) if offset > 0 else min(a[0], b[0])) + offset
            base, angle = (x, (a[1] + b[1]) / 2), 90
        override = {"dimlfac": 1 / self.scale, "dimdec": dec}
        location = None
        if limits is not None:
            # ezdxf puts no prefix on limits, so the stacked limits are written here, upper over lower, and set
            # beside a vertical dimension line rather than across it
            value = math.dist(a, b) / self.scale
            prefix = text.replace("<>", "")
            text = f"{prefix}{inch(value + limits[0], dec)}\\P{prefix and '  '}{inch(value + limits[1], dec)}"
            if not horizontal:
                location = (base[0] + 0.40, base[1])
                override["dimtmove"] = 2
        if beside is not None:
            location = (base[0] + beside[0], base[1] + beside[1])
            override["dimtmove"] = 2
        d = self.sheet.msp.add_linear_dim(base=base, p1=a, p2=b, angle=angle, dimstyle="R3", text=text,
                                          location=location, override=override, dxfattribs={"layer": "DIM"})
        if tol is not None:
            d.set_tolerance(tol, hfactor=0.8, dec=dec)
        d.render()

    def leader(self, p, text, dx, dy):
        """A leader from a model point to a note `dx`, `dy` (sheet in) away."""
        self.sheet.leader(self.to_sheet(p), text, dx, dy)


# --- Sheet ---------------------------------------------------------------------------------------------------------


class Sheet:
    """The team's B-size template with one part's title block, revision table and notes filled in."""

    def __init__(self, number, title, scale, material, finish, notes):
        self.number, self.title = number, title
        self.doc = ezdxf.readfile(TEMPLATE)
        self.msp = self.doc.modelspace()
        self._styles()
        self._field(14.491, 1.544, title)
        self._field(14.525, 0.960, number)
        self._field(16.345, 0.960, "A")
        self._field(12.905, 0.630, scale)
        self._field(11.325, 2.140, DRAWN_BY or " ")
        self._field(12.125, 2.140, DATE)
        self._field(10.625, 0.780, material, height=0.055)
        self._field(11.825, 0.780, finish, height=0.055)
        self._field(0.691, 2.495, "NOTES: UNLESS OTHERWISE SPECIFIED", height=0.10)
        self._notes(notes)
        self._revisions([("A", "INITIAL RELEASE", DATE, " ")])

    def _styles(self):
        doc = self.doc
        doc.linetypes.add("HIDDEN", pattern=[0.1875, 0.125, -0.0625], description="Hidden __ __ __")
        doc.linetypes.add("CENTER", pattern=[1.0, 0.75, -0.0625, 0.125, -0.0625], description="Center ____ _ ____")
        doc.header["$LTSCALE"] = 1.0
        for name, linetype, weight in (("VISIBLE", "CONTINUOUS", 50), ("HIDDEN", "HIDDEN", 25),
                                       ("CENTER", "CENTER", 18), ("DIM", "CONTINUOUS", 18),
                                       ("NOTE", "CONTINUOUS", 18)):
            doc.layers.add(name, color=7, linetype=linetype, lineweight=weight)
        # ASME style: no leading zero, text horizontal and centred in the dimension line
        doc.dimstyles.new("R3", dxfattribs={
            "dimtxt": TEXT, "dimasz": TEXT, "dimexo": 0.0625, "dimexe": 0.125, "dimgap": 0.05, "dimdec": 3,
            "dimdsep": 46,  # a point, not the comma ezdxf's renderer otherwise prints
            "dimzin": 4, "dimtzin": 4, "dimtad": 0, "dimtih": 1, "dimtoh": 1, "dimtxsty": "ONSHAPE-STANDARD",
            "dimclrd": 7, "dimclre": 7, "dimclrt": 7,
        })
        # Onshape leaves some styles without a font and switches to its own symbol font inside the text; neither is
        # on this machine, so the renderer drew empty boxes. Both fall back to the template's Noto Sans.
        for style in doc.styles:
            if not style.dxf.get("font"):
                style.dxf.font = "NotoSans-Regular.ttf"
        for m in self.msp.query("MTEXT"):
            m.text = re.sub(r"\\f[^;]*;", "", m.text)
            if m.text.startswith("UNLESS OTHERWISE SPECIFIED, DIMENSIONS"):
                m.dxf.width = 1.55     # two lines, as in Onshape, not three over the tolerance lines below

    def _field(self, x, y, text, height=None, width=None):
        for e in self.msp.query("MTEXT"):
            p = e.dxf.insert
            if abs(p[0] - x) < 0.01 and abs(p[1] - y) < 0.01:
                e.text = text
                if height:
                    e.dxf.char_height = height
                if width:
                    e.dxf.width = width
                return
        raise LookupError(f"the template has no field at ({x}, {y}): has the template changed?")

    def _notes(self, notes):
        """Numbered notes under the template's heading, one MTEXT per line with a hanging indent, so nothing is left
        to the renderer's own wrapping. They must end above the border."""
        x, y, step = 0.691, 2.495 - 0.30, 0.165
        for i, note in enumerate(notes, 1):
            self.text(f"{i}.", (x, y), height=0.10)
            # no break inside a part number or before a unit: textwrap splits only on ASCII spaces, so these are tied
            # with no-break spaces, which print as spaces
            for word in (" °F", " IN-LBF", " PSI", " PSIG", " BAR", " 46510", " N1239", " B17", " B18", " UNF"):
                note = note.replace(word, "\u00a0" + word[1:])
            for line in textwrap.wrap(note, NOTE_WIDTH, break_on_hyphens=False):
                if y - 0.10 < FRAME[1] + 0.04:
                    raise ValueError(f"{self.number}: the notes run past the border; shorten them")
                self.text(line, (x + 0.3, y), height=0.10)
                y -= step

    def _revisions(self, rows):
        """A revision table in the top right corner, inside the border. The team's template has none."""
        widths = (0.40, 2.30, 0.90, 1.00)
        heads = ("REV", "DESCRIPTION", "DATE", "APPROVED")
        h = 0.22
        x1, y1 = FRAME[2], FRAME[3]
        x0 = x1 - sum(widths)
        n = len(rows) + 2
        for i in range(n + 1):
            self.msp.add_line((x0, y1 - i * h), (x1, y1 - i * h), dxfattribs={"layer": "TITLE_BLOCK"})
        self.msp.add_line((x0, y1), (x0, y1 - n * h), dxfattribs={"layer": "TITLE_BLOCK"})
        self.text("REVISIONS", ((x0 + x1) / 2, y1 - h / 2), height=0.08, attach=5)
        x = x0
        for w, head, *cells in zip(widths, heads, *rows):
            self.msp.add_line((x + w, y1 - h), (x + w, y1 - n * h), dxfattribs={"layer": "TITLE_BLOCK"})
            self.text(head, (x + w / 2, y1 - 1.5 * h), height=0.07, attach=5)
            for j, cell in enumerate(cells):
                self.text(cell, (x + w / 2, y1 - (2.5 + j) * h), height=0.07, attach=5)
            x += w

    def text(self, s, at, height=TEXT, attach=7):
        """MTEXT at a sheet point; `attach` is the MTEXT attachment point (7 top left, 5 middle centre)."""
        m = self.msp.add_mtext(s, dxfattribs={"layer": "NOTE", "char_height": height, "style": "ONSHAPE-STANDARD"})
        m.set_location(at, attachment_point=attach)
        return m

    def leader(self, tip, s, dx, dy):
        """A straight leader with an arrowhead at `tip` and a short shoulder, then the note."""
        knee = (tip[0] + dx, tip[1] + dy)
        side = 1 if dx >= 0 else -1
        end = (knee[0] + side * 0.125, knee[1])
        self.msp.add_line(tip, knee, dxfattribs={"layer": "DIM"})
        self.msp.add_line(knee, end, dxfattribs={"layer": "DIM"})
        d = _unit((tip[0] - knee[0], tip[1] - knee[1], 0))
        n = (-d[1], d[0])
        base = (tip[0] - TEXT * d[0], tip[1] - TEXT * d[1])
        w = TEXT / 6
        self.msp.add_solid([tip, (base[0] + w * n[0], base[1] + w * n[1]), (base[0] - w * n[0], base[1] - w * n[1])],
                           dxfattribs={"layer": "DIM"})
        self.text(s, (end[0] + side * 0.05, end[1]), attach=4 if side > 0 else 6)

    def save(self):
        OUT.mkdir(exist_ok=True)
        # named like the team's drawings in cad/drawings/2026-12-10: R3-10_Inner_Magnet_Rotor
        stem = OUT / f"{self.number}_{self.title.split(',')[0].title().replace(' ', '_')}"
        ezdxf.options.write_fixed_meta_data_for_testing = True   # no save date, so an unchanged sheet is unchanged
        self.doc.saveas(stem.with_suffix(".dxf"))
        fig = plt.figure(figsize=(17, 11))
        ax = fig.add_axes((0, 0, 1, 1))
        config = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
        backend = MatplotlibBackend(ax, adjust_figure=False)    # keep the 17 x 11 in page
        Frontend(RenderContext(self.doc), backend, config=config).draw_layout(self.msp, finalize=True)
        fig.set_size_inches(17, 11)
        ax.set_position((0, 0, 1, 1))
        ax.set_xlim(0, 17)
        ax.set_ylim(0, 11)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(stem.with_suffix(".pdf"), metadata={"CreationDate": None})
        plt.close(fig)
        print(f"wrote {stem.with_suffix('.pdf').relative_to(HERE.parent.parent)}")


# --- Shapes --------------------------------------------------------------------------------------------------------


def along_x(shape):
    """A shape built along +Z, turned to run along +X."""
    return bd.Rot(0, 90, 0) * shape


def ring_with_bore(od, length, bore):
    return along_x(bd.Cylinder(od / 2, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                   - bd.Cylinder(bore / 2, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))


def keyway(bore, key, length, x0=0.0):
    """A hub keyway for a square key at the top (+Z) of a bore along X, to ANSI B17.1's hub depth: bore + key/2 at
    the side wall, + 0.005 in clearance. Drawn only; the drawings call it up by the key it takes."""
    chord = (bore - math.sqrt(bore ** 2 - key ** 2)) / 2
    depth = bore - chord + key / 2 + 0.005 - bore / 2
    return bd.Pos(x0 + length / 2, 0, depth / 2) * bd.Box(length, key, depth)


# --- Parts ---------------------------------------------------------------------------------------------------------

FRONT = ((0, -1, 0), (0, 0, 1))     # looking along +Y: X to the right, Z up
RIGHT = ((1, 0, 0), (0, 0, 1))      # from +X: Y to the right, Z up
ISO = ((1, -1, 1), (0, 0, 1))
REFERENCE = "PURCHASED PART. DIMENSIONS ARE REFERENCE, FROM THE MAKER'S DATA, UNLESS TOLERANCED."
KTR_REFERENCE = "PURCHASED PART. DIMENSIONS ARE REFERENCE, FROM KTR'S CATALOG IN MM, UNLESS TOLERANCED."
KTR_METRIC = "KTR'S STANDARD KEYWAY IS METRIC (DIN 6885): CONFIRM THE INCH BORE AND KEYWAY WITH KTR."


def dowel(number, title, length, vendor, notes):
    """A hardened ground machine dowel pin, 3/16 in, ASME B18.8.2 standard series: chamfered one end, crowned the
    other. Diameter .1876/.1878 in (nominal + .0001/.0003)."""
    d = 0.1877
    pin = bd.Cylinder(d / 2, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    pin = bd.chamfer(pin.edges().sort_by(bd.Axis.Z)[0], 0.015)
    pin = bd.fillet(pin.edges().sort_by(bd.Axis.Z)[-1], 0.03)
    pin = along_x(pin)
    sheet = Sheet(number, title, "4:1", "ALLOY STEEL,\\PHARDENED", "GROUND", [
        REFERENCE,
        f"VENDOR: {vendor}.",
        "HARDENED GROUND MACHINE DOWEL PIN, STANDARD SERIES, PER ASME B18.8.2. LENGTH TOLERANCE PER ASME B18.8.2.",
        *notes,
    ])
    front = View(sheet, pin, *FRONT, centre=(5.5, 7.0), scale=4)
    front.axis((0, 0, 0), (length, 0, 0))
    front.dim((0, 0, d / 2), (length, 0, d / 2), 0.5, dec=3)
    front.dim((length, 0, -d / 2), (length, 0, d / 2), 0.6, text="Ø<>", dec=4, limits=(0.0001, -0.0001))
    end = View(sheet, pin, *RIGHT, centre=(11.0, 7.0), scale=4)
    end.centre_mark((0, 0, 0), d / 2)
    View(sheet, pin, *ISO, centre=(13.5, 4.5), scale=2, hidden=False, label="ISOMETRIC VIEW\\PSCALE 2:1")
    return sheet


def r3_16():
    return dowel("R3-16", "RING DOWEL PIN", 1.5, "ZORO (ZORO SELECT). VENDOR PART NO. 18R150DPSO, ZORO ITEM G1473403", [
        "USED ON: CAM RING R3-04 TO THE END PLATES R3-03 AND R3-05, 2 PER PUMP.",
    ])


def r3_17():
    return dowel("R3-17", "ANTI-ROTATION PIN", 0.5, "McMASTER-CARR. VENDOR PART NO. 98381A505", [
        "MINIMUM HARDNESS HRC 47; DOUBLE SHEAR STRENGTH 5,900 LBF (VENDOR'S DATA).",
        "USED ON: REAR END PLATE R3-05 TO HOUSING R3-01, PRESS FIT IN THE HOUSING (D48). 1 PER PUMP.",
    ])


def key(number, title, w, length, vendor, used):
    """A square machine key with both ends rounded (full radius), bought cut to length."""
    k = bd.extrude(bd.SlotOverall(length, w), amount=w)
    sheet = Sheet(number, title, "4:1", "1008-1045\\PCARBON STEEL", "PLAIN", [
        REFERENCE,
        f"VENDOR: McMASTER-CARR. VENDOR PART NO. {vendor}.",
        "ROUNDED-END MACHINE KEY, UNDERSIZED FOR A CLEARANCE FIT, ASME B17.1 CLASS 1 (VENDOR'S DATA).",
        f"USED ON: {used}",
    ])
    top = View(sheet, k, (0, 0, 1), (0, 1, 0), centre=(5.5, 8.0), scale=4, hidden=False)
    top.dim((-length / 2, w / 2, w), (length / 2, w / 2, w), 0.5)
    top.dim((length / 2, -w / 2, w), (length / 2, w / 2, w), 0.6, dec=4, limits=(0.0, -0.002))
    top.axis((-length / 2, 0, w), (length / 2, 0, w))
    front = View(sheet, k, *FRONT, centre=(5.5, 5.0), scale=4, hidden=False)
    front.dim((length / 2, 0, 0), (length / 2, 0, w), 0.6, dec=4, limits=(0.0, -0.002))
    View(sheet, k, *ISO, centre=(12.5, 6.0), scale=4, hidden=False, label="ISOMETRIC VIEW")
    return sheet


def r3_15a():
    return key("R3-15a", "ROTOR KEY", 0.1875, 0.5, "98870A696",
               "SHAFT R3-08 TO ROTOR R3-06. 1 PER PUMP. WETTED BY R-134a AND POE OIL.")


def r3_15b():
    return key("R3-15b", "HUB KEY", 0.125, 1.0, "98870A664",
               "SHAFT R3-08 TO INNER MAGNET ROTOR R3-10. 1 PER PUMP. WETTED BY R-134a AND POE OIL.")


def r3_18():
    """O-ring AS568-243 in Parker's HNBR compound N1239-70: ID 4.109 ±.028 in, cross-section .139 ±.004 in."""
    inside, cs = 4.109, 0.139
    ring = along_x(bd.Torus((inside + cs) / 2, cs / 2))
    sheet = Sheet("R3-18", "O-RING, FRONT COVER", "1:1", "HNBR, 70 SHORE A\\PPARKER N1239-70", "-", [
        REFERENCE,
        "VENDOR: PARKER HANNIFIN (O-RING & ENGINEERED SEALS). VENDOR PART NO. 2-243 N1239-70.",
        "SIZE AS568-243. COMPOUND N1239-70: HNBR, 70 SHORE A, FOR R-134a SERVICE (D50).",
        "LUBRICATE WITH POE OIL (R3-25) AT ASSEMBLY.",
        "USED ON: FRONT COVER R3-02 IN HOUSING R3-01 BORE, 1 PER PUMP.",
    ])
    r_out = inside / 2 + cs
    end = View(sheet, ring, *RIGHT, centre=(10.0, 6.4), scale=1)
    end.centre_mark((0, 0, 0), r_out)
    a = math.radians(135)
    end.leader((0, inside / 2 * math.cos(a), inside / 2 * math.sin(a)), f"Ø{inch(inside)} ±.028 ID", -0.9, 0.9)
    end.dim((0, -r_out, 0), (0, r_out, 0), -(r_out + 0.55), horizontal=True, text="(Ø<>)")
    side = View(sheet, ring, *FRONT, centre=(5.0, 6.4), scale=1)
    side.axis((-0.2, 0, 0), (0.2, 0, 0))
    side.dim((0, 0, r_out), (cs, 0, r_out), 0.4, horizontal=True, tol=0.004)
    View(sheet, ring, *ISO, centre=(14.2, 6.4), scale=0.5, hidden=False, label="ISOMETRIC VIEW\\PSCALE 1:2")
    return sheet


# The hub nut and washer: no material, maker's part number or locking chosen yet (docs/bom.md, Q21, Q35)
HUB_STACK_OPEN = ("MATERIAL, FINISH, VENDOR PART NO. AND LOCKING NOT YET CHOSEN (Q21, Q35). LOCK MECHANICALLY: NO"
                  " THREAD LOCKER IN THE CAN. NO TORQUE IS SET UNTIL THE LOCKING IS CHOSEN.")
HUB_STACK_VENDOR = "VENDOR: McMASTER-CARR, FOR THE PROTOTYPE (BOM). VENDOR PART NO. PER NOTE 4."


def r3_23():
    """Hex jam nut 3/8-24 UNF, ASME B18.2.2 (2010, Table 4): width across flats .551/.562, across corners .628/.650,
    jam nut thickness .210/.227 in. Drawn at the largest sizes, as the team's CAD has them: 9/16 across flats,
    0.227 thick, double chamfered 30° to a circle the width across flats, with a Ø.330 bore (the thread's minor
    diameter) countersunk 90° to Ø.375 on both faces."""
    f, h = 0.5625, 0.227
    g = f / math.cos(math.radians(30))
    rf = f / 2
    up = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    hexagon = bd.extrude(bd.RegularPolygon(g / 2, 6), h)              # corners on ±X, flats on ±Y
    run = (h / 2) / math.tan(math.radians(30))                        # the 30° chamfer grows outward this much
    profile = bd.Plane.XZ * bd.Polygon((0, 0), (rf, 0), (rf + run, h / 2), (rf, h), (0, h), align=None)
    nut = hexagon & bd.revolve(profile, bd.Axis.Z)
    csk = (0.375 - 0.330) / 2
    nut -= bd.Cylinder(0.330 / 2, h, align=up)
    nut -= bd.Cone(0.375 / 2, 0.330 / 2, csk, align=up)
    nut -= bd.Pos(0, 0, h - csk) * bd.Cone(0.330 / 2, 0.375 / 2, csk, align=up)
    nut = along_x(nut)                                                # axis on X, corners on ±Z, flats on ±Y
    sheet = Sheet("R3-23", "HUB NUT, 3/8-24 HEX JAM", "5:1", "NOT YET CHOSEN,\\PSEE NOTE 4", "SEE NOTE 4", [
        REFERENCE,
        HUB_STACK_VENDOR,
        "HEX JAM NUT, 3/8-24 UNF-2B, DOUBLE CHAMFERED, PER ASME B18.2.2.",
        HUB_STACK_OPEN,
        "USED ON: SHAFT R3-08, CLAMPS INNER MAGNET ROTOR R3-10 OVER WASHER R3-24. 1 PER PUMP. WETTED BY R-134a AND"
        " POE OIL.",
    ])
    front = View(sheet, nut, *FRONT, centre=(4.6, 6.6), scale=5)
    front.axis((0, 0, 0), (h, 0, 0), extend=0.4)
    front.dim((0, 0, rf), (h, 0, rf), 0.75, limits=(0.0, -0.017))
    end = View(sheet, nut, *RIGHT, centre=(9.4, 6.6), scale=5)
    end.centre_mark((h, 0, 0), g / 2)
    end.dim((h, -rf, -g / 4), (h, rf, -g / 4), -1.3, horizontal=True, limits=(0.0, -0.0115))
    end.dim((h, 0, -g / 2), (h, 0, g / 2), 1.2, horizontal=False, limits=(0.0005, -0.0215))
    a = math.radians(135)
    end.leader((h, 0.165 * math.cos(a), 0.165 * math.sin(a)), "3/8-24 UNF-2B THRU", -0.9, 2.5)
    View(sheet, nut, *ISO, centre=(13.6, 6.4), scale=3, hidden=False, label="ISOMETRIC VIEW\\PSCALE 3:1")
    return sheet


def r3_24():
    """Type A plain washer, 3/8 N (narrow, the SAE series), ASME B18.21.1-2009, which took in B18.22.1: inside
    diameter .406 +.015/-.005, outside diameter .812 +.015/-.007, thickness .065 (.051 to .080) in."""
    od, inside, t = 0.812, 0.406, 0.065
    washer = ring_with_bore(od, t, inside)
    sheet = Sheet("R3-24", "HUB WASHER, 3/8 TYPE A N", "5:1", "NOT YET CHOSEN,\\PSEE NOTE 4", "SEE NOTE 4", [
        REFERENCE,
        HUB_STACK_VENDOR,
        "TYPE A PLAIN WASHER, 3/8 N (NARROW, SAE), PER ASME B18.21.1 (FORMERLY B18.22.1).",
        HUB_STACK_OPEN,
        "USED ON: SHAFT R3-08, UNDER HUB NUT R3-23, AGAINST INNER MAGNET ROTOR R3-10. 1 PER PUMP. WETTED BY R-134a"
        " AND POE OIL.",
        "IN THE TEAM'S CAD THE BORE SITS ON THE ROOT FILLET OF THE SHAFT'S THREAD: A BORE CHAMFER OR A SMALLER"
        " FILLET IS STILL TO CHOOSE (CHECK).",
    ])
    front = View(sheet, washer, *FRONT, centre=(4.6, 6.6), scale=5)
    front.axis((0, 0, 0), (t, 0, 0), extend=0.4)
    front.dim((0, 0, od / 2), (t, 0, od / 2), 0.5, limits=(0.015, -0.014), beside=(0.45, 0.0))
    front.dim((t, 0, -od / 2), (t, 0, od / 2), 1.0, text="Ø<>", limits=(0.015, -0.007))
    end = View(sheet, washer, *RIGHT, centre=(9.6, 6.6), scale=5)
    end.centre_mark((t, 0, 0), od / 2)
    a = math.radians(225)
    end.leader((t, inside / 2 * math.cos(a), inside / 2 * math.sin(a)), "Ø.406 +.015/-.005 THRU", -1.6, -1.9)
    View(sheet, washer, *ISO, centre=(13.6, 6.4), scale=3, hidden=False, label="ISOMETRIC VIEW\\PSCALE 3:1")
    return sheet


def r3_10():
    """KTR's internal rotor: Ø35 × 36.3 mm, finish bored for the 0.500 in shaft step with a 1/8 in keyway."""
    od, length, bore = KTR["DI1"] / MM, KTR["LI1"] / MM, 0.500
    part = ring_with_bore(od, length, bore) - keyway(bore, 0.125, length)
    sheet = Sheet("R3-10", "INNER MAGNET ROTOR", "2:1", "HUB 1.4571 STAINLESS\\PSm2Co17 MAGNETS", "VENDOR STD", [
        KTR_REFERENCE,
        "VENDOR: KTR SYSTEMS GMBH. PART: MINEX-S SA 60/8 INTERNAL ROTOR, Sm2Co17, FINISH BORED.",
        f"FINISH BORE Ø.500 H7 (+{inch(H7_UP_TO_18MM, 4)}/-.0000) WITH A KEYWAY FOR THE 1/8 SQUARE HUB KEY R3-15b,"
        " ANSI B17.1. " + KTR_METRIC,
        "SUPPLIED WITH AN M5 SET SCREW, DIN EN ISO 4029: TIGHTEN TO 18 IN-LBF (KTR-N 46510).",
        "MATCHED SET WITH CAN R3-11 AND OUTER MAGNET ROTOR R3-12: 62 IN-LBF RATED TORQUE AT 68 °F.",
        "RUNS IN LIQUID R-134a AND POE OIL, -20 TO 150 °F. STRONG MAGNET: HANDLE PER KTR-N 46510.",
    ])
    front = View(sheet, part, *FRONT, centre=(4.2, 6.6), scale=2)
    front.axis((0, 0, 0), (length, 0, 0))
    front.dim((0, 0, od / 2), (length, 0, od / 2), 0.5)
    front.dim((length, 0, -od / 2), (length, 0, od / 2), 0.6, text="Ø<>")
    end = View(sheet, part, *RIGHT, centre=(8.6, 6.6), scale=2)
    end.centre_mark((length, 0, 0), od / 2)
    end.leader((length, bore / 2 * math.cos(math.radians(225)), bore / 2 * math.sin(math.radians(225))),
               f"Ø.500 H7 THRU\\PKEYWAY FOR 1/8 KEY (NOTE 3)", 1.6, -1.9)
    View(sheet, part, *ISO, centre=(13.3, 6.4), scale=1, hidden=False, label="ISOMETRIC VIEW\\PSCALE 1:1")
    return sheet


def r3_11():
    """KTR's containment shroud (can): a Ø59 mm cup, 50 mm long, on a Ø89 mm flange with 8 holes of Ø5.5 mm on a
    Ø75 mm circle. The mounting face is at X = 0 and the closed end at X = LS."""
    cup, flange_d, bc, hole = KTR["DS1"] / MM, KTR["DS3"] / MM, KTR["DS2"] / MM, KTR["DS4"] / MM
    length, n = KTR["LS"] / MM, KTR["ZS"]
    up = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    body = bd.Cylinder(cup / 2, length, align=up) + bd.Cylinder(flange_d / 2, SHROUD_FLANGE, align=up)
    body = bd.fillet(body.edges().sort_by(bd.Axis.Z)[-1], 2.0 / MM)
    body -= bd.Cylinder(cup / 2 - SHROUD_WALL, length - SHROUD_WALL, align=up)
    for i in range(n):
        a = math.radians(360 / n * (i + 0.5))
        body -= bd.Pos(bc / 2 * math.cos(a), bc / 2 * math.sin(a), 0) * bd.Cylinder(hole / 2, SHROUD_FLANGE, align=up)
    part = along_x(body)
    sheet = Sheet("R3-11", "CONTAINMENT CAN", "1:1", "1.4571 STAINLESS\\P(316Ti)", "VENDOR STD", [
        KTR_REFERENCE,
        "VENDOR: KTR SYSTEMS GMBH. PART: MINEX-S SA 60/8 CONTAINMENT SHROUD, STAINLESS 1.4571.",
        "MUST BE RATED FOR 300 PSIG AT 150 °F (PUMP DESIGN PRESSURE). KTR'S CATALOG GIVES 580 PSI (40 BAR), BUT"
        " KTR-N 46510 GIVES 232 PSI (16 BAR) FOR ALL STAINLESS SHROUDS: KTR TO CONFIRM IN WRITING BEFORE ORDER.",
        "KTR'S MOUNTING: 8X M5 CAP SCREWS, DIN EN ISO 4762 A2-70, AT 45 IN-LBF; SEALED BY AN O-RING OR A FLAT"
        " GASKET (R3-22) SIZED BY KTR.",
        "WALL AND FLANGE THICKNESS ARE NOT IN KTR'S CATALOG AND ARE DRAWN APPROXIMATELY.",
        "RUNS FULL OF LIQUID R-134a, -20 TO 150 °F. 3600 RPM MAXIMUM WITH A METAL SHROUD (KTR).",
    ])
    front = View(sheet, part, *FRONT, centre=(4.8, 6.6), scale=1, hidden=False)
    front.axis((0, 0, 0), (length, 0, 0))
    front.dim((0, 0, flange_d / 2), (length, 0, cup / 2), 0.4, horizontal=True)
    front.dim((length, 0, -cup / 2), (length, 0, cup / 2), 0.5, text="Ø<>")
    front.dim((0, 0, -flange_d / 2), (0, 0, flange_d / 2), -0.5, text="Ø<>")
    end = View(sheet, part, (-1, 0, 0), (0, 0, 1), centre=(9.6, 6.6), scale=1, hidden=False)
    end.centre_mark((0, 0, 0), flange_d / 2)
    end.circle_line((0, 0, 0), bc / 2)
    a = math.radians(360 / n * 3.5)        # a hole at the upper right as seen from the mounting face
    r = bc / 2 + hole / 2
    end.leader((0, r * math.cos(a), r * math.sin(a)), f"{n}X Ø{inch(hole)} THRU, EQ SP\\PON Ø{inch(bc)} BC",
               0.9, 0.9)
    View(sheet, part, *ISO, centre=(13.8, 6.3), scale=0.75, hidden=False, label="ISOMETRIC VIEW\\PSCALE 3:4")
    return sheet


def r3_12():
    """KTR's external rotor: a Ø94.5 mm magnet body on a Ø50 mm hub, 66 mm long. The magnet cavity opens to -X
    (toward the pump) and the hub, bored for the motor shaft, is at +X."""
    body_d, hub_d, length = KTR["DA2"] / MM, KTR["DA1"] / MM, KTR["LA1"] / MM
    hub_len, bore_len, bore = KTR["LA2"] / MM, KTR["LA3"] / MM, 0.625
    up = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    body = bd.Cylinder(body_d / 2, length - hub_len, align=up)
    body += bd.Pos(0, 0, length - hub_len) * bd.Cylinder(hub_d / 2, hub_len, align=up)
    body -= bd.Cylinder(ROTOR_CAVITY / 2, length - bore_len, align=up)
    body -= bd.Pos(0, 0, length - bore_len) * bd.Cylinder(bore / 2, bore_len, align=up)
    part = along_x(body) - keyway(bore, 0.1875, bore_len, x0=length - bore_len)
    sheet = Sheet("R3-12", "OUTER MAGNET ROTOR", "1:1", "HUB S355J2G3 STEEL\\PSm2Co17 MAGNETS", "VENDOR STD", [
        KTR_REFERENCE,
        "VENDOR: KTR SYSTEMS GMBH. PART: MINEX-S SA 60/8 EXTERNAL ROTOR, Sm2Co17, FINISH BORED.",
        f"FINISH BORE Ø.625 H7 (+{inch(H7_UP_TO_18MM, 4)}/-.0000) WITH A KEYWAY FOR THE MOTOR'S 3/16 SQUARE KEY,"
        " ANSI B17.1. " + KTR_METRIC,
        "SUPPLIED WITH AN M6 SET SCREW, DIN EN ISO 4029: TIGHTEN TO 42 IN-LBF (KTR-N 46510).",
        "THE MAGNET CAVITY'S SIZE IS NOT IN KTR'S CATALOG AND IS DRAWN APPROXIMATELY.",
        "RUNS IN AIR, OUTSIDE CAN R3-11. STRONG MAGNETS: SLIDE OVER THE CAN SLOWLY AND ON CENTER (KTR-N 46510).",
    ])
    front = View(sheet, part, *FRONT, centre=(4.6, 6.6), scale=1, hidden=False)
    front.axis((0, 0, 0), (length, 0, 0))
    front.dim((0, 0, body_d / 2), (length, 0, hub_d / 2), 0.45, horizontal=True)
    front.dim((length - hub_len, 0, hub_d / 2), (length, 0, hub_d / 2), 0.35, horizontal=True)
    front.dim((0, 0, -body_d / 2), (0, 0, body_d / 2), -0.5, text="Ø<>")
    front.dim((length, 0, -hub_d / 2), (length, 0, hub_d / 2), 0.5, text="Ø<>")
    end = View(sheet, part, *RIGHT, centre=(9.4, 6.6), scale=1, hidden=False)
    end.centre_mark((length, 0, 0), body_d / 2)
    end.leader((length, bore / 2 * math.cos(math.radians(225)), bore / 2 * math.sin(math.radians(225))),
               f"Ø.625 H7 ↧{inch(bore_len)}\\PKEYWAY FOR 3/16 KEY (NOTE 3)", -1.2, -2.2)
    View(sheet, part, *ISO, centre=(13.8, 6.3), scale=0.75, hidden=False, label="ISOMETRIC VIEW\\PSCALE 3:4")
    return sheet


def _cylinders(shape):
    """(face, radius, axis direction, axis point) for each cylindrical face of a shape."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder

    out = []
    for f in shape.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            d, p = c.Axis().Direction(), c.Axis().Location()
            out.append((f, c.Radius(), (d.X(), d.Y(), d.Z()), (p.X(), p.Y(), p.Z())))
    return out


def r3_14():
    """WEG's motor, from WEG's STEP, in WEG's mm and frame: the shaft runs along +X and the feet are at -Y. The
    extents come from a mesh, because the fan cover is an invalid solid whose exact bounding box runs past it. Sizes
    are measured in mm and kept in inches below; `mm()` turns a point back into the model's mm for the views."""
    motor = bd.import_step(MOTOR_STEP)
    lo, hi = [1e9] * 3, [-1e9] * 3
    for s in motor.solids():
        for v in s.tessellate(0.25)[0]:
            for i, c in enumerate((v.X / MM, v.Y / MM, v.Z / MM)):
                lo[i], hi[i] = min(lo[i], c), max(hi[i], c)
    along_x_axis = [(f, r / MM, tuple(c / MM for c in p)) for f, r, d, p in _cylinders(motor)
                    if abs(abs(d[0]) - 1) < 1e-6]
    pilot = [(f, r, p) for f, r, p in along_x_axis if abs(r - 2.250) < 0.002]
    if not pilot:
        raise ValueError("no Ø4.500 pilot along X in WEG's STEP")
    _, _, (_, ay, az) = pilot[0]
    face_x = pilot[0][0].bounding_box().min.X / MM
    shaft = [(f, r, p) for f, r, p in along_x_axis if abs(r - 0.3125) < 0.002]
    taps = {(round(p[1], 4), round(p[2], 4)) for f, r, p in along_x_axis
            if abs(r - 0.15625) < 0.002 and f.bounding_box().min.X / MM >= face_x - 1.0}
    circles = [2 * math.hypot(y - ay, z - az) for y, z in taps]
    bc = sum(circles) / len(circles)
    print(f"R3-14: extents X {lo[0]:.3f}..{hi[0]:.3f}, Y {lo[1]:.3f}..{hi[1]:.3f}, Z {lo[2]:.3f}..{hi[2]:.3f}; "
          f"axis at Y {ay:.3f}, Z {az:.3f}; mounting face X {face_x:.3f}; shaft Ø{2 * shaft[0][1]:.4f}, "
          f"{hi[0] - face_x:.3f} beyond the face; {len(taps)} tapped holes on Ø{min(circles):.4f}-{max(circles):.4f}; "
          f"axis {ay - lo[1]:.3f} above the feet")
    if len(taps) != 4 or max(circles) - min(circles) > 0.003:
        raise ValueError(f"expected 4 tapped holes on one circle at the C-face, found {taps}")

    def mm(x, y, z):
        return (x * MM, y * MM, z * MM)

    sheet = Sheet("R3-14", "MOTOR, 2 HP, NEMA 56C", "1:2", "PER VENDOR", "PER VENDOR", [
        "PURCHASED PART. DIMENSIONS ARE REFERENCE, MEASURED FROM WEG'S 3D MODEL, UNLESS TOLERANCED.",
        "VENDOR: WEG. VENDOR PART NO. 00236ET3E56C-S.",
        "2 HP, 2 POLE, 3 PHASE, 60 HZ, 208-230/460 V, TEFC, NEMA 56C FACE WITH FEET (D35).",
        "MOUNTS ON MOTOR ADAPTER R3-13 BY ITS Ø4.500 PILOT, WITH 4X 3/8-16 UNC x 1 SOCKET HEAD CAP SCREWS (R3-21)"
        " AT 610 IN-LBF (51 FT-LBF).",
        "DRIVES OUTER MAGNET ROTOR R3-12 THROUGH ITS 3/16 SQUARE SHAFT KEY, SUPPLIED WITH THE MOTOR.",
    ])
    front = View(sheet, motor, (0, 0, 1), (0, 1, 0), centre=(4.7, 6.6), scale=0.5, hidden=False, unit=MM,
                 mesh=0.05)
    front.axis(mm(lo[0], ay, az), mm(hi[0], ay, az))
    front.dim(mm(lo[0], hi[1], az), mm(hi[0], hi[1], az), 0.45, horizontal=True)
    front.dim(mm(face_x, ay, az), mm(hi[0], ay, az), 1.95, horizontal=True)
    front.dim(mm(hi[0], lo[1], az), mm(hi[0], ay, az), 0.45, horizontal=False)
    front.dim(mm(lo[0], lo[1], az), mm(lo[0], hi[1], az), -0.45, horizontal=False)
    end = View(sheet, motor, (1, 0, 0), (0, 1, 0), centre=(11.9, 6.6), scale=0.5, hidden=False, unit=MM,
               mesh=0.05)
    end.centre_mark(mm(hi[0], ay, az), 2.25 * MM)
    end.circle_line(mm(hi[0], ay, az), bc / 2 * MM)
    end.dim(mm(hi[0], hi[1], lo[2]), mm(hi[0], hi[1], hi[2]), 0.45, horizontal=True)
    a = math.radians(30)
    end.leader(mm(hi[0], ay - 2.25 * math.sin(a), az + 2.25 * math.cos(a)), "Ø4.500 PILOT", 1.4, -2.2)
    ty, tz = sorted(taps, key=lambda t: (t[0], t[1]))[0]
    end.leader(mm(hi[0], ty, tz), f"4X 3/8-16 UNC\\PON Ø{inch(bc)} BC", 0.9, -1.4)
    end.leader(mm(hi[0], ay - 0.3125 * math.sin(a), az - 0.3125 * math.cos(a)), "SHAFT Ø.625\\PWITH 3/16 KEY",
               -2.6, -2.5)
    return sheet


def compare(step=HERE.parent / "2026-12-10__Mag_pump_assembly.step"):
    """KTR's coupling against the hubs and can drawn in the team's CAD, as a Markdown table. The CAD's shaft axis is
    its Y axis, so a part's diameter is its X extent and its length its Y extent."""
    cad = {}

    def walk(node):
        for c in getattr(node, "children", None) or []:
            if c.label in ("10_Inner_Magnet_Hub", "11_Containment_CAN", "12_Outer_Magnet_Hub"):
                bb = c.bounding_box()
                cad[c.label[:2]] = (bb.size.X / MM, bb.size.Y / MM)
            walk(c)

    walk(bd.import_step(step))
    if len(cad) != 3:
        raise ValueError(f"expected the two hubs and the can in {step.name}, found {sorted(cad)}")
    ktr = {"10": (KTR["DI1"], KTR["LI1"]), "11": (KTR["DS3"], KTR["LS"]), "12": (KTR["DA2"], KTR["LA1"])}
    names = {"10": "R3-10 inner magnet rotor", "11": "R3-11 containment can (flange)", "12": "R3-12 outer magnet rotor"}
    print(f"KTR MINEX-S SA 60/8 against {step.name}, in:\n")
    print("| Part | KTR diameter | KTR length | CAD diameter | CAD length |")
    print("|---|---|---|---|---|")
    for k in ("10", "11", "12"):
        print(f"| {names[k]} | {ktr[k][0] / MM:.3f} | {ktr[k][1] / MM:.3f} | {cad[k][0]:.3f} | {cad[k][1]:.3f} |")
    print(f"\nKTR can bolting: {KTR['ZS']} holes Ø{KTR['DS4'] / MM:.3f} on Ø{KTR['DS2'] / MM:.3f}. "
          f"KTR outer rotor bore depth: {KTR['LA3'] / MM:.3f}.")


PARTS = {"R3-10": r3_10, "R3-11": r3_11, "R3-12": r3_12, "R3-14": r3_14, "R3-15a": r3_15a, "R3-15b": r3_15b,
         "R3-16": r3_16, "R3-17": r3_17, "R3-18": r3_18, "R3-23": r3_23, "R3-24": r3_24}

if __name__ == "__main__":
    if "--compare" in sys.argv:
        compare()
        raise SystemExit
    wanted = sys.argv[1:] or list(PARTS)
    for number in wanted:
        if number not in PARTS:
            raise SystemExit(f"unknown part {number}; one of {', '.join(PARTS)}")
        PARTS[number]().save()
