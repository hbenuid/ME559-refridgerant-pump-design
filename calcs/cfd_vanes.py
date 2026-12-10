"""CFD of the pumping element with the vanes moving (stage 1 of the moving-mesh CFD), with OpenFOAM.

The seven vane pockets of the team's 2026-12-08 CAD (D45) turn with the rotor and grow and shrink as they go, and
liquid flows into and out of them through the kidney ports in the end plates. What it computes:

- the flow in and out over a turn, against the swept flow (a check of the moving mesh: they must agree);
- the pressure in each pocket as it goes round, including the 2.8° where a pocket is sealed as it crosses a land and
  the jump when it opens to the other port (Q36);
- the flow pulsation the vanes make at the ports.

The model:

- One half of the pump's length: from the rotor's mid-plane (a symmetry plane) to the face of one end plate, where
  the pockets slide past the kidney port. Both end plates are ported alike, so the whole pump is twice this.
- The pockets are meshed in the rotor's frame, where three of their sides stay put: the rotor surface and the two vane
  faces. Only the fourth, the ring bore, moves in and out. Each mesh point is placed by formula every time step
  (OpenFOAM's codedPoints0 motion solver): turned with the rotor, and stretched along the pocket's depth to reach
  the ring. The vane tips touch the ring, so no liquid passes a vane; the 0.008 in rounded corners of each tip are
  left out.
- Each kidney port is a slot 0.25 in deep, ending at 55 psig (inlet, −X, Q34) or 150 psig (outlet). The pockets'
  end faces slide past the port faces through cyclicACMI interfaces: liquid passes where they overlap, and the end
  plate is a wall elsewhere.
- R-134a liquid at 150 °F, slightly compressible (its speed of sound from CoolProp), so a sealed pocket that changes
  volume builds pressure instead of breaking the solver. Laminar. No leakage: no side gaps, slot clearances or
  under-vane spaces.
- 3600 RPM, half a degree per time step, three turns: two to settle, the third recorded.

Run:
    uv run calcs/cfd_vanes.py            # build, run (about 25 minutes), report
    uv run calcs/cfd_vanes.py --report   # report from the last run, in tmp/cfd_vanes/

Needs OpenFOAM v2606 (calcs/cfd_ports.py says how to install it) and a C++ compiler for the coded motion.
"""

import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from CoolProp.CoolProp import PropsSI

from cad_check import load, named, porting, pumping_element
from r134a_properties import ATM_PSI, P_INLET_PSIG, P_OUTLET_PSIG, PA_PER_PSI, f_to_k

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "cad" / "2026-12-08__Mag_pump_assembly.step"   # the file it ran on (cad_check reads the newest)
CASE = ROOT / "tmp" / "cfd_vanes"
M = 0.0254
T_F = 150
RPM = 3600
STEP_DEG = 0.5               # rotor turn per time step
TURNS = 3                    # the last is recorded
WRITE_EVERY = 4              # time steps between saved fields in the last turn (2°)
PORT_DEPTH_IN = 0.25         # the modelled length of each kidney slot
PORT_MIN_IN = 0.0            # trim the ports' ends where they are narrower than this (0: the CAD's ports)
NI, NJ, NL = 48, 10, 4       # cells across a pocket, through its depth, along half the rotor length
PORT_NI = 80                 # cells along a port
GPM_M3S = 3.785411784e-3 / 60


# ---------- geometry ----------

def unit(th):
    """Radial and tangential unit vectors at th (radians from +Z towards +X), as (X, Z)."""
    return np.array([math.sin(th), math.cos(th)]), np.array([math.cos(th), -math.sin(th)])


class Element:
    """The pumping element in the plane (X, Z), in metres; angles in radians from +Z towards +X."""

    def __init__(self, m, ports, vanes0):
        a = math.radians(m["ring_centre_angle"])
        self.c = m["e"] * M * np.array([math.sin(a), math.cos(a)])
        self.R, self.r = m["r_bore"] * M, m["r_rotor"] * M
        self.t = m["t_vane"] * M
        self.h, self.r_tip = m["h_vane"] * M, m["r_tip"] * M
        self.half_len = m["face_y"]["rear"] * M        # the mid-plane to the rear end plate's face
        self.z = m["z"]
        self.pitch = 2 * math.pi / self.z
        self.phi0 = math.radians(vanes0[0])             # vane 0, as the STEP draws it
        self.ports = [(math.radians(s), math.radians(w)) for s, _, w in ports["ports"]]
        self.swept = m["swept"] * M**3 * RPM / 60     # m^3/s, the whole pump

    def ring_centre(self, turn):
        """The ring bore's centre in the rotor's frame, once the rotor has turned by `turn` (radians, + clockwise)."""
        c, s = math.cos(-turn), math.sin(-turn)
        return np.array([c * self.c[0] + s * self.c[1], -s * self.c[0] + c * self.c[1]])

    def pocket_frame(self, k):
        """Pocket k in the rotor's frame: its vane angles and the ends of its rotor arc."""
        pa = self.phi0 + k * self.pitch
        pb = pa + self.pitch
        q = self.t / 2
        s = math.sqrt(self.r**2 - q**2)
        ua, na = unit(pa)
        ub, nb = unit(pb)
        a1, b1 = s * ua + q * na, s * ub - q * nb
        psi_a = math.atan2(a1[0], a1[1])
        psi_b = psi_a + (math.atan2(b1[0], b1[1]) - psi_a) % (2 * math.pi)
        return ua, ub, psi_a, psi_b

    def pocket_point(self, k, xi, eta, turn=0.0):
        """A point of pocket k at (xi across, eta through the depth), in the rotor's frame, as (X, Z)."""
        ua, ub, psi_a, psi_b = self.pocket_frame(k)
        psi = psi_a + xi * (psi_b - psi_a)
        p_in = self.r * np.array([math.sin(psi), math.cos(psi)])
        d = (1 - xi) * ua + xi * ub
        d /= np.linalg.norm(d)
        w = p_in - self.ring_centre(turn)
        b = d @ w
        s = -b + math.sqrt(b * b - (w @ w - self.R**2))
        return p_in + eta * s * d

    def ring_radius(self, th):
        u, _ = unit(th)
        uc = u @ self.c
        return uc + math.sqrt(uc**2 - self.c @ self.c + self.R**2)

    def pocket_outline(self, k, turn, n=200):
        """Pocket k's outline in the fixed frame once the rotor has turned by `turn` (radians, + clockwise)."""
        inner = [self.pocket_point(k, x, 0.0, turn) for x in np.linspace(0, 1, n)]
        outer = [self.pocket_point(k, x, 1.0, turn) for x in np.linspace(1, 0, n)]
        pts = np.array(inner + outer)
        c, s = math.cos(turn), math.sin(turn)
        return np.column_stack([c * pts[:, 0] + s * pts[:, 1], -s * pts[:, 0] + c * pts[:, 1]])

    def pocket_area(self, k, turn):
        x, y = self.pocket_outline(k, turn).T
        return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

    def sealed(self, k, turn):
        """True when no part of pocket k lies over a port: its whole angular span sits on a land."""
        ang = np.arctan2(*self.pocket_outline(k, turn, 40).T)
        for start, width in self.ports:
            if np.any((ang - start) % (2 * math.pi) <= width):
                return False
        return True

    def vane(self, th):
        """A vane's outline at th, its rounded tip on the ring, as (X, Z) points."""
        u, n = unit(th)
        reach = self.R - self.r_tip
        uc = u @ self.c
        tip = uc + math.sqrt(reach**2 - self.c @ self.c + uc**2)
        q = np.linspace(-self.t / 2, self.t / 2, 21)
        s = tip + np.sqrt(self.r_tip**2 - q**2)
        base = tip + self.r_tip - self.h
        local = [(-self.t / 2, base)] + list(zip(q, s)) + [(self.t / 2, base)]
        return np.array([sv * u + qv * n for qv, sv in local])


# ---------- mesh ----------

def blocks(el):
    """Hex blocks as point grids [i, j, l, 3] in metres, with a patch name for each of their six sides."""
    out = []
    ys = np.linspace(0.0, el.half_len, NL + 1)
    for k in range(el.z):
        grid = np.zeros((NI + 1, NJ + 1, NL + 1, 3))
        for i in range(NI + 1):
            for j in range(NJ + 1):
                x, zz = el.pocket_point(k, i / NI, j / NJ)
                grid[i, j, :, 0], grid[i, j, :, 1], grid[i, j, :, 2] = x, ys, zz
        out.append(dict(grid=grid, zone=f"pocket{k}", params=(k,),
                        sides=dict(imin="vanes", imax="vanes", jmin="rotor", jmax="ring", lmin="midplane",
                                   lmax=("pocketEnd", "pocketEnd_blockage"))))
    yp = np.linspace(el.half_len, el.half_len + PORT_DEPTH_IN * M, NL + 1)
    for start, width in el.ports:
        end = "outlet" if 0 < (start + width / 2) % (2 * math.pi) < math.pi else "inlet"    # +X is the outlet
        if PORT_MIN_IN > 0:                          # a test: leave out the ports' thinnest ends
            th = np.linspace(start, start + width, 4001)
            wide = th[[el.ring_radius(t) - el.r >= PORT_MIN_IN * M for t in th]]
            start, width = wide.min(), wide.max() - wide.min()
        grid = np.zeros((PORT_NI + 1, NJ + 1, NL + 1, 3))
        for i, th in enumerate(np.linspace(start, start + width, PORT_NI + 1)):
            u, _ = unit(th)
            for j, rad in enumerate(np.linspace(el.r, el.ring_radius(th), NJ + 1)):
                grid[i, j, :, 0], grid[i, j, :, 1], grid[i, j, :, 2] = rad * u[0], yp, rad * u[1]
        out.append(dict(grid=grid, zone=f"{end}Port", params=None,
                        sides=dict(imin="portWalls", imax="portWalls", jmin="portWalls", jmax="portWalls",
                                   lmin=("portEnd", "portEnd_blockage"), lmax=end)))
    return out


def right_handed(b):
    """Flip a block along l if its i, j, l run left-handed, so every cell's faces point outwards."""
    g = b["grid"]
    v = np.dot(np.cross(g[1, 0, 0] - g[0, 0, 0], g[0, 1, 0] - g[0, 0, 0]), g[0, 0, 1] - g[0, 0, 0])
    if v < 0:
        b["grid"] = g[:, :, ::-1]
        b["sides"]["lmin"], b["sides"]["lmax"] = b["sides"]["lmax"], b["sides"]["lmin"]
        b["flipped"] = True
    return b


def polymesh(bl):
    """Points, faces, owner, neighbour and patches of a mesh made of separate hex blocks (no shared faces)."""
    points, faces, owner, neighbour, patches, zones, params = [], [], [], [], {}, {}, []
    p_off = c_off = 0
    for b in bl:
        g = b["grid"]
        ni, nj, nl = (s - 1 for s in g.shape[:3])
        pid = lambda i, j, l: p_off + i + (ni + 1) * (j + (nj + 1) * l)     # noqa: E731
        cid = lambda i, j, l: c_off + i + ni * (j + nj * l)                 # noqa: E731
        for l in range(nl + 1):
            for j in range(nj + 1):
                for i in range(ni + 1):
                    points.append(g[i, j, l])
                    if b["params"] is not None:
                        ll = nl - l if b.get("flipped") else l
                        params.append((b["params"][0], i / ni, j / nj, ll))
                    else:
                        params.append((-1, 0.0, 0.0, 0))
        zones[b["zone"]] = list(range(c_off, c_off + ni * nj * nl))
        for l in range(nl):
            for j in range(nj):
                for i in range(ni):
                    v = [pid(i, j, l), pid(i + 1, j, l), pid(i + 1, j + 1, l), pid(i, j + 1, l),
                         pid(i, j, l + 1), pid(i + 1, j, l + 1), pid(i + 1, j + 1, l + 1), pid(i, j + 1, l + 1)]
                    c = cid(i, j, l)
                    sides = {"imin": (v[0], v[4], v[7], v[3]), "imax": (v[1], v[2], v[6], v[5]),
                             "jmin": (v[0], v[1], v[5], v[4]), "jmax": (v[3], v[7], v[6], v[2]),
                             "lmin": (v[0], v[3], v[2], v[1]), "lmax": (v[4], v[5], v[6], v[7])}
                    if i < ni - 1:
                        faces.append(sides["imax"]); owner.append(c); neighbour.append(c + 1)
                    if j < nj - 1:
                        faces.append(sides["jmax"]); owner.append(c); neighbour.append(c + ni)
                    if l < nl - 1:
                        faces.append(sides["lmax"]); owner.append(c); neighbour.append(c + ni * nj)
                    for side, on in (("imin", i == 0), ("imax", i == ni - 1), ("jmin", j == 0),
                                     ("jmax", j == nj - 1), ("lmin", l == 0), ("lmax", l == nl - 1)):
                        if on:
                            names = b["sides"][side]
                            for name in (names if isinstance(names, tuple) else (names,)):
                                patches.setdefault(name, []).append((sides[side], c))
        p_off += (ni + 1) * (nj + 1) * (nl + 1)
        c_off += ni * nj * nl
    return np.array(points), faces, owner, neighbour, patches, zones, params


HEADER = """FoamFile
{{
    version     2.0;
    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
"""

PATCH_TYPES = {
    "vanes": "wall", "rotor": "wall", "ring": "wall", "portWalls": "wall", "midplane": "symmetry",
    "pocketEnd_blockage": "wall", "portEnd_blockage": "wall", "inlet": "patch", "outlet": "patch",
}


def write_mesh(bl):
    points, faces, owner, neighbour, patches, zones, params = polymesh(bl)
    d = CASE / "constant" / "polyMesh"
    d.mkdir(parents=True)
    hdr = lambda cls, obj: HEADER.format(cls=cls, loc="constant/polyMesh", obj=obj)   # noqa: E731
    with open(d / "points", "w") as f:
        f.write(hdr("vectorField", "points") + f"{len(points)}\n(\n")
        f.writelines(f"({x:.12g} {y:.12g} {z:.12g})\n" for x, y, z in points)
        f.write(")\n")
    order = list(patches)
    all_faces = list(faces) + [fc for name in order for fc, _ in patches[name]]
    all_owner = list(owner) + [c for name in order for _, c in patches[name]]
    with open(d / "faces", "w") as f:
        f.write(hdr("faceList", "faces") + f"{len(all_faces)}\n(\n")
        f.writelines(f"4({a} {b} {c} {e})\n" for a, b, c, e in all_faces)
        f.write(")\n")
    for name, data in (("owner", all_owner), ("neighbour", neighbour)):
        with open(d / name, "w") as f:
            f.write(hdr("labelList", name) + f"{len(data)}\n(\n")
            f.writelines(f"{x}\n" for x in data)
            f.write(")\n")
    start = len(faces)
    with open(d / "boundary", "w") as f:
        f.write(hdr("polyBoundaryMesh", "boundary") + f"{len(order)}\n(\n")
        for name in order:
            n = len(patches[name])
            if name in ("pocketEnd", "portEnd"):
                other = "portEnd" if name == "pocketEnd" else "pocketEnd"
                f.write(f"    {name}\n    {{\n        type cyclicACMI;\n        inGroups 1(cyclicACMI);\n"
                        f"        nFaces {n};\n        startFace {start};\n        matchTolerance 0.0001;\n"
                        f"        transform noOrdering;\n        neighbourPatch {other};\n"
                        f"        nonOverlapPatch {name}_blockage;\n    }}\n")
            else:
                kind = PATCH_TYPES[name]
                group = f"        inGroups 1({kind});\n" if kind != "patch" else ""
                f.write(f"    {name}\n    {{\n        type {kind};\n{group}        nFaces {n};\n"
                        f"        startFace {start};\n    }}\n")
            start += n
        f.write(")\n")
    with open(d / "cellZones", "w") as f:
        f.write(hdr("regIOobject", "cellZones") + f"{len(zones)}\n(\n")
        for name, cells in zones.items():
            f.write(f"{name}\n{{\n    type cellZone;\ncellLabels List<label> {len(cells)}\n(\n")
            f.writelines(f"{c}\n" for c in cells)
            f.write(")\n;\n}\n")
        f.write(")\n")
    # what the motion needs for each point: its pocket (-1: stays still) and place in it
    with open(CASE / "constant" / "pocketPoints", "w") as f:
        f.write(f"{len(params)}\n(\n")
        f.writelines(f"({k} {xi:.12g} {eta:.12g})\n" for k, xi, eta, _ in params)
        f.write(")\n")
    return len(points), max(all_owner) + 1


# ---------- case ----------

def liquid():
    tk = f_to_k(T_F)
    q = lambda key: PropsSI(key, "T", tk, "Q", 0, "R134a")                  # noqa: E731
    return dict(T=tk, rho=q("D"), a=q("A"), cp=q("C"), mu=q("V"), k=q("L"))


def foam(path, body, cls="dictionary"):
    path.parent.mkdir(parents=True, exist_ok=True)
    loc = path.parent.relative_to(CASE).as_posix()
    path.write_text(HEADER.format(cls=cls, loc=loc, obj=path.name) + body)


def write_case(el):
    lq = liquid()
    p_in = (P_INLET_PSIG + ATM_PSI) * PA_PER_PSI
    p_out = (P_OUTLET_PSIG + ATM_PSI) * PA_PER_PSI
    r_spec = lq["a"] ** 2 / lq["T"]                     # perfectFluid: rho = rho0 + p/(R T), so dp/drho = a^2
    rho0 = lq["rho"] - p_in / lq["a"] ** 2
    omega = RPM * 2 * math.pi / 60
    dt = math.radians(STEP_DEG) / omega
    t_turn = 60 / RPM
    foam(CASE / "constant" / "thermophysicalProperties", f"""
thermoType
{{
    type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
    equationOfState perfectFluid; specie specie; energy sensibleInternalEnergy;
}}
mixture
{{
    specie {{ molWeight 102.03; }}
    equationOfState {{ R {r_spec:.8g}; rho0 {rho0:.8g}; }}
    thermodynamics {{ Cp {lq['cp']:.8g}; Hf 0; }}
    transport {{ mu {lq['mu']:.8g}; Pr {lq['mu'] * lq['cp'] / lq['k']:.6g}; }}
}}
""")
    foam(CASE / "constant" / "turbulenceProperties", "simulationType laminar;\n")
    foam(CASE / "constant" / "dynamicMeshDict", f"""
dynamicFvMesh   dynamicMotionSolverFvMesh;
motionSolver    coded;
name            vanePockets;

codeInclude
#{{
    #include "IFstream.H"
#}};

code
#{{
    // Each pocket point is placed by formula: in the rotor's frame its pocket's rotor arc and vane faces stay put
    // and only the ring bore moves; then the whole pocket turns with the rotor. Port points stay still.
    static List<vector> par;
    if (par.empty())
    {{
        IFstream is(mesh().time().constantPath()/"pocketPoints");
        is >> par;
    }}
    const pointField& p0 = points0();
    auto tnew = tmp<pointField>::New(p0);
    pointField& pts = tnew.ref();

    const scalar r = {el.r:.12g}, R = {el.R:.12g}, q = {el.t / 2:.12g};
    const scalar phi0 = {el.phi0:.12g}, pitch = {el.pitch:.12g}, omega = {omega:.12g};
    const scalar turn = -omega*mesh().time().value();     // vane angles fall: counterclockwise from the front
    const scalar cx = {el.c[0]:.12g}, cz = {el.c[1]:.12g};
    // the ring centre in the rotor's frame
    const scalar crx = cx*Foam::cos(-turn) + cz*Foam::sin(-turn);
    const scalar crz = -cx*Foam::sin(-turn) + cz*Foam::cos(-turn);
    const scalar s0 = Foam::sqrt(r*r - q*q);
    const scalar twoPi = constant::mathematical::twoPi;

    forAll(pts, pi)
    {{
        const label k = label(par[pi].x() + 0.5);
        if (par[pi].x() < -0.5) continue;
        const scalar xi = par[pi].y(), eta = par[pi].z();
        const scalar pa = phi0 + k*pitch, pb = pa + pitch;
        const scalar uax = Foam::sin(pa), uaz = Foam::cos(pa), ubx = Foam::sin(pb), ubz = Foam::cos(pb);
        const scalar a1x = s0*uax + q*uaz, a1z = s0*uaz - q*uax;
        const scalar b1x = s0*ubx - q*ubz, b1z = s0*ubz + q*ubx;
        const scalar psiA = Foam::atan2(a1x, a1z);
        scalar dpsi = Foam::atan2(b1x, b1z) - psiA;
        dpsi -= twoPi*std::floor(dpsi/twoPi);
        const scalar psi = psiA + xi*dpsi;
        const scalar inx = r*Foam::sin(psi), inz = r*Foam::cos(psi);
        scalar dx = (1 - xi)*uax + xi*ubx, dz = (1 - xi)*uaz + xi*ubz;
        const scalar dm = Foam::sqrt(dx*dx + dz*dz);
        dx /= dm; dz /= dm;
        const scalar wx = inx - crx, wz = inz - crz;
        const scalar b = dx*wx + dz*wz;
        const scalar s = -b + Foam::sqrt(b*b - (wx*wx + wz*wz - R*R));
        const scalar px = inx + eta*s*dx, pz = inz + eta*s*dz;
        // turn into the fixed frame
        pts[pi].x() = px*Foam::cos(turn) + pz*Foam::sin(turn);
        pts[pi].z() = -px*Foam::sin(turn) + pz*Foam::cos(turn);
    }}
    return tnew;
#}};
""")
    zones = [f"pocket{k}" for k in range(el.z)]
    fo = []
    for p in ("inlet", "outlet", "pocketEnd", "portEnd"):
        fo.append(f"    flow_{p} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 1; log false; writeFields false; regionType patch; name {p}; operation sum; "
                  f"fields (phi); }}")
    for zn in zones:
        fo.append(f"    p_{zn} {{ type volFieldValue; libs (fieldFunctionObjects); writeControl timeStep; "
                  f"writeInterval 1; log false; writeFields false; regionType cellZone; name {zn}; "
                  f"operation volAverage; fields (p); }}")
    settle = (TURNS - 1) * t_turn
    foam(CASE / "system" / "controlDict", f"""
application     rhoPimpleFoam;
startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         {settle:.10g};
deltaT          {dt:.10g};
writeControl    timeStep;
writeInterval   {round(settle / dt)};
purgeWrite      0;
writeFormat     binary;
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
gradSchemes { default Gauss linear; }
divSchemes
{
    default none;
    div(phi,U) Gauss linearUpwind grad(U);
    div(phi,e) Gauss upwind;
    div(phi,K) Gauss linear;
    div(phiv,p) Gauss linear;
    div(meshPhi,p) Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    foam(CASE / "system" / "fvSolution", """
solvers
{
    "rho.*" { solver diagonal; }
    "p|pcorr" { solver GAMG; smoother GaussSeidel; tolerance 1e-6; relTol 0.05; maxIter 200; }
    "(p|pcorr)Final" { solver GAMG; smoother GaussSeidel; tolerance 1e-6; relTol 0.005; maxIter 200; }
    "(U|e)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
    "(U|e)Final" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0; }
}
PIMPLE
{
    momentumPredictor yes;
    nOuterCorrectors 2;
    nCorrectors 2;
    nNonOrthogonalCorrectors 0;
    transonic no;
    correctPhi no;
    moveMeshOuterCorrectors no;
}
""")
    const = '    #includeEtc "caseDicts/setConstraintTypes"\n'
    fields = {
        "p": ("volScalarField", "[1 -1 -2 0 0 0 0]", f"{p_in:.8g}", {
            "wall": "{ type zeroGradient; }",
            "inlet": f"{{ type fixedValue; value uniform {p_in:.8g}; }}",
            "outlet": f"{{ type fixedValue; value uniform {p_out:.8g}; }}",
        }),
        "T": ("volScalarField", "[0 0 0 1 0 0 0]", f"{lq['T']:.8g}", {
            "wall": "{ type zeroGradient; }",
            "inlet": f"{{ type inletOutlet; inletValue uniform {lq['T']:.8g}; value uniform {lq['T']:.8g}; }}",
            "outlet": f"{{ type inletOutlet; inletValue uniform {lq['T']:.8g}; value uniform {lq['T']:.8g}; }}",
        }),
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", "(0 0 0)", {
            "wall": "{ type noSlip; }",
            "rotor": "{ type movingWallVelocity; value uniform (0 0 0); }",
            "vanes": "{ type movingWallVelocity; value uniform (0 0 0); }",
            "inlet": "{ type pressureInletOutletVelocity; value uniform (0 0 0); }",
            "outlet": "{ type pressureInletOutletVelocity; value uniform (0 0 0); }",
        }),
    }
    for name, (cls, dim, val, bcs) in fields.items():
        body = "\n".join(f"    {p} {v}" for p, v in bcs.items())
        foam(CASE / "0" / name,
             f"dimensions {dim};\ninternalField uniform {val};\nboundaryField\n{{\n{const}{body}\n}}\n", cls)
    (CASE / "case.foam").touch()
    return dict(dt=dt, t_turn=t_turn, settle=settle, lq=lq, omega=omega)


def run(cmd, log):
    print(f"  {cmd}", flush=True)
    with open(CASE / f"log.{log}", "w") as f:
        r = subprocess.run(["openfoam", "-c", cmd], cwd=CASE, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        sys.exit(f"{cmd} failed: see {CASE / f'log.{log}'}")


def record(info):
    """Run the last turn, saving the fields every WRITE_EVERY steps."""
    cd = CASE / "system" / "controlDict"
    text = cd.read_text()
    text = text.replace(f"endTime         {info['settle']:.10g};",
                        f"endTime         {TURNS * info['t_turn']:.10g};")
    text = text.replace(f"writeInterval   {round(info['settle'] / info['dt'])};", f"writeInterval   {WRITE_EVERY};")
    cd.write_text(text)


# ---------- results ----------

def series(fo):
    files = sorted((CASE / "postProcessing" / fo).glob("*/*.dat"))
    rows = []
    for fl in files:
        rows += [ln.split() for ln in fl.read_text().splitlines() if ln and not ln.startswith("#")]
    t = np.array([float(r[0]) for r in rows])
    v = np.array([float(r[1]) for r in rows])
    keep = np.unique(t, return_index=True)[1]        # a restart repeats a line
    return t[keep], v[keep]


def report(el, info):
    lq = info["lq"]
    t_turn = info["t_turn"]
    t_in, m_in = series("flow_inlet")
    t_out, m_out = series("flow_outlet")
    last = lambda t: t >= (TURNS - 1) * t_turn - 1e-12                    # noqa: E731
    # both halves of the pump; inflow is negative. Each port's flow at its own density: the liquid is 0.6% denser
    # at 150 psig than at 55 psig (rho0 makes the density at the inlet the saturated liquid's)
    rho_out = lq["rho"] + (P_OUTLET_PSIG - P_INLET_PSIG) * PA_PER_PSI / lq["a"] ** 2
    q_in = -m_in[last(t_in)] * 2 / lq["rho"]
    q_out = m_out[last(t_out)] * 2 / rho_out
    gpm = lambda q: q / GPM_M3S                                           # noqa: E731
    print(f"\nMoving-vane CFD of the pumping element, 2026-12-08 CAD, R-134a liquid at {T_F} F, {RPM} RPM\n")
    tdc = -(el.phi0 + el.pitch / 2)                   # the turn that puts pocket 0's middle at the top
    a_top, a_bottom = el.pocket_area(0, tdc), el.pocket_area(0, tdc + math.pi)
    displaced = 2 * el.half_len * el.z * (a_bottom - a_top) * RPM / 60
    print("| Flow, last turn | GPM |")
    print("|---|---|")
    print(f"| Swept, from the CAD check's displacement formula | {gpm(el.swept):.2f} |")
    print(f"| Displaced by the modelled pockets: 7 × length × (largest − smallest pocket area) per turn | "
          f"{gpm(displaced):.2f} |")
    print(f"| In through the inlet port, mean | {gpm(q_in.mean()):.2f} |")
    print(f"| Out through the outlet port, mean | {gpm(q_out.mean()):.2f} ({q_out.mean() / displaced:.1%} of "
          f"displaced) |")
    print(f"| Out through the outlet port, lowest and highest | {gpm(q_out.min()):.1f} to {gpm(q_out.max()):.1f} |")
    if (CASE / "postProcessing" / "flow_pocketEnd").exists():
        t_a, f_a = series("flow_pocketEnd")
        t_b, f_b = series("flow_portEnd")
        n = min(len(f_a), len(f_b))
        lost = (f_a[:n] + f_b[:n])[last(t_a[:n])]     # what leaves one side of the interfaces but not the other
        print(f"| Lost at the sliding interfaces, mean (the two sides' fluxes don't balance) | "
              f"{gpm(-lost.mean() * 2 / lq['rho']):+.2f} ({-lost.mean() / (-m_in[last(t_in)].mean()):+.1%} of the "
              f"inflow) |")

    # each pocket's pressure, against where its middle is
    print("\n| Pocket pressure, last turn | psig |")
    print("|---|---|")
    angles, pressures, ks = [], [], []
    for k in range(el.z):
        t, p = series(f"p_pocket{k}")
        s = last(t)
        mid = el.phi0 + (k + 0.5) * el.pitch - info["omega"] * t[s]
        angles.append(np.degrees(mid) % 360)
        pressures.append(p[s] / PA_PER_PSI - ATM_PSI)
        ks.append(np.full(s.sum(), k))
    a, p, ks = np.concatenate(angles), np.concatenate(pressures), np.concatenate(ks)
    print(f"| Lowest | {p.min():.1f}, {travel(a[p.argmin()]):.0f}° after the pocket left the top |")
    print(f"| Highest | {p.max():.1f}, {travel(a[p.argmax()]):.0f}° after the pocket left the top |")
    below = p < -ATM_PSI
    print(f"| Turn spent below zero absolute (where real liquid would boil; not modelled, D9) | "
          f"{below.mean() * 360:.1f}° of 360° |")

    # by hand: a pocket squeezed only while it overlaps neither port, as it nears the top
    turns = tdc + np.radians(np.linspace(-6, 6, 2401))
    seal = turns[[el.sealed(0, t) for t in turns]]
    a_in = el.pocket_area(0, seal.max())
    squeeze = lq["rho"] * lq["a"] ** 2 * math.log(a_in / a_top) / PA_PER_PSI
    print("\n| Check by hand | Value |")
    print("|---|---|")
    print(f"| Turn at the top where a pocket overlaps neither port | {np.degrees(seal.max() - seal.min()):.1f}° |")
    print(f"| Pocket area at the top, mid-plane | {a_top / M**2:.4f} in² |")
    print(f"| Rise in a pocket sealed over the first half of that, ρa² ln(V_in/V_top) | {squeeze:.0f} psi |")
    print(f"| Liquid's bulk modulus ρa² (CoolProp, {T_F} F) | {lq['rho'] * lq['a'] ** 2 / PA_PER_PSI:,.0f} psi |")
    return dict(angle=a, p=p, k=ks, t_out=t_out[last(t_out)], q_out=q_out, displaced=displaced)


# ---------- pictures ----------

FIGS = ROOT / "docs" / "figures" / "cfd"
BLUES = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
         "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
INK, INK2, BAND, RULE = "#191919", "#666666", "#f1f1f1", "#c2c2c2"
RING_OD_IN = 2.1875          # the cam ring's outside radius, for the drawing


def travel(angle_deg):
    """Degrees a pocket has gone since top dead centre: the rotor turns counterclockwise, so angles fall."""
    return (360 - np.asarray(angle_deg)) % 360


def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
                         "axes.edgecolor": RULE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.spines.top": False, "axes.spines.right": False})
    return plt


def port_bands(ax, el, y_text):
    for start, width in el.ports:
        s, w = math.degrees(start), math.degrees(width)
        lo, hi = sorted((float(travel(s + w)), float(travel(s))))
        name = "outlet" if 0 < (s + w / 2) % 360 < 180 else "inlet"
        ax.axvspan(lo, hi, color=BAND, zorder=0, lw=0)
        ax.text((lo + hi) / 2, y_text, f"Open to the {name} port", color=INK2, ha="center", va="bottom", fontsize=11)


def plots(el, res, info):
    plt = mpl()
    FIGS.mkdir(parents=True, exist_ok=True)
    # 1. one pocket's pressure as it goes round
    k0 = res["k"] == 0
    x, p = travel(res["angle"][k0]), res["p"][k0]
    order = np.argsort(x)
    fig, ax = plt.subplots(figsize=(10, 5.0), dpi=150)
    top = max(170.0, p.max() + 10)
    port_bands(ax, el, top - 9)
    for level in (P_INLET_PSIG, P_OUTLET_PSIG):
        ax.axhline(level, color=RULE, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.plot(x[order], p[order], color="#2370cd", lw=2, zorder=2)
    i = int(np.argmax(p))
    ax.annotate(f"{p[i]:.0f} psig", (x[i], p[i]), xytext=(8, 4), textcoords="offset points", color=INK,
                fontsize=11)
    ax.set_xlim(0, 360)
    ax.set_ylim(min(0.0, p.min() - 10), top)
    ax.set_xticks(range(0, 361, 45))
    ax.set_xlabel("Turn since the pocket left the top (where the rotor is closest to the ring), degrees")
    ax.set_ylabel("Pressure in the pocket, psig")
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    fig.tight_layout()
    fig.savefig(FIGS / "vane_pocket_pressure.png")
    plt.close(fig)

    # 2. the flow out over a turn
    turned = np.degrees(info["omega"] * (res["t_out"] - res["t_out"][0]))
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=150)
    ax.axhline(res["displaced"] / GPM_M3S, color=RULE, lw=1, ls=(0, (4, 3)))
    ax.text(362, res["displaced"] / GPM_M3S, "displaced", color=INK2, va="center", fontsize=11)
    ax.plot(turned, res["q_out"] / GPM_M3S, color="#2370cd", lw=1.6)
    ax.set_xlim(0, 360)
    ax.set_xticks(range(0, 361, 45))
    ax.set_xlabel("Rotor turn, degrees")
    ax.set_ylabel("Flow out of the pump, GPM")
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    fig.tight_layout()
    fig.savefig(FIGS / "vane_outlet_flow.png")
    plt.close(fig)
    print("\nWrote vane_pocket_pressure.png and vane_outlet_flow.png in docs/figures/cfd/")


def animate(el, info, every=2, fps=25):
    """The simulation itself: pressure on the rotor's mid-plane, frame by frame, with the vanes drawn in place."""
    import matplotlib.colors as mcolors
    import pyvista as pv
    from matplotlib.animation import FuncAnimation, PillowWriter
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Circle, Polygon
    plt = mpl()
    reader = pv.OpenFOAMReader(str(CASE / "case.foam"))
    reader.enable_all_patch_arrays()
    start = (TURNS - 1) * info["t_turn"] - 1e-9
    times = [t for t in reader.time_values if t >= start][::every]
    frames = []
    for t in times:
        reader.set_active_time_value(t)
        mid = reader.read()["boundary"]["midplane"]
        quads = mid.faces.reshape(-1, 5)[:, 1:]
        frames.append((t, mid.points[:, [0, 2]][quads] / M, mid.cell_data["p"] / PA_PER_PSI - ATM_PSI))
    lo, hi = 40.0, 170.0
    cmap = mcolors.LinearSegmentedColormap.from_list("blues", BLUES)
    norm = mcolors.Normalize(lo, hi)
    fig = plt.figure(figsize=(9.6, 8.0), dpi=100)
    ax = fig.add_axes([0.0, 0.06, 0.84, 0.92])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-2.45, 2.45)
    ax.set_ylim(-2.3, 2.3)
    c = el.c / M
    ring = Circle(c, RING_OD_IN, color="#aeb3b9", zorder=0)
    ax.add_patch(ring)
    ax.add_patch(Circle(c, el.R / M, color="white", zorder=0.5))
    liquid = PolyCollection(frames[0][1], array=frames[0][2], cmap=cmap, norm=norm, edgecolors="face",
                            linewidths=0.3, zorder=1)
    ax.add_collection(liquid)
    ax.add_patch(Circle((0, 0), el.r / M, color="#7d848c", zorder=2))
    ax.add_patch(Circle((0, 0), 0.3125, color="#5f666e", zorder=2.5))       # the 0.625 in shaft
    vanes = [ax.add_patch(Polygon(np.zeros((3, 2)), closed=True, color="#4a4f55", zorder=3)) for _ in range(el.z)]
    for s, w in el.ports:                            # the kidney ports, behind in the end plate
        th = np.linspace(s, s + w, 90)
        outline = [el.r * unit(a)[0] for a in th] + [el.ring_radius(a) * unit(a)[0] for a in th[::-1]]
        ax.add_patch(Polygon(np.array(outline) / M, closed=True, fill=False, ls=(0, (4, 3)), lw=1.0,
                             edgecolor=INK, zorder=4))
    ax.text(-2.2, -1.95, "Inlet port\n55 psig", color=INK, fontsize=14, ha="left")
    ax.text(2.2, -1.95, "Outlet port\n150 psig", color=INK, fontsize=14, ha="right")
    slow = len(times) / fps / info["t_turn"]
    fig.text(0.43, 0.025, f"CFD with the vanes moving: pressure at the rotor's mid-plane. {RPM} RPM, shown "
             f"{slow:.0f} times slower.", color=INK2, fontsize=11, ha="center")
    cax = fig.add_axes([0.86, 0.28, 0.025, 0.45])
    bar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, ticks=[55, 100, 150])
    bar.set_label("Liquid pressure, psig", color=INK, fontsize=13)
    bar.ax.tick_params(colors=INK2, labelsize=12, length=0)
    bar.outline.set_visible(False)

    def draw(i):
        t, polys, p = frames[i]
        liquid.set_verts(polys)
        liquid.set_array(p)
        for k, v in enumerate(vanes):
            v.set_xy(el.vane(el.phi0 + k * el.pitch - info["omega"] * t) / M)
        return []

    out = FIGS / "vane_cfd.gif"
    FuncAnimation(fig, draw, frames=len(frames)).save(out, writer=PillowWriter(fps=fps))
    plt.close(fig)
    print(f"Wrote {out.relative_to(ROOT)}: {len(frames)} frames, one turn, {slow:.0f} times slower than real; "
          f"pressure on the mid-plane from {min(f[2].min() for f in frames):.0f} to "
          f"{max(f[2].max() for f in frames):.0f} psig")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--report", action="store_true", help="report from the last run")
    ap.add_argument("--test", action="store_true",
                    help="a trial in tmp/cfd_vanes_test: two turns, no pictures; with --port-min to trim the ports")
    ap.add_argument("--port-min", type=float, default=0.0, help="in: trim the ports' ends narrower than this")
    a = ap.parse_args()
    global CASE, TURNS, PORT_MIN_IN
    PORT_MIN_IN = a.port_min
    if a.test:
        CASE, TURNS = ROOT / "tmp" / "cfd_vanes_test", 2
    print("Reading the CAD...", flush=True)
    parts = load(STEP)
    m = pumping_element(parts)
    ports = porting(parts, m)
    vanes0 = sorted(math.degrees(math.atan2(v.center().X, v.center().Z)) % 360 for v in named(parts, "07 Vane"))
    el = Element(m, ports, vanes0)
    if not a.report:
        if CASE.exists():
            shutil.rmtree(CASE)
        print("Writing the mesh and the case...", flush=True)
        bl = [right_handed(b) for b in blocks(el)]
        n_points, n_cells = write_mesh(bl)
        print(f"  {n_cells} cells, {n_points} points")
        info = write_case(el)
        run("checkMesh", "checkMesh")
        run("rhoPimpleFoam", "rhoPimpleFoam.settle")
        record(info)
        run("rhoPimpleFoam", "rhoPimpleFoam.record")
    else:
        lq = liquid()
        omega = RPM * 2 * math.pi / 60
        info = dict(t_turn=60 / RPM, lq=lq, omega=omega)
    res = report(el, info)
    if not a.test:
        plots(el, res, info)
        animate(el, info)


if __name__ == "__main__":
    main()
