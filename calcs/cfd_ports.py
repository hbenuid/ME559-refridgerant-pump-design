"""3D flow through the pump's inlet and outlet passages (CFD, step 9 of the order of work), with OpenFOAM.

The team's CAD of 2026-12-08 (D45) is meshed as it stands, except the inner magnet hub, which is fitted to the shaft as
in the running model (cad/models/inner_hub.py): the fluid inside the housing, from a pipe stub on each port
bore, through the C-shaped chambers cast round the cam ring, over the end-plate rims and down the kidney-port slots in
both end plates, to the faces where the slots meet the vane pockets. The can space behind the rear end plate is in
the model too, with the two 0.125 in holes drilled from it to the chambers on each side.

The pumping element itself isn't meshed: the ring bore is a solid plug whose faces under the kidney slots are the
model's pump. The inlet slots draw the swept flow (0.754 in^3/rev at 3600 RPM) out evenly over their open area, and
the outlet slots push the same flow back in. The system holds 55 psig at the inlet pipe and 150 psig at the outlet
pipe. So the model answers:

- the pressure lost between each port and the vane pockets (step 4, Q29), and the speed of the liquid in the slots;
- how much liquid goes round the loop outlet chamber -> drilled hole -> can space -> drilled hole -> inlet chamber,
  which the pump has to deliver twice (CAD check point 29, Q32);
- pictures of the flow for the presentation, in docs/figures/cfd/: streamlines through the cut-away pump, speed on
  the cut, and a looping GIF of dots carried along the streamlines.

Assumptions: steady, incompressible, k-omega SST turbulence with wall functions; R-134a saturated liquid at 150 F
(D9; the hot end of the range, where the liquid is thinnest and lightest); −X is the inlet and the rotor turns
counterclockwise seen from the front (Q34); the shaft, keys and inner magnet hub turn at 3600 RPM; no leakage past
the vanes (the swept flow is delivered); the port fittings aren't drawn, so each bore continues as a straight pipe
5 in long; gaps smaller than a mesh cell (bushings, side gaps, rotor to ring) are closed. Each kidney slot tapers
from 0.14 in wide to almost nothing; its thin end, under 0.03 in wide, is filled, because cells there go unstable and
it carries little flow (the report gives the area it takes).

Checked by hand (verification): the bypass flow against the two holes as orifices in series, and the pressure lost
at the slots against the dynamic head of the mean slot speed. No validation yet: there is no test data.

Run:
    uv run calcs/cfd_ports.py             # build, mesh, solve, report, draw: about 30 min on 12 cores
    uv run calcs/cfd_ports.py --coarse    # coarser walls and holes, the mesh check: a few minutes, in
                                          # tmp/cfd_ports_coarse/, pictures there too and not in the docs
    uv run calcs/cfd_ports.py --report    # report and draw from the last run, kept in tmp/cfd_ports/
                                          # (add --coarse for the coarse one)

Needs OpenFOAM v2606 for macOS (`brew install --cask gerlero/openfoam/openfoam`), called through its `openfoam`
launcher, and PyVista for the pictures.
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
from CoolProp.CoolProp import PropsSI
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder

from cad_check import MM, load, named, one, porting, pumping_element, ybox
from r134a_properties import P_INLET_PSIG, P_OUTLET_PSIG, PA_PER_PSI, f_to_k

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad" / "models"))
from inner_hub import fit_inner_hub  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# The CFD ran on this file; cad_check reads the newest snapshot. The 2026-12-09 revision changes little that the
# liquid touches (docs/functional-design.md, "CFD: port passages"), so the results stand without a rerun (check).
STEP = ROOT / "cad" / "2026-12-08__Mag_pump_assembly.step"
CASE = ROOT / "tmp" / "cfd_ports"
FIGS = ROOT / "docs" / "figures" / "cfd"

T_F = 150                    # D9's hot end: thinnest, lightest liquid, so the most flow through the holes
RPM = 3600
PIPE_IN = 5.0                # in: straight pipe added to each port bore, in place of the fitting
SLOT_MIN_IN = 0.03           # in: slot ends narrower than this are filled (too thin to mesh; little area)
OVERLAP_IN = 0.05            # in: the pipe starts this far inside the bore, so the two surfaces seal
BASE_IN = 0.1                # in: background mesh cell
SLOT_SPLIT_IN = 0.05         # in: plug faces inside r_rotor less this are under-vane groove, not port
M = 0.0254                   # m per in
GPM_M3S = 3.785411784e-3 / 60
FT = 0.3048

# the parts the liquid touches, grouped into one patch each; rotor and vanes sit inside the plug
STATIC = {
    "housing": ["01 Housing"],
    "frontCover": ["02 Front Cover"],
    "endPlates": ["03 Front End Plate", "05 Rear End Plate"],
    "camRing": ["04 Cam Ring"],
    "bushings": ["09 Bushing"],
    "can": ["11 Containment CAN"],
}
ROTATING = ["08 Shaft", "10 Inner Magnet Hub", "15a Rotor Key", "15b Hub Key"]
HARDWARE = ("Hardened ground machine dowel pin", "O-ring", "Socket head cap screw")


# ---------- geometry ----------

def load_model(path=STEP):
    """The team's parts, with the inner magnet hub fitted to the shaft as the running model draws it.

    The 2026-12-08 STEP draws the hub 0.100 in loose all round on the shaft, which would carry liquid
    through its bore. cad/models/inner_hub.py closes the bore and keys the hub, so the CFD meshes the hub as the
    running model (cad/models/pump_running.py) draws it, not as the STEP has it."""
    parts = load(path)
    hub = one(parts, "10 Inner Magnet Hub")
    fitted = fit_inner_hub(hub, one(parts, "08 Shaft"), one(parts, "15b Hub Key"))
    return {n: [fitted if s is hub else s for s in ss] for n, ss in parts.items()}


def rotating_solid(parts):
    """The shaft, keys and inner magnet hub fused into one solid. The fitted hub's bore and keyway lie on the shaft
    and its key, and those shared faces inside the turning parts would only confuse snappyHexMesh."""
    first, *rest = [s for n in ROTATING for s in named(parts, n)]
    return first.fuse(*rest).clean()


def liquid():
    tk = f_to_k(T_F)
    rho = PropsSI("D", "T", tk, "Q", 0, "R134a")
    return rho, PropsSI("V", "T", tk, "Q", 0, "R134a") / rho


def mesh_of(solids, tol_mm=0.02):
    """Triangles of some solids, in metres: (points, triangles)."""
    pts, tris, n = [], [], 0
    for s in solids:
        v, t = s.tessellate(tol_mm, angular_tolerance=0.2)
        pts.append(np.array([(p.X, p.Y, p.Z) for p in v]) * 1e-3)
        tris.append(np.array(t, dtype=np.int64) + n)
        n += len(v)
    return np.vstack(pts), np.vstack(tris)


def polar_disk(cx, cz, r, y, n_r, n_t, flip=False):
    """A flat disk square to Y, as a polar grid of triangles."""
    rr = np.linspace(0, r, n_r + 1)[1:]
    tt = np.linspace(0, 2 * math.pi, n_t, endpoint=False)
    pts = [(cx, y, cz)] + [(cx + a * math.sin(t), y, cz + a * math.cos(t)) for a in rr for t in tt]
    tris = [(0, 1 + j, 1 + (j + 1) % n_t) for j in range(n_t)]
    for i in range(n_r - 1):
        for j in range(n_t):
            a, b = 1 + i * n_t + j, 1 + i * n_t + (j + 1) % n_t
            c, d = a + n_t, b + n_t
            tris += [(a, c, b), (b, c, d)]
    tris = np.array(tris)
    return np.array(pts), (tris[:, ::-1] if flip else tris)


def tube(axis_pts, r, n_t, along="y", centre=(0.0, 0.0)):
    """The side of a cylinder along Y (centre = x, z) or X (centre = y, z), through the given axial stations."""
    tt = np.linspace(0, 2 * math.pi, n_t, endpoint=False)
    pts = []
    for s in axis_pts:
        for t in tt:
            u, w = centre[0] + r * math.sin(t), centre[1] + r * math.cos(t)
            pts.append((u, s, w) if along == "y" else (s, u, w))
    tris = []
    for i in range(len(axis_pts) - 1):
        for j in range(n_t):
            a, b = i * n_t + j, i * n_t + (j + 1) % n_t
            tris += [(a, b, a + n_t), (b, b + n_t, a + n_t)]
    return np.array(pts), np.array(tris)


def x_disk(x, r, n_r, n_t):
    """A flat disk square to X, centred on the X axis."""
    p, t = polar_disk(0.0, 0.0, r, 0.0, n_r, n_t)
    return np.column_stack([np.full(len(p), x), p[:, 0], p[:, 2]]), t


def plug(m):
    """The ring bore as a solid: its end faces under the kidney slots are the pump's two port faces."""
    a = math.radians(m["ring_centre_angle"])
    cx, cz = m["e"] * math.sin(a) * M, m["e"] * math.cos(a) * M
    r = m["r_bore"] * M
    y0, y1 = m["face_y"]["front"] * M, m["face_y"]["rear"] * M
    split = (m["r_rotor"] - SLOT_SPLIT_IN) * M
    regions = {"inletPorts": [], "outletPorts": [], "plugWall": []}
    for y, flip in ((y0, True), (y1, False)):
        p, t = polar_disk(cx, cz, r, y, 100, 720, flip)
        c = p[t].mean(axis=1)
        out = np.hypot(c[:, 0], c[:, 2]) > split
        regions["inletPorts"].append((p, t[out & (c[:, 0] < 0)]))
        regions["outletPorts"].append((p, t[out & (c[:, 0] > 0)]))
        regions["plugWall"].append((p, t[~out]))
    regions["plugWall"].append(tube(np.linspace(y0, y1, 8), r, 720, "y", (cx, cz)))
    return regions


def ring_radius(m, th_deg):
    """Distance from the shaft axis to the ring bore, along the radial line at th (degrees from +Z towards +X)."""
    a = math.radians(m["ring_centre_angle"])
    cx, cz = m["e"] * math.sin(a), m["e"] * math.cos(a)
    th = np.radians(th_deg)
    b = np.sin(th) * cx + np.cos(th) * cz
    return b + np.sqrt(b**2 - (cx**2 + cz**2) + m["r_bore"] ** 2)


def slot_ends(m, ports):
    """The thin end of each kidney slot, as (from, to) in degrees: from the port's end to where the slot reaches
    SLOT_MIN_IN wide. The slot runs from the rotor radius out to the ring bore."""
    out = []
    for start, end, span in ports["ports"]:
        th = np.linspace(start, start + span, 4001)
        w = ring_radius(m, th) - m["r_rotor"]
        thin = w < SLOT_MIN_IN
        if not thin.any():
            continue
        if w[0] < w[-1]:                                  # thin at the start
            out.append((start - 1.0, float(th[thin][-1])))
        else:
            out.append((float(th[thin][0]), start + span + 1.0))
    return out


def sector(r0, r1, t0, t1, y0, y1, n=24):
    """A closed ring sector about the Y axis (r, y in m, angles in degrees from +Z towards +X)."""
    th = np.radians(np.linspace(t0, t1, n + 1))
    corners = [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]
    pts = np.array([(r * math.sin(t), y, r * math.cos(t)) for t in th for r, y in corners])
    tris = []
    for i in range(n):
        for k in range(4):
            a, b = 4 * i + k, 4 * i + (k + 1) % 4
            tris += [(a, b, b + 4), (a, b + 4, a + 4)]
    tris += [(0, 1, 2), (0, 2, 3), (4 * n, 4 * n + 2, 4 * n + 1), (4 * n, 4 * n + 3, 4 * n + 2)]
    return pts, np.array(tris)


def fillers(m, ports, plate_y):
    """Solid fillers in the thin ends of the kidney slots, through both end plates."""
    r0, r1 = (m["r_rotor"] - 0.02) * M, (m["r_bore"] + m["e"] + 0.02) * M
    out = []
    for t0, t1 in slot_ends(m, ports):
        for y0, y1 in plate_y:
            out.append(sector(r0, r1, t0, t1, y0 * M, y1 * M))
    return out


def pipes(hports):
    """A straight pipe stub on each port bore: (inlet side, outlet side) regions."""
    out = {}
    for side, wall, cap in (("−X", "inletPipe", "inlet"), ("+X", "outletPipe", "outlet")):
        steps, _, _, face_x, _, _ = hports[side]
        r = steps[0] / 2 * M
        sign = -1 if side == "−X" else 1
        x0, x1 = sign * (face_x - OVERLAP_IN) * M, sign * (face_x + PIPE_IN) * M
        out[wall] = [tube(np.linspace(x0, x1, 40), r, 240, "x")]
        p, t = x_disk(x1, r, 30, 240)
        out[cap] = [(p, t if sign > 0 else t[:, ::-1])]
    return out


def drain_holes(housing):
    """The drilled holes from the can space to the side chambers: (diameter in, length in, end points in m)."""
    holes = []
    for f in housing.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder()
        d, p = c.Axis().Direction(), c.Axis().Location()
        if max(abs(d.X()), abs(d.Y()), abs(d.Z())) > 0.999 or s.LastUParameter() - s.FirstUParameter() < 6.28:
            continue
        p, d = np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()])
        pts = np.array([(q.X, q.Y, q.Z) for e in f.edges() for q in (e @ (i / 16) for i in range(17))])
        t = (pts - p) @ d
        ends = (p + t.min() * d, p + t.max() * d)
        holes.append((2 * c.Radius() / MM, (t.max() - t.min()) / MM, [e * 1e-3 for e in ends]))
    return holes


def write_obj(path, regions):
    """One OBJ file, one group per region: OpenFOAM reads each group as a surface region."""
    with open(path, "w") as f:
        n = 1
        for name, items in regions.items():
            for pts, tris in items:
                np.savetxt(f, pts, fmt="v %.7e %.7e %.7e")
                f.write(f"g {name}\n")
                np.savetxt(f, tris + n, fmt="f %d %d %d")
                n += len(pts)


def build_surfaces(parts, m, ports):
    regions = {}
    for patch, names in STATIC.items():
        regions[patch] = [mesh_of([s for n in names for s in named(parts, n)])]
    hardware = [s for n, ss in parts.items() if n.startswith(HARDWARE) for s in ss]
    regions["hardware"] = [mesh_of(hardware)]
    regions["rotating"] = [mesh_of([rotating_solid(parts)])]
    plates = [ybox(one(parts, n)) for n in ("03 Front End Plate", "05 Rear End Plate")]
    regions["slotEnds"] = fillers(m, ports, plates)
    regions.update(plug(m))
    regions.update(pipes(ports["housing_ports"]))
    return regions


# ---------- OpenFOAM case ----------

HEADER = """FoamFile
{{
    version 2.0;
    format ascii;
    class {cls};
    object {obj};
}}
"""


def foam(path, cls, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HEADER.format(cls=cls, obj=path.name) + body)


def vec(v):
    return "(" + " ".join(f"{x:.6g}" for x in v) + ")"


def properties(m):
    rho, nu = liquid()
    return dict(rho=rho, nu=nu,
                q=m["swept"] * M**3 * RPM / 60,                          # m^3/s
                dp=(P_OUTLET_PSIG - P_INLET_PSIG) * PA_PER_PSI / rho)    # kinematic, m^2/s^2


def write_case(regions, ports, holes, props, coarse, nproc):
    nu, q, dp = props["nu"], props["q"], props["dp"]
    lv = (1, 3, 2) if coarse else (2, 3, 3)       # walls, slots, holes; the slots stay fine, they set stability

    if CASE.exists():
        shutil.rmtree(CASE)
    (CASE / "constant" / "triSurface").mkdir(parents=True)
    write_obj(CASE / "constant" / "triSurface" / "pump.obj", regions)

    # background mesh: a box round the fluid, BASE_IN cells
    face_x = max(h[3] for h in ports["housing_ports"].values())
    lo = np.array([-(face_x + PIPE_IN + 0.2), -3.1, -2.9])
    hi = np.array([face_x + PIPE_IN + 0.2, 4.2, 2.9])
    n = np.ceil((hi - lo) / BASE_IN).astype(int)
    foam(CASE / "system" / "blockMeshDict", "dictionary", f"""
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
    ports_level = f"level ({lv[1]} {lv[1]}); patchInfo {{ type patch; }}"
    caps_level = f"level ({lv[0]} {lv[0]}); patchInfo {{ type patch; }}"
    hole_geo = "\n".join(
        f"    hole{i} {{ type searchableCylinder; point1 {vec(a)}; point2 {vec(b)}; radius {d * M:.6g}; }}"
        for i, (d, _, (a, b)) in enumerate(holes))
    hole_ref = "\n".join(f"        hole{i} {{ mode inside; levels ((1e15 {lv[2]})); }}" for i in range(len(holes)))
    inside = np.array([-(face_x + PIPE_IN / 2), 0.0123, 0.0117]) * M
    foam(CASE / "system" / "snappyHexMeshDict", "dictionary", f"""
castellatedMesh true;
snap true;
addLayers false;

geometry
{{
    pump.obj
    {{
        type triSurfaceMesh;
        name pump;
        regions
        {{
{names}
        }}
    }}
    slots {{ type searchableCylinder; point1 (0 {-1.1 * M:.6g} 0); point2 (0 {1.1 * M:.6g} 0); radius {1.85 * M:.6g}; }}
{hole_geo}
}}

castellatedMeshControls
{{
    maxLocalCells 4000000;
    maxGlobalCells 40000000;
    minRefinementCells 10;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 3;
    features ();
    refinementSurfaces
    {{
        pump
        {{
            level ({lv[0]} {lv[0]});
            patchInfo {{ type wall; }}
            regions
            {{
                inletPorts {{ {ports_level} }}
                outletPorts {{ {ports_level} }}
                inlet {{ {caps_level} }}
                outlet {{ {caps_level} }}
            }}
        }}
    }}
    resolveFeatureAngle 30;
    refinementRegions
    {{
        slots {{ mode inside; levels ((1e15 {lv[1]})); }}
{hole_ref}
    }}
    locationInMesh {vec(inside)};
    allowFreeStandingZoneFaces true;
}}

snapControls
{{
    nSmoothPatch 3;
    tolerance 2.0;
    nSolveIter 50;
    nRelaxIter 5;
    nFeatureSnapIter 10;
    implicitFeatureSnap true;
    explicitFeatureSnap false;
    multiRegionFeatureSnap false;
}}

addLayersControls
{{
    relativeSizes true;
    layers {{}}
    expansionRatio 1.0;
    finalLayerThickness 0.3;
    minThickness 0.1;
    nGrow 0;
    featureAngle 60;
    nRelaxIter 3;
    nSmoothSurfaceNormals 1;
    nSmoothNormals 3;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.3;
    minMedialAxisAngle 90;
    nBufferCellsNoExtrude 0;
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

    foam(CASE / "system" / "decomposeParDict", "dictionary", f"numberOfSubdomains {nproc};\nmethod scotch;\n")

    patches = ["inlet", "outlet", "inletPorts", "outletPorts"]
    fn = []
    for p in patches:
        fn.append(f"    Q_{p} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 10; log false; writeFields false; regionType patch; name {p}; operation sum; "
                  f"fields (phi); }}")
        fn.append(f"    p_{p} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 10; log false; writeFields false; regionType patch; name {p}; "
                  f"operation areaAverage; fields (p); }}")
    fn.append("    residuals { type solverInfo; libs (utilityFunctionObjects); fields (U p k omega); }")
    foam(CASE / "system" / "controlDict", "dictionary", f"""
application simpleFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {800 if coarse else 1500};
deltaT 1;
writeControl timeStep;
writeInterval {800 if coarse else 1500};
purgeWrite 1;
writeFormat binary;
writePrecision 8;
timeFormat general;
runTimeModifiable true;
functions
{{
{chr(10).join(fn)}
}}
""")
    foam(CASE / "system" / "fvSchemes", "dictionary", """
ddtSchemes { default steadyState; }
gradSchemes
{
    default Gauss linear;
    grad(U) cellLimited Gauss linear 1;
    grad(k) cellLimited Gauss linear 1;
    grad(omega) cellLimited Gauss linear 1;
}
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,k) bounded Gauss upwind;
    div(phi,omega) bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.33; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.33; }
wallDist { method meshWave; }
""")
    foam(CASE / "system" / "fvSolution", "dictionary", """
solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.05; }
    Phi { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; }
    "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
}
potentialFlow { nNonOrthogonalCorrectors 3; }
SIMPLE
{
    nNonOrthogonalCorrectors 1;
    consistent no;
    residualControl { p 1e-4; U 1e-5; "(k|omega)" 1e-5; }
}
relaxationFactors
{
    fields { p 0.3; }
    equations { U 0.7; "(k|omega)" 0.6; }
}
""")
    foam(CASE / "constant" / "transportProperties", "dictionary",
         f"transportModel Newtonian;\nnu {nu:.6g};\n")
    foam(CASE / "constant" / "turbulenceProperties", "dictionary",
         "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }\n")

    # boundary conditions
    r_in = ports["housing_ports"]["−X"][0][0] / 2 * M
    slot_w = 0.07 * M                    # in: the slot's width near its middle (CAD check), for its turbulence
    omega_rpm = RPM * 2 * math.pi / 60
    k0, w0 = 1e-3, 100.0
    const = '    #includeEtc "caseDicts/setConstraintTypes"\n'
    turb_in = lambda l: (f"{{ type turbulentIntensityKineticEnergyInlet; intensity 0.05; value uniform {k0}; }}",
                         f"{{ type turbulentMixingLengthFrequencyInlet; mixingLength {l:.6g}; value uniform {w0}; }}")
    k_in, w_in = turb_in(0.07 * 2 * r_in)
    k_sl, w_sl = turb_in(0.07 * 2 * slot_w)
    zero = "(0 0 0)"
    fields = {
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", zero, {
            "wall": "{ type noSlip; }",
            "inlet": f"{{ type pressureInletOutletVelocity; value uniform {zero}; }}",
            "outlet": f"{{ type inletOutlet; inletValue uniform {zero}; value uniform {zero}; }}",
            # an even draw over the slot faces: a negative inflow, which is steadier than flowRateOutletVelocity's
            # rescaling of the profile it finds there
            "inletPorts": f"{{ type flowRateInletVelocity; volumetricFlowRate {-q:.6g}; value uniform {zero}; }}",
            "outletPorts": f"{{ type flowRateInletVelocity; volumetricFlowRate {q:.6g}; value uniform {zero}; }}",
            "rotating": f"{{ type rotatingWallVelocity; origin (0 0 0); axis (0 -1 0); omega {omega_rpm:.6g}; }}",
        }),
        "p": ("volScalarField", "[0 2 -2 0 0 0 0]", "0", {
            "wall": "{ type zeroGradient; }",
            "inlet": "{ type totalPressure; p0 uniform 0; value uniform 0; }",
            "outlet": f"{{ type fixedValue; value uniform {dp:.6g}; }}",
            "inletPorts": "{ type zeroGradient; }",
            "outletPorts": "{ type zeroGradient; }",
        }),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", str(k0), {
            "wall": f"{{ type kqRWallFunction; value uniform {k0}; }}",
            "inlet": k_in,
            "outletPorts": k_sl,
            "outlet": f"{{ type inletOutlet; inletValue uniform {k0}; value uniform {k0}; }}",
            "inletPorts": f"{{ type inletOutlet; inletValue uniform {k0}; value uniform {k0}; }}",
        }),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", str(w0), {
            "wall": f"{{ type omegaWallFunction; value uniform {w0}; }}",
            "inlet": w_in,
            "outletPorts": w_sl,
            "outlet": f"{{ type inletOutlet; inletValue uniform {w0}; value uniform {w0}; }}",
            "inletPorts": f"{{ type inletOutlet; inletValue uniform {w0}; value uniform {w0}; }}",
        }),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "0", {
            "wall": "{ type nutkWallFunction; value uniform 0; }",
            **{p: "{ type calculated; value uniform 0; }" for p in patches},
        }),
    }
    for name, (cls, dim, val, bcs) in fields.items():
        body = "\n".join(f"    {p} {v}" for p, v in bcs.items())
        foam(CASE / "0.orig" / name, cls,
             f"dimensions {dim};\ninternalField uniform {val};\nboundaryField\n{{\n{const}{body}\n}}\n")
    (CASE / "case.foam").touch()


def run(cmd, log):
    print(f"  {cmd}", flush=True)
    with open(CASE / f"log.{log}", "w") as f:
        r = subprocess.run(["openfoam", "-c", cmd], cwd=CASE, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        sys.exit(f"{cmd} failed: see {CASE / f'log.{log}'}")


def solve(nproc):
    par = f"mpirun -np {nproc}"
    run("blockMesh", "blockMesh")
    run("decomposePar -force", "decomposePar")
    run(f"{par} snappyHexMesh -parallel -overwrite", "snappyHexMesh")
    run(f"{par} checkMesh -parallel -constant", "checkMesh")
    for proc in CASE.glob("processor*"):
        shutil.copytree(CASE / "0.orig", proc / "0", dirs_exist_ok=True)
    run(f"{par} potentialFoam -parallel", "potentialFoam")     # a smooth start for U
    run(f"{par} simpleFoam -parallel", "simpleFoam")
    run("reconstructParMesh -constant", "reconstructParMesh")
    run("reconstructPar -latestTime", "reconstructPar")


# ---------- results ----------

def series(fo, col=1):
    files = sorted((CASE / "postProcessing" / fo).glob("*/*.dat"))
    rows = [ln.split() for ln in files[-1].read_text().splitlines() if ln and not ln.startswith("#")]
    return np.array([float(r[0]) for r in rows]), np.array([float(r[col].strip("()")) for r in rows])


def last(fo, col=1):
    t, v = series(fo, col)
    return v[-1], int(t[-1])


def drift(fo):
    """How much a monitored value moved over the last 40% of the iterations, relative to its final value."""
    t, v = series(fo)
    tail = v[t >= 0.6 * t[-1]]
    return (tail.max() - tail.min()) / abs(v[-1])


def checkmesh():
    text = (CASE / "log.checkMesh").read_text()
    cells = int(re.search(r"cells:\s+(\d+)", text).group(1))
    ortho = float(re.search(r"non-orthogonality Max: ([\d.]+)", text).group(1))
    ok = "Mesh OK" in text
    return cells, ortho, ok


def converged():
    text = (CASE / "log.simpleFoam").read_text()
    return "reached convergence" in text


def hand_checks(m, ports, holes, props):
    """Bypass through the two holes as orifices in series; slot area and mean speed from the port arcs."""
    rho, nu, q, dp = props["rho"], props["nu"], props["q"], props["dp"] * props["rho"]
    d = holes[0][0] * M
    lengths = [h[1] * M for h in holes]
    a = math.pi * d**2 / 4
    q_b, f = 0.0, 0.02
    for _ in range(50):                  # friction factor from the hole's own Reynolds number (Blasius)
        k = sum(0.5 + f * length / d + 1.0 for length in lengths)    # entry, friction, exit, per hole
        q_b = a * math.sqrt(2 * dp / (rho * k))
        f = 0.316 * (q_b / a * d / nu) ** -0.25
    # kidney slot open area: between the rotor radius and the ring bore, over the port arc, in both end plates
    start, _, span = ports["ports"][0]
    th = np.linspace(start, start + span, 4001)
    sector_area = (ring_radius(m, th) ** 2 - m["r_rotor"] ** 2) / 2
    area = 2 * np.trapezoid(sector_area, np.radians(th)) * M**2
    t0, t1 = next(e for e in slot_ends(m, ports) if start - 2 < e[0] < start + span + 2)
    filled = (th >= t0) & (th <= t1)
    lost = 2 * np.trapezoid(np.where(filled, sector_area, 0), np.radians(th)) * M**2
    v = q / (area - lost)
    return dict(q_bypass=q_b, k=k, f=f, slot_area=area, slot_lost=lost, filled=(t0, t1), v_slot=v,
                head=0.5 * rho * v**2)


def report(m, ports, holes, props):
    rho = props["rho"]
    psi = lambda kin: kin * rho / PA_PER_PSI
    gpm = lambda q3: q3 / GPM_M3S
    cells, ortho, ok = checkmesh()
    q = {p: last(f"Q_{p}")[0] for p in ("inlet", "outlet", "inletPorts", "outletPorts")}
    p = {k: last(f"p_{k}")[0] for k in ("inlet", "outlet", "inletPorts", "outletPorts")}
    it = last("Q_inlet")[1]
    hc = hand_checks(m, ports, holes, props)
    q_swept = props["q"]
    q_in = -q["inlet"]
    bypass = q_swept - q_in

    print(f"\nCFD of the port passages, 2026-12-08 CAD, R-134a liquid at {T_F} F "
          f"(rho {rho / 27679.9047:.4f} lb/in^3, nu {props['nu'] / M**2:.3e} in^2/s)\n")
    print("| Mesh | Value |")
    print("|---|---|")
    print(f"| Cells | {cells:,} |")
    print(f"| Largest non-orthogonality | {ortho:.0f}° |")
    print(f"| checkMesh | {'OK' if ok else f'failed checks (see {(CASE / "log.checkMesh").relative_to(ROOT)})'} |")
    print(f"| Iterations | {it}, {'converged' if converged() else 'residuals level off before the limit'} |")
    print(f"| Change over the last 40% of them: inlet flow, inlet-slot pressure | {drift('Q_inlet'):.2%}, "
          f"{drift('p_inletPorts'):.1%} |")

    print("\n| Flow | GPM |")
    print("|---|---|")
    print(f"| Swept by the vanes (drawn from the inlet slots, pushed into the outlet slots) | {gpm(q_swept):.2f} |")
    print(f"| Through the inlet pipe: what the pump delivers | {gpm(q_in):.2f} ({q_in / q_swept:.1%} of swept) |")
    print(f"| Through the outlet pipe | {gpm(q['outlet']):.2f} |")
    print(f"| Round the can-space loop (swept less delivered) | {gpm(bypass):.2f} ({bypass / q_swept:.1%} of swept) |")
    print(f"| Same, by hand: two {holes[0][0]:.3f} in holes in series, K = {hc['k']:.2f} in all "
          f"| {gpm(hc['q_bypass']):.2f} |")

    print("\n| Pressure | psig |")
    print("|---|---|")
    print(f"| Inlet pipe end (set, total) | {P_INLET_PSIG:.1f} |")
    print(f"| Inlet slots, mean over their faces | {P_INLET_PSIG + psi(p['inletPorts']):.2f} |")
    print(f"| Outlet slots, mean over their faces | {P_INLET_PSIG + psi(p['outletPorts']):.2f} |")
    print(f"| Outlet pipe end (set) | {P_INLET_PSIG + psi(p['outlet']):.1f} |")
    print(f"| Lost from the inlet pipe to the slots | {psi(p['inlet'] - p['inletPorts']):.3f} psi |")
    print(f"| Lost from the slots to the outlet pipe | {psi(p['outletPorts'] - p['outlet']):.3f} psi |")
    print(f"| Dynamic head of the mean slot speed, by hand | {hc['head'] / PA_PER_PSI:.3f} psi |")

    print("\n| Kidney slots, by hand | Value |")
    print("|---|---|")
    print(f"| Open area, both end plates, one side | {hc['slot_area'] / M**2:.3f} in² |")
    print(f"| Filled in the model: the thin end, under {SLOT_MIN_IN} in wide ({hc['filled'][0]:.0f}° to "
          f"{hc['filled'][1]:.0f}° on the outlet side) | {hc['slot_lost'] / M**2:.3f} in² "
          f"({hc['slot_lost'] / hc['slot_area']:.0%}) |")
    print(f"| Mean speed at the swept flow, over the area left open | {hc['v_slot'] / FT:.1f} ft/s |")
    return dict(q=q, p=p, bypass=bypass, hc=hc)


def speeds(mesh, m, holes, hc, bypass):
    """Peak liquid speeds in the slots and the drilled holes, from the solved field, beside the mean speeds."""
    c = mesh.cell_centers().points
    v = mesh.cell_data["speed"]
    r = np.hypot(c[:, 0], c[:, 2])
    face = m["face_y"]["rear"]
    slot = (r > m["r_rotor"]) & (r < m["r_bore"] + m["e"]) & (np.abs(c[:, 1]) > face) & (np.abs(c[:, 1]) < face + 0.5)
    in_hole = np.zeros(len(c), bool)
    for d, _, (a, b) in holes:
        a, b = np.array(a) / M, np.array(b) / M
        u = (b - a) / np.linalg.norm(b - a)
        t = (c - a) @ u
        off = np.linalg.norm(c - a - np.outer(t, u), axis=1)
        in_hole |= (t > 0) & (t < np.linalg.norm(b - a)) & (off < d / 2)
    mean_hole = bypass / (math.pi * (holes[0][0] * M) ** 2 / 4)
    print("\n| Speed | ft/s |")
    print("|---|---|")
    print(f"| Kidney slots: mean at the swept flow (by hand); fastest 1% of cells and fastest cell (CFD) "
          f"| {hc['v_slot'] / FT:.1f}; {np.percentile(v[slot], 99):.1f} and {v[slot].max():.1f} |")
    print(f"| Drilled holes: mean at the CFD's loop flow (by hand); fastest cell (CFD) "
          f"| {mean_hole / FT:.0f}; {v[in_hole].max():.0f} |")
    print(f"| Anywhere | {v.max():.0f} |")


# ---------- pictures ----------

# one-hue sequential ramp (blue, light to dark): the dataviz reference palette
BLUES = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
         "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
INK, INK2 = "#191919", "#666666"
GREYS = {
    "01 Housing": "#c9ccd0", "02 Front Cover": "#d6d8db", "03 Front End Plate": "#aeb3b9",
    "05 Rear End Plate": "#aeb3b9", "04 Cam Ring": "#8e959d", "06 Rotor": "#7d848c", "07 Vane": "#5f666e",
    "08 Shaft": "#6d747c", "09 Bushing": "#4a4f55", "10 Inner Magnet Hub": "#9aa0a7",
    "11 Containment CAN": "#bfc3c8", "15a Rotor Key": "#6d747c", "15b Hub Key": "#6d747c",
}


def seated_vanes(parts, m):
    """The vanes moved along their slots until their tips touch the ring, as cad/models/pump_running.py does: the
    STEP draws some too far in and some into the ring."""
    a = math.radians(m["ring_centre_angle"])
    rx, rz = m["e"] * math.sin(a) * MM, m["e"] * math.cos(a) * MM
    out = []
    for v in named(parts, "07 Vane"):
        c = v.center()
        th = math.atan2(c.X, c.Z)
        ux, uz = math.sin(th), math.cos(th)
        tip = next(f for f in v.faces() if BRepAdaptor_Surface(f.wrapped).GetType() == GeomAbs_Cylinder)
        cyl = BRepAdaptor_Surface(tip.wrapped).Cylinder()
        r_tip, p = cyl.Radius(), cyl.Axis().Location()
        drawn = math.hypot(p.X(), p.Z())
        reach = m["r_bore"] * MM - r_tip
        uc = ux * rx + uz * rz
        want = uc + math.sqrt(reach**2 - (rx**2 + rz**2) + uc**2)
        out.append(v.translate((ux * (want - drawn), 0, uz * (want - drawn))))
    return out


def cutaway(parts, m):
    """The parts round the liquid, cut at Z = 0 with the +Z half taken away, as PyVista surfaces in inches."""
    import build123d as bd
    import pyvista as pv
    keep = bd.Pos(0, 0, -150) * bd.Box(800, 800, 300)       # mm: everything below Z = 0
    out = []
    for name, colour in GREYS.items():
        solids = seated_vanes(parts, m) if name == "07 Vane" else named(parts, name)
        for s in solids:
            try:
                half = s & keep
            except Exception:  # noqa: BLE001 - a boolean that fails just leaves the part out of the picture
                continue
            if half is None or not half.solids():
                continue
            pts, tris = mesh_of(half.solids(), tol_mm=0.05)
            faces = np.hstack([np.full((len(tris), 1), 3), tris]).ravel()
            out.append((pv.PolyData(pts / M, faces), colour))
    return out


def flow_field():
    import pyvista as pv
    reader = pv.OpenFOAMReader(str(CASE / "case.foam"))
    reader.set_active_time_value(reader.time_values[-1])
    reader.enable_all_patch_arrays()
    data = reader.read()

    def inches(ds):              # points only: PyVista's scale() would scale the velocity vectors too
        ds.points = ds.points / M
        return ds

    mesh = inches(data["internalMesh"])
    mesh.point_data["speed"] = np.linalg.norm(mesh.point_data["U"], axis=1) / FT
    mesh.cell_data["speed"] = np.linalg.norm(mesh.cell_data["U"], axis=1) / FT
    patches = {k: inches(data["boundary"][k]) for k in data["boundary"].keys()}
    return mesh, patches


STUB_IN = 0.9                # in: how much of each pipe stub the pictures show beyond the port face
CUTAWAY_CAMERA = [(-2.5, -6.5, 13.0), (0.0, 1.2, -0.8), (0, 1, 0)]     # from above the cut, the motor end up
CUTAWAY_ZOOM = 1.1
SPEEDS = (0.5, 1, 2, 5, 10, 20, 50, 100)     # ft/s, the colour bar's labels


def seeds(patches, ports):
    """Streamline start points: across the inlet pipe just outside the port face, and just inside the outlet slots."""
    import pyvista as pv
    face_x = ports["housing_ports"]["−X"][3]
    r = ports["housing_ports"]["−X"][0][0] / 2
    rr, tt = np.meshgrid(np.sqrt(np.linspace(0.02, 0.9, 8)) * r, np.linspace(0, 2 * np.pi, 32, endpoint=False))
    inlet = np.column_stack([np.full(rr.size, -(face_x + STUB_IN)),
                             (rr * np.sin(tt)).ravel(), (rr * np.cos(tt)).ravel()])
    c = patches["outletPorts"].cell_centers().points
    c = c[:: max(1, len(c) // 250)].copy()
    c[:, 1] += np.where(c[:, 1] < 0, -0.03, 0.03)          # into the slot, away from the plug face
    return pv.PolyData(inlet), pv.PolyData(c)


def streamlines(mesh, source):
    """Streamlines, checked: every point must lie in a fluid cell, or the tracer has strayed out of the mesh."""
    lines = mesh.streamlines_from_source(source, vectors="U", integration_direction="forward",
                                         interpolator_type="cell", initial_step_length=0.2, max_steps=20000,
                                         max_length=200, terminal_speed=1e-5)
    stray = (mesh.find_containing_cell(lines.points) < 0).sum()
    if stray > 0.001 * lines.n_points:
        print(f"  warning: {stray} of {lines.n_points} streamline points lie outside the mesh")
    return lines


def in_view(ds, x_max):
    """What lies below the cut (Z < 0) and within x_max of the shaft axis along X."""
    ds = ds.clip(normal="z", origin=(0, 0, 0.02), invert=True)
    ds = ds.clip(normal="x", origin=(x_max, 0, 0), invert=True)
    return ds.clip(normal="-x", origin=(-x_max, 0, 0), invert=True)


def labels(m, ports, holes):
    """Where the pictures name the parts of the flow path: text position and, for a leader line, what it points at
    (inches, on the cut plane)."""
    face_x = ports["housing_ports"]["−X"][3]
    hole = max(holes, key=lambda h: h[2][0][0])                 # the +X hole
    mid = (np.array(hole[2][0]) + np.array(hole[2][1])) / 2 / M
    slot = (-(m["r_rotor"] + 0.035), -(m["face_y"]["rear"] + 0.4), 0.0)     # front plate, inlet side
    return {
        "Inlet, 55 psig": ((-(face_x + 0.5), -1.3, 0.0), None),
        "Outlet, 150 psig": ((face_x + 0.5, -1.3, 0.0), None),
        "Drilled hole": ((mid[0] + 1.6, mid[1] + 1.0, 0.0), (mid[0], mid[1], 0.0)),
        "Can space, magnet hub turning": ((0.0, 4.45, 0.0), None),
        "Kidney slot": ((-3.4, -2.6, 0.0), slot),
    }


def blues(lightest=0):
    import matplotlib.colors as mcolors
    return mcolors.LinearSegmentedColormap.from_list("blues", BLUES[lightest:])


def speed_bar(k=1.0):
    """Colour bar settings; k scales the text for a smaller picture."""
    return dict(title="Liquid speed, ft/s\n", color=INK, title_font_size=round(28 * k), label_font_size=round(24 * k),
                n_labels=2, vertical=True, position_x=0.92, position_y=0.22, width=0.035, height=0.56)


def scene(p, solid):
    for poly, colour in solid:
        p.add_mesh(poly, color=colour, smooth_shading=True, specular=0.15, show_edges=False)
    p.set_background("white")


def decorate(p, names, k=1.0):
    """Names with leader lines, and the colour bar labelled at round speeds (it runs on a log scale)."""
    import pyvista as pv
    from vtkmodules.vtkCommonCore import vtkDoubleArray
    lift = np.array([0, 0, 0.05])                   # just above the cut face, so the parts don't hide it
    for at, target in names.values():
        if target is not None:
            a, b = np.array(at), np.array(target)
            start = a + 0.3 * (b - a) / np.linalg.norm(b - a)     # stop short of the text
            p.add_mesh(pv.Line(start + lift, b + lift), color=INK2, line_width=max(1, round(3 * k)))
    p.add_point_labels(np.array([at for at, _ in names.values()]), list(names), font_size=round(30 * k),
                       text_color=INK, shape=None, show_points=False, always_visible=True,
                       justification_horizontal="center", justification_vertical="center")
    sb = p.scalar_bar
    values = vtkDoubleArray()
    for s in SPEEDS:
        values.InsertNextValue(s)
    sb.SetUseCustomLabels(True)
    sb.SetCustomLabels(values)
    sb.SetDrawTickLabels(True)
    sb.SetLabelFormat("%g")


def figures(parts, m, ports, holes, mesh, patches, solid=None):
    import pyvista as pv
    pv.OFF_SCREEN = True
    FIGS.mkdir(parents=True, exist_ok=True)
    solid = solid or cutaway(parts, m)
    face_x = ports["housing_ports"]["−X"][3]
    lo, hi = SPEEDS[0], SPEEDS[-1]
    names = labels(m, ports, holes)

    # 1. Streamlines inside the cut-away pump
    p = pv.Plotter(off_screen=True, window_size=(2400, 1500))
    scene(p, solid)
    for i, source in enumerate(seeds(patches, ports)):
        lines = in_view(streamlines(mesh, source), face_x + STUB_IN)
        p.add_mesh(lines.tube(radius=0.014, n_sides=10), scalars="speed", cmap=blues(3), log_scale=True,
                   clim=(lo, hi), smooth_shading=True, scalar_bar_args=speed_bar(), show_scalar_bar=i == 0)
    p.camera_position = CUTAWAY_CAMERA
    p.camera.zoom(CUTAWAY_ZOOM)
    decorate(p, names)
    p.screenshot(FIGS / "flow_cutaway.png")
    p.close()

    # 2. Speed on the cut plane, seen square on
    cut = in_view(mesh.slice(normal="z", origin=(0, 0, 0.001)), face_x + STUB_IN)
    p = pv.Plotter(off_screen=True, window_size=(2400, 1500))
    scene(p, solid)
    p.add_mesh(cut, scalars="speed", cmap=blues(), log_scale=True, clim=(lo, hi), lighting=False,
               scalar_bar_args=speed_bar())
    p.view_xy()
    p.enable_parallel_projection()
    p.camera.zoom(1.25)
    decorate(p, names)
    p.screenshot(FIGS / "speed_section.png")
    p.close()
    print(f"\nWrote flow_cutaway.png and speed_section.png in {FIGS} (speed on a log scale, {lo}-{hi} ft/s)")
    return solid


GIF_SIZE = (1600, 1000)      # px
GIF_FRAMES = 30              # one seamless loop
GIF_FRAME_MS = 40
DOT_GAP_S = 0.005            # s of real time between dots on a streamline: 0.3 in apart where the liquid runs 5 ft/s


def tracks(lines):
    """Each streamline as (time in s from its seed, points in inches, speed in ft/s). The tracer integrates inches
    against U in m/s, so its IntegrationTime is in units of 0.0254 s."""
    t, pts, v = lines.point_data["IntegrationTime"] * M, lines.points, lines.point_data["speed"]
    conn, out, i = lines.lines, [], 0
    while i < len(conn):
        n = conn[i]
        ids = conn[i + 1:i + 1 + n]
        i += n + 1
        if n > 2 and t[ids][-1] > DOT_GAP_S:
            out.append((t[ids], pts[ids], v[ids]))
    return out


def dots(paths, phase, offsets):
    """Where the dots are at a point in the loop (phase 0-1): on each streamline, one every DOT_GAP_S of travel. Each
    streamline starts its dots at its own offset, so the seeds' grid doesn't show."""
    xyz, speed = [], []
    for (t, pts, v), off in zip(paths, offsets):
        when = ((phase + off) % 1 + np.arange(int(t[-1] / DOT_GAP_S))) * DOT_GAP_S
        when = when[when <= t[-1]]
        xyz.append(np.column_stack([np.interp(when, t, pts[:, j]) for j in range(3)]))
        speed.append(np.interp(when, t, v))
    return np.vstack(xyz), np.concatenate(speed)


def animation(parts, m, ports, holes, mesh, patches, solid=None):
    """Dots carried along the streamlines at their own speeds, slowed down, as a looping GIF over the cutaway."""
    import pyvista as pv
    from PIL import Image
    pv.OFF_SCREEN = True
    solid = solid or cutaway(parts, m)
    face_x = ports["housing_ports"]["−X"][3]
    x_max = face_x + STUB_IN
    lo, hi = SPEEDS[0], SPEEDS[-1]
    k = GIF_SIZE[0] / 2400
    all_lines = [streamlines(mesh, s) for s in seeds(patches, ports)]
    paths = [p for lines in all_lines for p in tracks(lines)]
    offsets = np.random.default_rng(0).random(len(paths))

    p = pv.Plotter(off_screen=True, window_size=GIF_SIZE)
    scene(p, solid)
    for lines in all_lines:                          # the paths, faint
        p.add_mesh(in_view(lines, x_max), color=BLUES[1], line_width=1)
    key = pv.PolyData(np.array([[0.0, 0.0, -50.0], [0.0, 0.0, -50.0]]))   # out of sight: it carries the colour bar
    key["speed"] = [lo, hi]
    p.add_mesh(key, scalars="speed", cmap=blues(3), log_scale=True, clim=(lo, hi), scalar_bar_args=speed_bar(k),
               point_size=0.1)
    p.camera_position = CUTAWAY_CAMERA
    p.camera.zoom(CUTAWAY_ZOOM)
    decorate(p, names=labels(m, ports, holes), k=k)
    frames, actor = [], None
    for f in range(GIF_FRAMES):
        xyz, speed = dots(paths, f / GIF_FRAMES, offsets)
        seen = (xyz[:, 2] < 0.02) & (np.abs(xyz[:, 0]) < x_max)
        cloud = pv.PolyData(xyz[seen])
        cloud["speed"] = speed[seen]
        if actor is not None:
            p.remove_actor(actor)
        actor = p.add_mesh(cloud, scalars="speed", cmap=blues(3), log_scale=True, clim=(lo, hi),
                           render_points_as_spheres=True, point_size=round(11 * k), show_scalar_bar=False)
        frames.append(Image.fromarray(p.screenshot(return_img=True)))
    p.close()
    palette = frames[0].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    gif = [fr.quantize(palette=palette, dither=Image.Dither.NONE) for fr in frames]
    path = FIGS / "flow_animation.gif"
    gif[0].save(path, save_all=True, append_images=gif[1:], duration=GIF_FRAME_MS, loop=0, optimize=True)
    slow = GIF_FRAMES * GIF_FRAME_MS / 1000 / DOT_GAP_S
    print(f"Wrote flow_animation.gif in {FIGS}: {GIF_FRAMES} frames, a {GIF_FRAMES * GIF_FRAME_MS / 1000:.1f} s "
          f"loop, the liquid {slow:.0f} times slower than real")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--coarse", action="store_true", help="coarse mesh, to try the set-up")
    ap.add_argument("--report", action="store_true", help="report and draw from the last run")
    ap.add_argument("--np", type=int, default=max(1, (os.cpu_count() or 2) - 2), help="processes")
    a = ap.parse_args()
    global CASE, FIGS
    if a.coarse:                 # its own case, and its pictures stay out of the docs
        CASE = ROOT / "tmp" / "cfd_ports_coarse"
        FIGS = CASE / "figures"
    if shutil.which("openfoam") is None and not a.report:
        sys.exit("OpenFOAM isn't installed: brew install --cask gerlero/openfoam/openfoam")

    print("Reading the CAD...", flush=True)
    parts = load_model()
    m = pumping_element(parts)
    ports = porting(parts, m)
    holes = drain_holes(one(parts, "01 Housing"))
    props = properties(m)
    if not a.report:
        print("Writing the case...", flush=True)
        write_case(build_surfaces(parts, m, ports), ports, holes, props, a.coarse, a.np)
        solve(a.np)
    r = report(m, ports, holes, props)
    mesh, patches = flow_field()
    speeds(mesh, m, holes, r["hc"], r["bypass"])
    solid = figures(parts, m, ports, holes, mesh, patches)
    animation(parts, m, ports, holes, mesh, patches, solid)


if __name__ == "__main__":
    main()
