"""The team's raw castings against the machined parts: machining stock, mold split and draft.

The team's Onshape model, exported again on 2026-12-21 after the course, carries each sand-cast part as cast too, in
cad/2026-12-21__castings/, with its mold split into halves and cores in mold_split/. The hand-in has the castings as
drawings only. Each is measured against its machined part in the assembly as handed in (cad_check.STEP, the same
design). Both are drawn in the pump's frame, except the housing's mold, which is turned (the pull is its Z) and is
turned back here.

For each casting it works out:
- the casting's weight against the cost estimate's (calcs/cost_estimate.py: machined weight x CASTING_ALLOWANCE), and
  what the difference does to the cost per pump;
- the machining stock on every machined face: how far the casting reaches past it, along the face's normal, on a grid
  of points. A face of the machined part that lies on the casting's surface is as-cast. A face that lies outside the
  casting anywhere has no metal there to cut. Stock is read on a 12 x 12 grid of each face, at the points 0.05 in or
  more inside its edges, where a ray can't leave the casting sideways through a wall or a round. The plan of 0.12 in
  (docs/manufacturing.md, process routes) applies to faces, bores and spigots, and to holes of 1 in or more, bored
  from a cast hole; smaller holes are drilled from solid, spot faces and counterbore floors (under 0.5 in²) are cut
  from solid, and chamfers and rounds take no stock. Along the normal, a face cut partly from solid reads more than
  the casting's stock;
- the parting plane, from the mold halves, and which way the pattern leaves each half;
- the draft on every wall the pattern forms (the core's walls are the core box's), against the plan of 2° outside and
  3° in pockets, using cad_check.cast_part()'s rules: a wall is a face within 15° of parallel to the pull (Y), and it
  draws towards +Y if its outward normal leans to −Y. A pattern wall must draw the way the pattern comes out of its
  half: through the parting plane, so towards +Y below the plane and towards −Y above it.

Prints Markdown tables quoted in docs/manufacturing.md (raw castings). Takes about a minute.

    uv run calcs/casting_stock.py
"""
import math
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import build123d as bd
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.TopAbs import TopAbs_OUT
from OCP.gp import gp_Dir, gp_Lin

from cad_check import MM, ROUND_MAX, STEP, WALL, load
from cost_estimate import CASTING_ALLOWANCE, CASTING_PER_LB, MATERIALS
from surface_classing import samples

CASTINGS = Path(__file__).resolve().parent.parent / "cad" / "2026-12-21__castings"
PLANNED_STOCK = 0.12           # in, on machined faces (team tracker, docs/manufacturing.md)
PLANNED_DRAFT = (2.0, 3.0)     # degrees, outside and in pockets (team tracker)
ON_SURFACE = 0.001             # in: a machined-part face this close to the casting's surface is as-cast
TOUCH = 0.002                  # in: a wall this close to a core is formed by the core
BORED = 1.0                    # in: a hole this size or more is bored from a cast hole; smaller, drilled
SPOT = 0.5                     # in²: a flat face square to the axis smaller than this is cut from solid
STOCK_GRID = 12                # points a side of the grid stock is read on
EDGE = 0.05                    # in: stock is read this far or more inside a face's edges

# CAD name, material (cost_estimate.MATERIALS), raw casting, mold file, the mold file's frame turned to the pump's
PARTS = [
    ("01 Housing", "ductile iron", "Raw housing.step", "Sand Casting 01.step", bd.Rot(-90, 0, 0)),
    ("02 Front Cover", "ductile iron", "Raw front cover.step", "Sand-casting 02.step", bd.Location()),
    ("13 Motor Adapter", "gray iron", "Raw Adapter.step", "Sand-cast 13.step", bd.Location()),
]


def in3(solid):
    return solid.volume / MM**3


def apart(a, b):
    """How far apart two copies of one solid are: volume, in³, and the largest shift of centre or box, in."""
    ca, cb, ba, bb = a.center(), b.center(), a.bounding_box(), b.bounding_box()
    shift = max(abs(u - v) for u, v in zip((ca.X, ca.Y, ca.Z, ba.min.X, ba.min.Y, ba.min.Z, ba.max.X, ba.max.Y,
                                            ba.max.Z), (cb.X, cb.Y, cb.Z, bb.min.X, bb.min.Y, bb.min.Z, bb.max.X,
                                                        bb.max.Y, bb.max.Z))) / MM
    return abs(in3(a) - in3(b)), shift


def distance(a, b):
    d = BRepExtrema_DistShapeShape(a, b)
    d.Perform()
    return d.Value() / MM


def stock_at(points, raw, skin):
    """Signed stock at each point: its distance to the casting's faces (skin; to the solid itself it would be 0
    inside), negative outside the casting."""
    out = []
    for p, _ in points:
        d = distance(BRepBuilderAPI_MakeVertex(p).Vertex(), skin)
        clf = BRepClass3d_SolidClassifier(raw.wrapped, p, 1e-7)
        out.append(-d if clf.State() == TopAbs_OUT else d)
    return out


def kind(face):
    """What a machined face is, and whether the plan's stock applies to it: (name, stock applies)."""
    s = BRepAdaptor_Surface(face.wrapped)
    t, c, bb = s.GetType(), face.center(), face.bounding_box()
    y = f"Y {bb.min.Y / MM:.2f} to {bb.max.Y / MM:.2f}" if bb.size.Y / MM > 0.01 else f"Y {c.Y / MM:.2f}"
    if t == GeomAbs_Plane:
        n = s.Plane().Axis().Direction()
        if abs(n.Y()) > 0.999:
            if face.area / MM**2 < SPOT:
                return f"spot face or counterbore floor at Y {c.Y / MM:.2f}", False
            return f"face square to the axis at Y {c.Y / MM:.2f}", True
        return f"flat side, {math.hypot(c.X, c.Z) / MM:.2f} from the axis, {y}", True
    if t in (GeomAbs_Cylinder, GeomAbs_Cone):
        ax = s.Cylinder().Axis() if t == GeomAbs_Cylinder else s.Cone().Axis()
        along = abs(ax.Direction().Y()) > 0.999
        on_axis = along and math.hypot(ax.Location().X(), ax.Location().Z()) / MM < 0.01
        if t == GeomAbs_Cone:
            return (f"{'bore or spigot, drafted' if on_axis else 'chamfer or drill point'}, {y}", on_axis)
        d = 2 * s.Cylinder().Radius() / MM
        if math.degrees(s.LastUParameter() - s.FirstUParameter()) < 359 and d < 2 * ROUND_MAX:
            return f"round R{d / 2:.3f}, {y}", False
        if on_axis:
            return f"bore or spigot Ø{d:.3f}, {y}", True
        if d >= BORED:
            return f"bored hole Ø{d:.3f}, {y}", True
        return f"drilled hole Ø{d:.3f}, {y}", False
    return f"blend, {y}", False


def ray_stock(points, raw, skin):
    """Stock along each point's outward normal: how far the casting reaches past the machined face."""
    hit = IntCurvesFace_ShapeIntersector()
    hit.Load(skin, 1e-7)
    out = []
    for p, n in points:
        if n is None:
            continue
        hit.Perform(gp_Lin(p, gp_Dir(n.X(), n.Y(), n.Z())), 1e-6, 2 * MM)
        ts = [hit.WParameter(i) for i in range(1, hit.NbPnt() + 1)] if hit.IsDone() else []
        if ts:
            out.append(min(ts) / MM)
    return out


def machining(finished, raw):
    """The finished part's machined faces, grouped by feature: [faces, stock applies, least and most stock along the
    normal, how far outside the casting]."""
    groups = defaultdict(lambda: [0, False, math.inf, -math.inf, 0.0])
    as_cast = 0
    skin = bd.Compound(raw.faces()).wrapped
    for f in finished.faces():
        pts = samples(SimpleNamespace(face=f.wrapped), 5) or samples(SimpleNamespace(face=f.wrapped), 15)
        if not pts:
            continue
        near = stock_at(pts, raw, skin)
        if max(abs(v) for v in near) < ON_SURFACE:
            as_cast += 1
            continue
        name, applies = kind(f)
        g = groups[name]
        g[0] += 1
        g[1] = applies
        g[4] = max(g[4], -min(near))
        if applies:
            # Stock is read on a finer grid: a coarse one can miss the thinnest spot, where a cored passage comes close
            fine = samples(SimpleNamespace(face=f.wrapped), STOCK_GRID)
            rim = bd.Compound(f.edges()).wrapped
            # Away from the face's edges: there a ray can leave the casting sideways, through a wall or a round
            inside = [pt for pt in fine
                      if BRepClass3d_SolidClassifier(raw.wrapped, pt[0], 1e-7).State() != TopAbs_OUT
                      and distance(BRepBuilderAPI_MakeVertex(pt[0]).Vertex(), rim) >= EDGE]
            st = ray_stock(inside, raw, skin) if inside else []
            if st:
                g[2], g[3] = min(g[2], min(st)), max(g[3], max(st))
    return groups, as_cast


def mold(path, turn, name):
    """The casting, its cores and its mold halves from a mold-split file, in the pump's frame."""
    parts = load(path)
    solids = {n: [s.moved(turn) for s in ss] for n, ss in parts.items()}
    casting = solids.pop(name)[0]
    cores = [s for n, ss in solids.items() if "core" in n.lower() for s in ss]
    halves = [s for n, ss in solids.items() if "core" not in n.lower() for s in ss]
    return casting, cores, halves


def parting(casting, halves):
    """The parting plane's Y, the half that holds the casting's pattern, and which way that half's pattern leaves."""
    lo, hi = sorted(halves, key=lambda h: h.bounding_box().min.Y)
    y = lo.bounding_box().max.Y / MM
    assert abs(y - hi.bounding_box().min.Y / MM) < 1e-3, "the mold halves don't meet on one plane"
    cb = casting.bounding_box()
    return y, cb.min.Y / MM, cb.max.Y / MM


def walls(casting, cores, y_part):
    """Pattern walls: (draft°, draws towards, Y range, distance from the axis, needed way); core-formed wall count."""
    out, cored = [], 0
    for f in casting.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = s.GetType()
        if t not in (GeomAbs_Plane, GeomAbs_Cone, GeomAbs_Cylinder):
            continue
        if t == GeomAbs_Cylinder and abs(s.Cylinder().Axis().Direction().Y()) < 0.999:
            continue
        if t == GeomAbs_Cone and abs(s.Cone().Axis().Direction().Y()) < 0.999:
            continue
        n = f.normal_at()
        if abs(n.Y) > WALL:
            continue
        if any(distance(f.wrapped, c.wrapped) < TOUCH for c in cores):
            cored += 1
            continue
        bb, c = f.bounding_box(), f.center()
        y0, y1 = bb.min.Y / MM, bb.max.Y / MM
        draft = math.degrees(math.asin(min(1.0, abs(n.Y))))
        way = "none" if draft < 0.05 else ("+Y" if n.Y < 0 else "−Y")
        # The pattern comes out of the half on the wall's side of the parting plane through that plane: up out of a
        # half below it (+Y), down out of a half above it (−Y)
        need = "both (crosses the parting plane)" if y0 < y_part - 1e-3 < y_part + 1e-3 < y1 else (
            "−Y" if y0 >= y_part - 1e-3 else "+Y")
        out.append((round(draft, 1), way, y0, y1, math.hypot(c.X, c.Z) / MM, need))
    return out, cored


def main():
    assembly = load(STEP)
    rows, stock_rows, mold_rows, draft_rows, problems = [], [], [], [], []
    extra = [0.0, 0.0]
    for name, material, raw_file, mold_file, turn in PARTS:
        finished = assembly[name][0]
        raw = load(CASTINGS / raw_file)[name][0]
        density = MATERIALS[material][0]
        cast_lb, est_lb = in3(raw) * density, in3(finished) * CASTING_ALLOWANCE * density
        rows.append(f"| {name} | {material} | {in3(raw):.2f} | {in3(finished):.2f} | {in3(raw) - in3(finished):.2f} "
                    f"({1 - in3(finished) / in3(raw):.0%}) | {in3(raw) / in3(finished):.3f} | {cast_lb:.1f} | "
                    f"{est_lb:.1f} |")
        for i in (0, 1):
            extra[i] += (cast_lb - est_lb) * CASTING_PER_LB[i]

        groups, as_cast = machining(finished, raw)
        for feat, (count, applies, least, most, out) in sorted(groups.items(),
                                                               key=lambda kv: (not kv[1][1], kv[1][2], kv[0])):
            stock = f"{least:.3f} to {most:.3f}" if applies and least < math.inf else "—"
            notes = []
            if out > ON_SURFACE:
                notes.append(f"**up to {out:.3f} outside the casting**")
                problems.append(f"{name}: {feat} lies up to {out:.3f} in outside the casting")
            if applies and least < PLANNED_STOCK - 0.005:
                notes.append("under plan")
            if not applies:
                notes.append("cut from solid or a round; no stock planned")
            stock_rows.append(f"| {name} | {feat} | {count} | {stock} | {'; '.join(notes)} |")
        stock_rows.append(f"| {name} | as-cast faces (on the casting's surface) | {as_cast} | — | |")

        casting, cores, halves = mold(CASTINGS / "mold_split" / mold_file, turn, name)
        dv, shift = apart(casting, raw)
        y_part, c0, c1 = parting(casting, halves)
        side = "rear face" if abs(y_part - c1) < 1e-3 else "front face" if abs(y_part - c0) < 1e-3 else "inside"
        leaves = ("+Y" if y_part >= c1 - 1e-3 else "−Y" if y_part <= c0 + 1e-3 else "both ways")
        core_txt = ", ".join(f"{in3(c):.1f} in³, Y {c.bounding_box().min.Y / MM:.2f} to "
                             f"{c.bounding_box().max.Y / MM:.2f}" for c in cores) or "none"
        mold_rows.append(f"| {name} | {dv:.4f} in³, {shift:.4f} in | "
                         f"Y {y_part:.3f} ({side}; casting Y {c0:.3f} to {c1:.3f}) | "
                         f"{leaves} | {core_txt} |")

        ws, cored = walls(casting, cores, y_part)
        by = defaultdict(int)
        for draft, way, *_ in ws:
            by[(draft, way)] += 1
        summary = "; ".join(f"{d}° to {w}: {k}" if w != "none" else f"no draft: {k}"
                            for (d, w), k in sorted(by.items(), key=lambda kv: (-kv[1], kv[0])))
        wrong = [w for w in ws if w[1] != "none" and not w[5].startswith("both") and w[1] != w[5]]
        flat = [w for w in ws if w[1] == "none"]
        cross = [w for w in ws if w[5].startswith("both")]
        low = [w for w in ws if w[1] != "none" and w[0] < PLANNED_DRAFT[0] - 0.05]
        draft_rows.append(f"| {name} | {len(ws)} | {summary} | {len(flat)} | {len(low)} | {len(wrong)} | "
                          f"{len(cross)} | {cored} |")
        for label, group in (("no draft", flat), ("drawn the wrong way", wrong), ("across the parting plane", cross)):
            alike = defaultdict(list)
            for draft, way, y0, y1, r, need in group:
                alike[(draft, way, round(y0, 2), round(y1, 2), need)].append(r)
            for (draft, way, y0, y1, need), rs in sorted(alike.items()):
                problems.append(f"{name}: {len(rs)} wall{'s' * (len(rs) > 1)}, {min(rs):.2f} to {max(rs):.2f} from "
                                f"the axis, Y {y0:.2f} to {y1:.2f}, {label} ({draft}° to {way}; the pattern comes "
                                f"out towards {need})")

    print("### Raw castings against the machined parts\n")
    print("| Part | Material | Casting, in³ | Machined, in³ | Machined away, in³ | Casting / machined | "
          "Casting, lb | Cost estimate's casting, lb |")
    print("|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))
    print(f"\nThe cost estimate takes each casting as {CASTING_ALLOWANCE} × the machined weight. At "
          f"${CASTING_PER_LB[0]:.2f}–{CASTING_PER_LB[1]:.2f}/lb, the team's castings change the cost per pump by "
          f"${extra[0]:+.2f} to ${extra[1]:+.2f}.\n")

    print(f"### Machining stock (plan: {PLANNED_STOCK} in on machined faces)\n")
    print("| Part | Machined surface | Faces | Stock along the face's normal, in | Note |")
    print("|---|---|---|---|---|")
    print("\n".join(stock_rows))

    print("\n### Mold split\n")
    print("| Part | Mold file's casting against the raw casting: volume, place | "
          "Parting plane | Pattern leaves towards | "
          "Cores |")
    print("|---|---|---|---|---|")
    print("\n".join(mold_rows))

    print(f"\n### Draft on the pattern's walls (plan: {PLANNED_DRAFT[0]:.0f}° outside, {PLANNED_DRAFT[1]:.0f}° in "
          "pockets)\n")
    print("| Part | Pattern walls | Draft and way, walls | No draft | Under 2° | Drawn the wrong way | Across the "
          "parting plane | Walls formed by a core |")
    print("|---|---|---|---|---|---|---|---|")
    print("\n".join(draft_rows))

    print("\n### Problems\n")
    print("\n".join(f"- {p}" for p in problems) or "None.")


if __name__ == "__main__":
    main()
