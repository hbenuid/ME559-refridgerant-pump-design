"""CFD of the whole pump with the vanes moving (stage 2 of the moving-mesh CFD), with OpenFOAM.

One transient simulation from the inlet pipe to the outlet pipe of the team's 2026-12-08 CAD (D45): the port
passages and can space of calcs/cfd_ports.py, the kidney slots through both end plates, and the seven vane pockets of
calcs/cfd_vanes.py turning with the rotor, along the rotor's whole length. What it computes, over the last of four
turns:

- the flow delivered at the outlet pipe and its pulsation, and the flow round the can-space loop (CAD check point 29);
- the pressure in each pocket as it goes round (Q36), now fed through the real passages;
- cut planes of pressure and speed every 4°, for the animation of the whole pump at work.

The mesh is made of two parts, joined in Python:

- The passages: snappyHexMesh, as in calcs/cfd_ports.py, but coarser (the slots no longer need it). A solid plug fills
  the ring bore and the kidney slots up to the top of the end plates' rims, where the slots open into the chambers;
  the plug's faces there join the slots.
- The slots and pockets: structured blocks, as in calcs/cfd_vanes.py. Each slot (inlet and outlet, in both end
  plates) runs from the sealing face to the rim's top, keeping its 0.009 in thin ends. The pockets run the rotor's
  whole length and move by formula every time step.
- Four cyclicACMI interfaces join them: pockets to slots at both sealing faces (sliding), and slots to passages at
  both rims (still).

Assumptions as in the two models it joins: R-134a liquid at 150 F, slightly compressible (D9); k-omega SST with wall
functions; −X is the inlet and the rotor turns counterclockwise seen from the front (Q34); 55 psig at the inlet pipe
and 150 psig at the outlet pipe; no leakage past the vanes; gaps under a mesh cell are closed.

Run:
    uv run calcs/cfd_pump.py             # mesh, assemble, run on 12 cores (about 2 hours), report
    uv run calcs/cfd_pump.py --report    # report and draw from the last run, in tmp/cfd_pump/
"""

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

import cfd_ports as ports_cfd
import cfd_vanes as vanes_cfd
from cad_check import MM, named, one, planes, porting, pumping_element, ybox
from r134a_properties import ATM_PSI, P_INLET_PSIG, P_OUTLET_PSIG, PA_PER_PSI

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "tmp" / "cfd_pump"
PASS = CASE / "passages"                     # the snappyHexMesh case for the passages
M = 0.0254
RPM = 3600
STEP_DEG = 0.5
TURNS = 4                                    # turns run
RECORD_FROM = 3                              # the turn from which results are recorded
CUT_EVERY = 8                                # time steps between saved cut planes in the last turn (4°)
WRITE_EVERY = None                           # time steps between full 3D writes; None: once a turn, last two kept
NI, NJ = 48, 10                              # cells across a pocket and through its depth
NL_POCKET = 8                                # cells along the rotor's length
SLOT_NI, SLOT_NL = 80, 10                    # cells along a slot and up through the end plate
LEVELS = (1, 2, 2)                           # snappy levels: walls, slot tops, drilled holes (0.1 in background)
GPM_M3S = 3.785411784e-3 / 60


# ---------- geometry ----------

def rim_top(parts, m):
    """Where the kidney slots open out of the rear end plate: its flat faces between the sealing face and the hub's
    face, that reach past the ring bore."""
    plate = one(parts, "05 Rear End Plate")
    y0, y1 = ybox(plate)
    face = m["face_y"]["rear"]
    reach = m["r_bore"] + m["e"]
    ys = [f.center().Y / MM for f, n in planes(plate) if abs(n[1]) > 0.999
          and face + 0.1 < f.center().Y / MM < y1 - 0.1
          and max(abs(f.bounding_box().min.X), abs(f.bounding_box().max.X)) / MM > reach]
    return max(ys)


def plug(m, y_rim):
    """The ring bore and the slots as one solid, from rim to rim; its end faces join the slots."""
    a = math.radians(m["ring_centre_angle"])
    cx, cz = m["e"] * math.sin(a) * M, m["e"] * math.cos(a) * M
    r = m["r_bore"] * M
    out = {}
    for y, flip, name in ((-y_rim * M, True, "slotTopFront"), (y_rim * M, False, "slotTopRear")):
        out[name] = [ports_cfd.polar_disk(cx, cz, r, y, 100, 720, flip)]
    out["plugWall"] = [ports_cfd.tube(np.linspace(-y_rim * M, y_rim * M, 30), r, 720, "y", (cx, cz))]
    return out


def passage_surfaces(parts, m, prt, y_rim):
    regions = {}
    for patch, names in ports_cfd.STATIC.items():
        regions[patch] = [ports_cfd.mesh_of([s for n in names for s in named(parts, n)])]
    hardware = [s for n, ss in parts.items() if n.startswith(ports_cfd.HARDWARE) for s in ss]
    regions["hardware"] = [ports_cfd.mesh_of(hardware)]
    regions["rotating"] = [ports_cfd.mesh_of([ports_cfd.rotating_solid(parts)])]
    regions.update(plug(m, y_rim))
    regions.update(ports_cfd.pipes(prt["housing_ports"]))
    return regions


def structured_blocks(el, y_rim):
    """Pockets along the whole rotor length, and a slot block for each port in each end plate."""
    out = []
    half = el.half_len
    ys = np.linspace(-half, half, NL_POCKET + 1)
    for k in range(el.z):
        grid = np.zeros((NI + 1, NJ + 1, NL_POCKET + 1, 3))
        for i in range(NI + 1):
            for j in range(NJ + 1):
                x, zz = el.pocket_point(k, i / NI, j / NJ)
                grid[i, j, :, 0], grid[i, j, :, 1], grid[i, j, :, 2] = x, ys, zz
        out.append(dict(grid=grid, zone=f"pocket{k}", params=(k,),
                        sides=dict(imin="vanes", imax="vanes", jmin="rotor", jmax="ring",
                                   lmin=("pocketFront", "pocketFront_blockage"),
                                   lmax=("pocketRear", "pocketRear_blockage"))))
    for plate, (ya, yb) in (("Front", (-y_rim * M, -half)), ("Rear", (half, y_rim * M))):
        yl = np.linspace(ya, yb, SLOT_NL + 1)
        far = (f"slotTop{plate}", f"slotTop{plate}_blockage")
        near = (f"slotBottom{plate}", f"slotBottom{plate}_blockage")
        for start, width in el.ports:
            side = "Out" if 0 < (start + width / 2) % (2 * math.pi) < math.pi else "In"
            grid = np.zeros((SLOT_NI + 1, NJ + 1, SLOT_NL + 1, 3))
            for i, th in enumerate(np.linspace(start, start + width, SLOT_NI + 1)):
                u, _ = vanes_cfd.unit(th)
                for j, rad in enumerate(np.linspace(el.r, el.ring_radius(th), NJ + 1)):
                    grid[i, j, :, 0], grid[i, j, :, 1], grid[i, j, :, 2] = rad * u[0], yl, rad * u[1]
            out.append(dict(grid=grid, zone=f"slot{side}{plate}", params=None,
                            sides=dict(imin="slotWalls", imax="slotWalls", jmin="slotWalls", jmax="slotWalls",
                                       lmin=far if plate == "Front" else near,
                                       lmax=near if plate == "Front" else far)))
    return out


# the four sliding or still interfaces: (one side, the other side)
ACMI = [("pocketFront", "slotBottomFront"), ("pocketRear", "slotBottomRear"),
        ("slotTopFront", "passTopFront"), ("slotTopRear", "passTopRear")]


# ---------- the passages mesh ----------

def mesh_passages(regions, prt, holes, nproc):
    """snappyHexMesh of the passages, written in ASCII so Python can read it back."""
    if PASS.exists():
        shutil.rmtree(PASS)
    (PASS / "constant" / "triSurface").mkdir(parents=True)
    ports_cfd.write_obj(PASS / "constant" / "triSurface" / "pump.obj", regions)
    saved = ports_cfd.CASE
    ports_cfd.CASE = PASS
    try:
        lv = LEVELS
        face_x = max(h[3] for h in prt["housing_ports"].values())
        lo = np.array([-(face_x + ports_cfd.PIPE_IN + 0.2), -3.1, -2.9])
        hi = np.array([face_x + ports_cfd.PIPE_IN + 0.2, 4.2, 2.9])
        n = np.ceil((hi - lo) / ports_cfd.BASE_IN).astype(int)
        ports_cfd.foam(PASS / "system" / "blockMeshDict", "dictionary", f"""
scale {M};
vertices
(
    ({lo[0]} {lo[1]} {lo[2]}) ({hi[0]} {lo[1]} {lo[2]}) ({hi[0]} {hi[1]} {lo[2]}) ({lo[0]} {hi[1]} {lo[2]})
    ({lo[0]} {lo[1]} {hi[2]}) ({hi[0]} {lo[1]} {hi[2]}) ({hi[0]} {hi[1]} {hi[2]}) ({lo[0]} {hi[1]} {hi[2]})
);
blocks (hex (0 1 2 3 4 5 6 7) ({n[0]} {n[1]} {n[2]}) simpleGrading (1 1 1));
boundary (background {{ type patch; faces ((0 3 2 1) (4 5 6 7) (0 1 5 4) (2 3 7 6) (0 4 7 3) (1 2 6 5)); }});
""")
        names = "\n".join(f"            {r} {{ name {r}; }}" for r in regions)
        top_level = f"level ({lv[1]} {lv[1]}); patchInfo {{ type patch; }}"
        cap_level = f"level ({lv[0]} {lv[0]}); patchInfo {{ type patch; }}"
        hole_geo = "\n".join(
            f"    hole{i} {{ type searchableCylinder; point1 {ports_cfd.vec(a)}; point2 {ports_cfd.vec(b)}; "
            f"radius {d * M:.6g}; }}" for i, (d, _, (a, b)) in enumerate(holes))
        hole_ref = "\n".join(f"        hole{i} {{ mode inside; levels ((1e15 {lv[2]})); }}" for i in range(len(holes)))
        inside = np.array([-(face_x + ports_cfd.PIPE_IN / 2), 0.0123, 0.0117]) * M
        ports_cfd.foam(PASS / "system" / "snappyHexMeshDict", "dictionary", f"""
castellatedMesh true;
snap true;
addLayers false;
geometry
{{
    pump.obj {{ type triSurfaceMesh; name pump; regions {{
{names}
    }} }}
{hole_geo}
}}
castellatedMeshControls
{{
    maxLocalCells 4000000; maxGlobalCells 40000000; minRefinementCells 10; maxLoadUnbalance 0.10;
    nCellsBetweenLevels 3; features (); resolveFeatureAngle 30;
    refinementSurfaces
    {{
        pump
        {{
            level ({lv[0]} {lv[0]});
            patchInfo {{ type wall; }}
            regions
            {{
                slotTopFront {{ {top_level} }}
                slotTopRear {{ {top_level} }}
                inlet {{ {cap_level} }}
                outlet {{ {cap_level} }}
            }}
        }}
    }}
    refinementRegions
    {{
{hole_ref}
    }}
    locationInMesh {ports_cfd.vec(inside)};
    allowFreeStandingZoneFaces true;
}}
snapControls
{{
    nSmoothPatch 3; tolerance 2.0; nSolveIter 50; nRelaxIter 5; nFeatureSnapIter 10;
    implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false;
}}
addLayersControls
{{
    relativeSizes true; layers {{}} expansionRatio 1.0; finalLayerThickness 0.3; minThickness 0.1; nGrow 0;
    featureAngle 60; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
    maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0;
    nLayerIter 50;
}}
meshQualityControls
{{
    #includeEtc "caseDicts/meshQualityDict"
    nSmoothScale 4;
    errorReduction 0.75;
    relaxed {{ maxNonOrtho 75; }}
}}
mergeTolerance 1e-6;
""")
        ports_cfd.foam(PASS / "system" / "decomposeParDict", "dictionary",
                       f"numberOfSubdomains {nproc};\nmethod scotch;\n")
        ports_cfd.foam(PASS / "system" / "controlDict", "dictionary", """
application snappyHexMesh; startFrom latestTime; startTime 0; stopAt endTime; endTime 1; deltaT 1;
writeControl timeStep; writeInterval 1; writeFormat ascii; writePrecision 12; timeFormat general;
""")
        ports_cfd.foam(PASS / "system" / "fvSchemes", "dictionary",
                       "ddtSchemes {} gradSchemes {} divSchemes {} laplacianSchemes {} interpolationSchemes {} "
                       "snGradSchemes {}\n")
        ports_cfd.foam(PASS / "system" / "fvSolution", "dictionary", "")
        par = f"mpirun -np {nproc}"
        run_in(PASS, "blockMesh", "blockMesh")
        run_in(PASS, "decomposePar -force", "decomposePar")
        run_in(PASS, f"{par} snappyHexMesh -parallel -overwrite", "snappyHexMesh")
        run_in(PASS, "reconstructParMesh -constant", "reconstructParMesh")
    finally:
        ports_cfd.CASE = saved


def run_in(case, cmd, log):
    print(f"  {cmd}", flush=True)
    with open(case / f"log.{log}", "w") as f:
        r = subprocess.run(["openfoam", "-c", cmd], cwd=case, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        # a solver that printed "End" has finished and written its results; MPI sometimes exits badly after that,
        # while shutting down (2026-12-09, rank 3 of 12), which is no reason to throw the run away
        if "\nEnd\n" in (case / f"log.{log}").read_text():
            print(f"  {cmd} finished, but exited with code {r.returncode} while shutting down", flush=True)
            return
        sys.exit(f"{cmd} failed: see {case / f'log.{log}'}")


def read_list(path, kind):
    """An ASCII OpenFOAM list: points, faces (as faceList or faceCompactList) or labels."""
    text = path.read_text()
    text = text[text.index("}", text.index("FoamFile")) + 1:]                # past the header
    text = re.sub(r"//[^\n]*", "", text)
    if kind == "points":
        body = text[text.index("(") + 1: text.rindex(")")]
        return np.array([list(map(float, s.split())) for s in re.findall(r"\(([^()]*)\)", body)])
    if kind == "faces":
        if "faceCompactList" in path.read_text()[:600]:
            first = text.index("(")
            offsets = np.array(text[first + 1: text.index(")", first)].split(), dtype=np.int64)
            rest = text[text.index(")", first) + 1:]
            labels = np.array(rest[rest.index("(") + 1: rest.rindex(")")].split(), dtype=np.int64)
            return [tuple(labels[offsets[i]:offsets[i + 1]]) for i in range(len(offsets) - 1)]
        body = text[text.index("(") + 1: text.rindex(")")]
        return [tuple(map(int, s.split())) for s in re.findall(r"\d+\(([^()]*)\)", body)]
    body = text[text.index("(") + 1: text.rindex(")")]
    return np.array(body.split(), dtype=np.int64)


def read_boundary(path):
    text = path.read_text()
    text = text[text.index("}", text.index("FoamFile")) + 1:]
    out = []
    for name, block in re.findall(r"\n\s*(\w+)\s*\n\s*\{([^{}]*)\}", text):
        if "nFaces" not in block:
            continue
        kind = re.search(r"type\s+(\w+);", block).group(1)
        n = int(re.search(r"nFaces\s+(\d+);", block).group(1))
        s = int(re.search(r"startFace\s+(\d+);", block).group(1))
        out.append((name, kind, n, s))
    return out


# ---------- assembly ----------

HEADER = vanes_cfd.HEADER


def assemble(el, y_rim):
    """The passages and the structured blocks as one mesh, with the interfaces' faces doubled (coupled and wall)."""
    d = PASS / "constant" / "polyMesh"
    pp = read_list(d / "points", "points")
    pf = read_list(d / "faces", "faces")
    po = read_list(d / "owner", "labels")
    pn = read_list(d / "neighbour", "labels")
    pb = read_boundary(d / "boundary")
    n_pp, n_pc = len(pp), int(max(po.max(), pn.max())) + 1      # the last cell may only ever be a neighbour

    bl = [vanes_cfd.right_handed(b) for b in structured_blocks(el, y_rim)]
    sp, sf, so, sn, spatch, szones, sparams = vanes_cfd.polymesh(bl)
    off = lambda face: tuple(v + n_pp for v in face)            # noqa: E731

    points = np.vstack([pp, sp])
    faces = list(pf[:len(pn)]) + [off(f) for f in sf]
    owner = list(po[:len(pn)]) + [c + n_pc for c in so]
    neighbour = list(pn) + [c + n_pc for c in sn]
    patches = []                                                  # (name, type, [(face, owner)])
    rename = {"slotTopFront": "passTopFront", "slotTopRear": "passTopRear"}
    for name, kind, n, s in pb:
        if n == 0 or name == "background":
            continue
        entries = [(pf[i], po[i]) for i in range(s, s + n)]
        name = rename.get(name, name)
        if name in ("passTopFront", "passTopRear"):
            patches.append((name, "cyclicACMI", entries))
            patches.append((name + "_blockage", "wall", entries))
        else:
            patches.append((name, kind, entries))
    for name, entries in spatch.items():
        entries = [(off(f), c + n_pc) for f, c in entries]
        kind = ("cyclicACMI" if any(name in pair for pair in ACMI) and not name.endswith("_blockage") else
                "wall")
        patches.append((name, kind, entries))

    out = CASE / "constant" / "polyMesh"
    out.mkdir(parents=True, exist_ok=True)
    hdr = lambda cls, obj: HEADER.format(cls=cls, loc="constant/polyMesh", obj=obj)   # noqa: E731
    with open(out / "points", "w") as f:
        f.write(hdr("vectorField", "points") + f"{len(points)}\n(\n")
        f.writelines(f"({x:.12g} {y:.12g} {z:.12g})\n" for x, y, z in points)
        f.write(")\n")
    all_faces = faces + [fc for _, _, ent in patches for fc, _ in ent]
    all_owner = owner + [c for _, _, ent in patches for _, c in ent]
    with open(out / "faces", "w") as f:
        f.write(hdr("faceList", "faces") + f"{len(all_faces)}\n(\n")
        f.writelines(f"{len(fc)}({' '.join(map(str, fc))})\n" for fc in all_faces)
        f.write(")\n")
    for name, data in (("owner", all_owner), ("neighbour", neighbour)):
        with open(out / name, "w") as f:
            f.write(hdr("labelList", name) + f"{len(data)}\n(\n")
            f.writelines(f"{x}\n" for x in data)
            f.write(")\n")
    partner = {a: b for a, b in ACMI} | {b: a for a, b in ACMI}
    start = len(faces)
    with open(out / "boundary", "w") as f:
        f.write(hdr("polyBoundaryMesh", "boundary") + f"{len(patches)}\n(\n")
        for name, kind, ent in patches:
            n = len(ent)
            if kind == "cyclicACMI":
                f.write(f"    {name}\n    {{\n        type cyclicACMI;\n        inGroups 1(cyclicACMI);\n"
                        f"        nFaces {n};\n        startFace {start};\n        matchTolerance 0.0001;\n"
                        f"        transform noOrdering;\n        neighbourPatch {partner[name]};\n"
                        f"        nonOverlapPatch {name}_blockage;\n    }}\n")
            else:
                group = f"        inGroups 1({kind});\n" if kind in ("wall", "symmetry") else ""
                f.write(f"    {name}\n    {{\n        type {kind};\n{group}        nFaces {n};\n"
                        f"        startFace {start};\n    }}\n")
            start += n
        f.write(")\n")
    with open(out / "cellZones", "w") as f:
        f.write(hdr("regIOobject", "cellZones") + f"{len(szones)}\n(\n")
        for name, cells in szones.items():
            f.write(f"{name}\n{{\n    type cellZone;\ncellLabels List<label> {len(cells)}\n(\n")
            f.writelines(f"{c + n_pc}\n" for c in cells)
            f.write(")\n;\n}\n")
        f.write(")\n")
    params = [(-1, 0.0, 0.0)] * n_pp + [(k, xi, eta) for k, xi, eta, _ in sparams]
    write_params(CASE / "constant" / "pocketPoints", params)
    return dict(cells=n_pc + max(so) + 1, passage_cells=n_pc, points=len(points),
                patches=[(name, kind) for name, kind, _ in patches])


def write_params(path, params):
    with open(path, "w") as f:
        f.write(f"{len(params)}\n(\n")
        f.writelines(f"({k} {xi:.12g} {eta:.12g})\n" for k, xi, eta in params)
        f.write(")\n")


def decompose_params(nproc):
    """Each processor's own copy of the motion table, in its local point order."""
    whole = (CASE / "constant" / "pocketPoints").read_text().split("(", 1)[1]
    rows = re.findall(r"\(([^()]*)\)", whole)
    for p in range(nproc):
        addr = read_list(CASE / f"processor{p}" / "constant" / "polyMesh" / "pointProcAddressing", "labels")
        sub = [tuple(float(v) for v in rows[a].split()) for a in addr]
        write_params(CASE / f"processor{p}" / "constant" / "pocketPoints", [(int(k), x, e) for k, x, e in sub])


# ---------- case ----------

def write_case(el, nproc, info_cells):
    lq = vanes_cfd.liquid()
    p_in = (P_INLET_PSIG + ATM_PSI) * PA_PER_PSI
    p_out = (P_OUTLET_PSIG + ATM_PSI) * PA_PER_PSI
    omega = RPM * 2 * math.pi / 60
    dt = math.radians(STEP_DEG) / omega
    t_turn = 60 / RPM
    foam = lambda p, body, cls="dictionary": vanes_cfd_foam(p, body, cls)   # noqa: E731
    # thermophysics and the coded motion are the stage-1 ones, with the shaft's turn for the moving walls
    vanes_cfd.CASE = CASE
    vanes_cfd.write_case(el)                         # writes thermo, dynamicMeshDict and stage-1 dictionaries
    foam(CASE / "constant" / "turbulenceProperties",
         "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }\n")
    zones = [f"pocket{k}" for k in range(el.z)]
    fo = []
    for p in ["inlet", "outlet"] + [a for pair in ACMI for a in pair]:
        fo.append(f"    flow_{p} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 1; log false; writeFields false; regionType patch; name {p}; operation sum; "
                  f"fields (phi); }}")
    for zn in zones:
        fo.append(f"    p_{zn} {{ type volFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 1; log false; writeFields false; regionType cellZone; name {zn}; "
                  f"operation volAverage; fields (p); }}")
    t_rec = RECORD_FROM * t_turn
    fo.append(f"""    cuts
    {{
        type surfaces; libs (sampling); writeControl timeStep; writeInterval {CUT_EVERY}; timeStart {t_rec:.10g};
        surfaceFormat vtk; fields (p U); interpolationScheme cell;
        surfaces
        {{
            front {{ type cuttingPlane; planeType pointAndNormal;
                    pointAndNormalDict {{ point (0 0 0); normal (0 1 0); }} interpolate false; }}
            top {{ type cuttingPlane; planeType pointAndNormal;
                  pointAndNormalDict {{ point (0 0 0); normal (0 0 1); }} interpolate false; }}
        }}
    }}""")
    turn_steps = round(t_turn / dt)
    foam(CASE / "system" / "controlDict", f"""
application     rhoPimpleFoam;
startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         {TURNS * t_turn:.10g};
deltaT          {dt:.10g};
writeControl    timeStep;
writeInterval   {WRITE_EVERY or turn_steps};
purgeWrite      {0 if WRITE_EVERY else 2};
writeFormat     ascii;
writePrecision  10;
timeFormat      general;
timePrecision   10;
runTimeModifiable true;
functions
{{
{chr(10).join(fo)}
}}
""")
    foam(CASE / "system" / "fvSchemes", """
ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) Gauss linearUpwind grad(U);
    div(phi,e) Gauss upwind;
    div(phi,K) Gauss linear;
    div(phi,k) Gauss upwind;
    div(phi,omega) Gauss upwind;
    div(phiv,p) Gauss linear;
    div(meshPhi,p) Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.33; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.33; }
wallDist { method meshWave; }
""")
    foam(CASE / "system" / "fvSolution", """
solvers
{
    "rho.*" { solver diagonal; }
    "p|pcorr" { solver GAMG; smoother GaussSeidel; tolerance 1e-6; relTol 0.05; maxIter 200; }
    "(p|pcorr)Final" { solver GAMG; smoother GaussSeidel; tolerance 1e-6; relTol 0.005; maxIter 200; }
    "(U|e|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
    "(U|e|k|omega)Final" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0; }
}
PIMPLE
{
    momentumPredictor yes;
    nOuterCorrectors 2;
    nCorrectors 2;
    nNonOrthogonalCorrectors 1;
    transonic no;
    correctPhi no;
    moveMeshOuterCorrectors no;
}
""")
    foam(CASE / "system" / "decomposeParDict", f"numberOfSubdomains {nproc};\nmethod scotch;\n")
    foam(CASE / "system" / "fvOptions", FV_OPTIONS)
    # fields
    k0, w0 = 1e-3, 100.0
    r_in = 1.547 / 2 * M
    turb_in = (f"{{ type turbulentIntensityKineticEnergyInlet; intensity 0.05; value uniform {k0}; }}",
               f"{{ type turbulentMixingLengthFrequencyInlet; mixingLength {0.14 * r_in:.6g}; value uniform {w0}; }}")
    io = lambda v: f"{{ type inletOutlet; inletValue uniform {v}; value uniform {v}; }}"   # noqa: E731
    fields = {
        "p": ("volScalarField", "[1 -1 -2 0 0 0 0]", f"{p_in:.8g}", {
            "wall": "{ type zeroGradient; }",
            "inlet": f"{{ type fixedValue; value uniform {p_in:.8g}; }}",
            "outlet": f"{{ type fixedValue; value uniform {p_out:.8g}; }}",
        }),
        "T": ("volScalarField", "[0 0 0 1 0 0 0]", f"{lq['T']:.8g}", {
            "wall": "{ type zeroGradient; }", "inlet": io(f"{lq['T']:.8g}"), "outlet": io(f"{lq['T']:.8g}"),
        }),
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", "(0 0 0)", {
            "wall": "{ type noSlip; }",
            "rotor": "{ type movingWallVelocity; value uniform (0 0 0); }",
            "vanes": "{ type movingWallVelocity; value uniform (0 0 0); }",
            "rotating": f"{{ type rotatingWallVelocity; origin (0 0 0); axis (0 -1 0); omega {omega:.8g}; }}",
            "inlet": "{ type pressureInletOutletVelocity; value uniform (0 0 0); }",
            "outlet": "{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }",
        }),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", str(k0), {
            "wall": f"{{ type kqRWallFunction; value uniform {k0}; }}", "inlet": turb_in[0], "outlet": io(k0),
        }),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", str(w0), {
            "wall": f"{{ type omegaWallFunction; value uniform {w0}; }}", "inlet": turb_in[1], "outlet": io(w0),
        }),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "0", {
            "wall": "{ type nutkWallFunction; value uniform 0; }",
            "inlet": "{ type calculated; value uniform 0; }", "outlet": "{ type calculated; value uniform 0; }",
        }),
        "alphat": ("volScalarField", "[1 -1 -1 0 0 0 0]", "0", {
            "wall": "{ type compressible::alphatWallFunction; Prt 0.85; value uniform 0; }",
            "inlet": "{ type calculated; value uniform 0; }", "outlet": "{ type calculated; value uniform 0; }",
        }),
    }
    const = '    #includeEtc "caseDicts/setConstraintTypes"\n'
    shutil.rmtree(CASE / "0", ignore_errors=True)
    for name, (cls, dim, val, bcs) in fields.items():
        body = "\n".join(f"    {p} {v}" for p, v in bcs.items())
        foam(CASE / "0" / name,
             f"dimensions {dim};\ninternalField uniform {val};\nboundaryField\n{{\n{const}{body}\n}}\n", cls)
    (CASE / "case.foam").touch()
    return dict(dt=dt, t_turn=t_turn, lq=lq, omega=omega)


# The liquid is close to isothermal, but in the pocket squeezed at the top its energy equation's pressure work swings
# hard enough to drive a cell's temperature below zero; this holds it in a physical range.
FV_OPTIONS = """
limitT
{
    type            limitTemperature;
    active          yes;
    selectionMode   all;
    min             300;
    max             380;
}
"""


def vanes_cfd_foam(path, body, cls):
    path.parent.mkdir(parents=True, exist_ok=True)
    loc = path.parent.relative_to(CASE).as_posix()
    path.write_text(HEADER.format(cls=cls, loc=loc, obj=path.name) + body)


# ---------- results ----------

def series(fo):
    rows = []
    for fl in sorted((CASE / "postProcessing" / fo).glob("*/*.dat")):
        rows += [ln.split() for ln in fl.read_text().splitlines() if ln and not ln.startswith("#")]
    t = np.array([float(r[0]) for r in rows])
    v = np.array([float(r[1]) for r in rows])
    keep = np.unique(t, return_index=True)[1]
    return t[keep], v[keep]


def report(el, info):
    lq = info["lq"]
    t_turn = info["t_turn"]
    rho_out = lq["rho"] + (P_OUTLET_PSIG - P_INLET_PSIG) * PA_PER_PSI / lq["a"] ** 2
    last = lambda t: t >= RECORD_FROM * t_turn - 1e-12                    # noqa: E731
    gpm = lambda q: q / GPM_M3S                                           # noqa: E731
    t_in, m_in = series("flow_inlet")
    t_out, m_out = series("flow_outlet")
    q_in = -m_in[last(t_in)] / lq["rho"]
    q_out = m_out[last(t_out)] / rho_out
    tdc = -(el.phi0 + el.pitch / 2)
    displaced = 2 * el.half_len * el.z * (el.pocket_area(0, tdc + math.pi) - el.pocket_area(0, tdc)) * RPM / 60
    # what the pockets take from the inlet slots and give the outlet slots: the sliding interfaces' slot sides
    print(f"\nCFD of the whole pump with the vanes moving, 2026-12-08 CAD, R-134a liquid at 150 F, {RPM} RPM, "
          f"turn {TURNS}\n")
    print("| Flow | GPM |")
    print("|---|---|")
    print(f"| Displaced by the pockets | {gpm(displaced):.2f} |")
    print(f"| In through the inlet pipe, mean | {gpm(q_in.mean()):.2f} |")
    print(f"| Out through the outlet pipe, mean: what the pump delivers | {gpm(q_out.mean()):.2f} "
          f"({q_out.mean() / displaced:.1%} of displaced) |")
    print(f"| Out through the outlet pipe, lowest and highest | {gpm(q_out.min()):.1f} to {gpm(q_out.max()):.1f} |")
    for a, b in ACMI:
        ta, fa = series(f"flow_{a}")
        tb, fb = series(f"flow_{b}")
        n = min(len(fa), len(fb))
        s = last(ta[:n])
        lost = -(fa[:n] + fb[:n])[s].mean() / lq["rho"]
        print(f"| Lost at the {a} / {b} interface, mean | {gpm(lost):+.2f} |")
    angles, pressures, ks = [], [], []
    for k in range(el.z):
        t, p = series(f"p_pocket{k}")
        s = last(t)
        mid = el.phi0 + (k + 0.5) * el.pitch - info["omega"] * t[s]
        angles.append(np.degrees(mid) % 360)
        pressures.append(p[s] / PA_PER_PSI - ATM_PSI)
        ks.append(np.full(s.sum(), k))
    a, p, ks = np.concatenate(angles), np.concatenate(pressures), np.concatenate(ks)
    print("\n| Pocket pressure, last turn | psig |")
    print("|---|---|")
    print(f"| Lowest | {p.min():.1f}, {vanes_cfd.travel(a[p.argmin()]):.0f}° after the pocket left the top |")
    print(f"| Highest | {p.max():.1f}, {vanes_cfd.travel(a[p.argmax()]):.0f}° after the pocket left the top |")
    print(f"| Turn spent below zero absolute (where real liquid would boil; not modelled, D9) | "
          f"{(p < -ATM_PSI).mean() * 360:.1f}° of 360° |")
    return dict(angle=a, p=p, k=ks, t_out=t_out[last(t_out)], q_out=q_out, displaced=displaced)


# ---------- pictures ----------

ORANGES = ["#fde5d6", "#fbc9a8", "#f8a878", "#f58a4f", "#f47230", "#d95b1c", "#b84a12", "#8f390c"]
FRONT_PARTS = ("01 Housing", "04 Cam Ring")
TURNING_PARTS = ("06 Rotor", "08 Shaft", "15a Rotor Key")
TOP_PARTS = ("01 Housing", "02 Front Cover", "03 Front End Plate", "05 Rear End Plate", "04 Cam Ring", "06 Rotor",
             "08 Shaft", "09 Bushing", "10 Inner Magnet Hub", "11 Containment CAN")


def section(solid, axis, n=1500):
    """A solid's loops on the plane through the axis origin square to Y ("y": seen from the front, as X and Z) or
    to Z ("z": seen from above, as X and Y), in inches."""
    import build123d as bd
    plane = (bd.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) if axis == "y" else bd.Plane.XY)
    cut = solid & bd.Face.make_rect(400, 400, plane=plane)
    out = []
    for f in ([] if cut is None else cut.faces()):
        rings = [np.array([(p.X, p.Z if axis == "y" else p.Y) for p in (w @ (i / n) for i in range(n))]) / MM
                 for w in [f.outer_wire()] + list(f.inner_wires())]
        out.append(rings)
    return out


def cut_frames():
    """The saved cut planes: (time, front, top) as PyVista surfaces in inches."""
    import pyvista as pv
    root = CASE / "postProcessing" / "cuts"
    frames = []
    for d in sorted(root.iterdir(), key=lambda p: float(p.name)):
        front, top = d / "front.vtp", d / "top.vtp"
        if front.exists() and top.exists():
            a, b = pv.read(front).triangulate(), pv.read(top).triangulate()
            a.points, b.points = a.points / M, b.points / M
            frames.append((float(d.name), a, b))
    return frames


def animate(parts, el, info, out, fps=25, note=""):
    """The whole pump at work: the front cut coloured by pressure with the vanes in place, and the top cut through
    the ports coloured by speed."""
    import matplotlib.colors as mcolors
    from matplotlib.animation import FuncAnimation, PillowWriter
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import PathPatch, Polygon
    import cfd_pumping
    plt = vanes_cfd.mpl()
    frames = cut_frames()
    blues = mcolors.LinearSegmentedColormap.from_list("blues", vanes_cfd.BLUES)
    oranges = mcolors.LinearSegmentedColormap.from_list("oranges", ORANGES)
    p_norm = mcolors.Normalize(40, 170)
    v_norm = mcolors.LogNorm(0.5, 100)
    grey = ports_cfd.GREYS
    front_static = [(n, r) for n in FRONT_PARTS for s in named(parts, n) for r in section(s, "y")]
    front_turning = [r for n in TURNING_PARTS for s in named(parts, n) for r in section(s, "y")]
    top_static = [(n, r) for n in TOP_PARTS for s in named(parts, n) for r in section(s, "z")]

    fig = plt.figure(figsize=(16, 8.4), dpi=100)
    ax1 = fig.add_axes([0.0, 0.1, 0.40, 0.82])
    ax2 = fig.add_axes([0.505, 0.1, 0.40, 0.82])
    for ax, title in ((ax1, "Seen from the front, cut through the middle of the rotor"),
                      (ax2, "Seen from above, cut through the ports")):
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, color=vanes_cfd.INK, fontsize=15, loc="left")
    ax1.set_xlim(-3.3, 3.3)
    ax1.set_ylim(-2.6, 2.6)
    ax2.set_xlim(-4.3, 4.3)
    ax2.set_ylim(-3.1, 4.3)

    def liquid(ax, surf, values, cmap, norm):
        tri = surf.faces.reshape(-1, 4)[:, 1:]
        xy = surf.points[:, [0, 2]] if ax is ax1 else surf.points[:, [0, 1]]
        coll = PolyCollection(xy[tri], array=values, cmap=cmap, norm=norm, edgecolors="face", linewidths=0.3,
                              zorder=1)
        ax.add_collection(coll)
        return coll

    _, f0, t0 = frames[0]
    psig = lambda s: s.cell_data["p"] / PA_PER_PSI - ATM_PSI               # noqa: E731
    speed = lambda s: np.linalg.norm(s.cell_data["U"], axis=1) / ports_cfd.FT   # noqa: E731
    holder = {"front": liquid(ax1, f0, psig(f0), blues, p_norm), "top": liquid(ax2, t0, speed(t0), oranges, v_norm)}
    for name, rings in front_static:
        ax1.add_patch(PathPatch(cfd_pumping.path(rings), facecolor=grey.get(name, "#c9ccd0"), edgecolor="#9a9ea4",
                                lw=0.5, zorder=2))
    turning = [ax1.add_patch(PathPatch(cfd_pumping.path([np.zeros((3, 2))]), facecolor=grey["06 Rotor"],
                                       edgecolor="#4a4f55", lw=0.5, zorder=3)) for _ in front_turning]
    vanes = [ax1.add_patch(Polygon(np.zeros((3, 2)), closed=True, color="#4a4f55", zorder=4)) for _ in range(el.z)]
    for name, rings in top_static:
        ax2.add_patch(PathPatch(cfd_pumping.path(rings), facecolor=grey.get(name, "#c9ccd0"), edgecolor="#9a9ea4",
                                lw=0.5, zorder=2))
    text = dict(color=vanes_cfd.INK, fontsize=13, ha="center", va="center", zorder=6)
    ax1.text(-2.85, -1.05, "Inlet\n55 psig", **text)
    ax1.text(2.85, -1.05, "Outlet\n150 psig", **text)
    ax2.text(-3.9, -1.0, "Inlet", **text)
    ax2.text(3.9, -1.0, "Outlet", **text)
    ax2.text(0.0, 4.15, "Can space", **text)
    for cax_pos, norm, cmap, label, ticks in (([0.405, 0.3, 0.012, 0.4], p_norm, blues, "Pressure, psig",
                                               [55, 100, 150]),
                                              ([0.915, 0.3, 0.012, 0.4], v_norm, oranges, "Speed, ft/s",
                                               [1, 3, 10, 30, 100])):
        cax = fig.add_axes(cax_pos)
        bar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, ticks=ticks)
        bar.ax.set_yticklabels([str(t) for t in ticks])
        bar.set_label(label, color=vanes_cfd.INK, fontsize=12)
        bar.ax.tick_params(colors=vanes_cfd.INK2, labelsize=11, length=0)
        bar.outline.set_visible(False)
    slow = len(frames) / fps / (frames[-1][0] - frames[0][0] + 1e-12)
    fig.text(0.47, 0.03, f"Whole-pump CFD with the vanes moving. {RPM} RPM shown {slow:.0f} times slower. {note}",
             color=vanes_cfd.INK2, fontsize=12, ha="center")

    def draw(i):
        t, fr, tp = frames[i]
        for key, surf, vals, ax in (("front", fr, psig(fr), ax1), ("top", tp, speed(tp), ax2)):
            holder[key].remove()
            cmap, norm = (blues, p_norm) if key == "front" else (oranges, v_norm)
            holder[key] = liquid(ax, surf, vals, cmap, norm)
        turn = -math.degrees(info["omega"] * t)           # the rotor's angle, counterclockwise on screen
        for patch, rings in zip(turning, front_turning):
            patch.set_path(cfd_pumping.path(cfd_pumping.rotate(rings, -turn)))
        for k, v in enumerate(vanes):
            v.set_xy(el.vane(el.phi0 + k * el.pitch - info["omega"] * t) / M)
        return []

    FuncAnimation(fig, draw, frames=len(frames)).save(out, writer=PillowWriter(fps=fps))
    plt.close(fig)
    print(f"Wrote {out}: {len(frames)} frames, {len(frames) / fps:.1f} s")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--report", action="store_true", help="report and draw from the last run")
    ap.add_argument("--np", type=int, default=max(1, (os.cpu_count() or 2) - 2), help="processes")
    ap.add_argument("--mesh-only", action="store_true", help="build and check the joined mesh, don't run")
    ap.add_argument("--preview", action="store_true",
                    help="half a turn from rest, cuts and full 3D writes every 1.5°, a short video in "
                         "tmp/cfd_pump/preview.gif")
    a = ap.parse_args()
    global TURNS, RECORD_FROM, STEP_DEG, CUT_EVERY, WRITE_EVERY
    if a.preview:
        # 0.25° steps: at 0.5° the start from rest got through half a turn once, then failed on its last step
        # when the hub was fitted to the shaft (2026-12-08); that may have been MPI's shutdown error (see run_in)
        TURNS, RECORD_FROM, STEP_DEG, CUT_EVERY = 0.5, 0, 0.25, 6
        WRITE_EVERY = CUT_EVERY             # 3D fields at every cut, for calcs/cfd_pump_flow.py and ParaView
    print("Reading the CAD...", flush=True)
    parts = ports_cfd.load_model()
    m = pumping_element(parts)
    prt = porting(parts, m)
    holes = ports_cfd.drain_holes(one(parts, "01 Housing"))
    vanes0 = sorted(math.degrees(math.atan2(v.center().X, v.center().Z)) % 360 for v in named(parts, "07 Vane"))
    el = vanes_cfd.Element(m, prt, vanes0)
    y_rim = rim_top(parts, m)
    lq = vanes_cfd.liquid()
    info = dict(t_turn=60 / RPM, lq=lq, omega=RPM * 2 * math.pi / 60)
    if not a.report:
        if CASE.exists():
            shutil.rmtree(CASE)
        CASE.mkdir(parents=True)
        print(f"Meshing the passages (the slots open out of the end plates at y = ±{y_rim:.3f} in)...", flush=True)
        mesh_passages(passage_surfaces(parts, m, prt, y_rim), prt, holes, a.np)
        print("Joining the pockets and slots...", flush=True)
        built = assemble(el, y_rim)
        print(f"  {built['cells']:,} cells ({built['passage_cells']:,} in the passages), {built['points']:,} points")
        info = write_case(el, a.np, built)
        run_in(CASE, "checkMesh", "checkMesh")
        if a.mesh_only:
            return
        run_in(CASE, "decomposePar -force", "decomposePar")
        decompose_params(a.np)
        run_in(CASE, f"mpirun -np {a.np} rhoPimpleFoam -parallel", "rhoPimpleFoam")
        run_in(CASE, "reconstructPar", "reconstructPar")     # one set of 3D fields per saved moment, for ParaView
    report(el, info)
    if a.preview:
        animate(parts, el, info, CASE / "preview.gif", note="Preview: the first half turn, from rest.")


if __name__ == "__main__":
    main()
