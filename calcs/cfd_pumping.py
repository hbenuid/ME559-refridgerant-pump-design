"""Animation of the pump at work: the rotor and vanes turning, and the liquid carried through it.

Seen from the front cover, cut through the middle of the cam ring, with the rotor turning counterclockwise (Q34) at
3600 RPM, shown 240 times slower. The geometry is the team's 2026-12-08 CAD (D45); the vanes slide in their slots
so their tips stay on the ring, as in cad/models/pump_running.py.

- In the port passages, the liquid follows the streamlines of the CFD (calcs/cfd_ports.py, which must have run;
  its results are read from tmp/cfd_ports/). They run through the passages in 3D, so they are seen projected: dots
  behind the housing or the ring show through them, dimmed.
- In the vane pockets the liquid isn't computed: it is carried round with its pocket, as a positive-displacement
  pump carries it. Dots appear in a pocket as it grows over the inlet port and go as it shrinks over the outlet port,
  in step with its area.
- Colour is pressure. The passages show the CFD's pressure on the cut; each pocket shows the pressure of the port it
  is open to, and a sealed pocket keeps the pressure of the port it last left.

Writes docs/figures/cfd/pumping.gif, a loop of one revolution.

Run:
    uv run calcs/cfd_pumping.py           # about 3 minutes, after calcs/cfd_ports.py
"""

import math

import build123d as bd
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.colors as mcolors  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.patches import PathPatch, Polygon  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402

import cfd_ports as cfd  # noqa: E402
from cad_check import MM, named, one, porting, pumping_element  # noqa: E402
from r134a_properties import P_INLET_PSIG, P_OUTLET_PSIG, PA_PER_PSI  # noqa: E402

FPS = 25
REV_S = 4.0                              # one revolution on screen
FRAMES = int(FPS * REV_S)                # the loop is one revolution
SLOW = REV_S * cfd.RPM / 60              # times slower than real
DOT_CYCLES = 2                           # passage dots move one gap on twice a revolution, so the loop is seamless
PASSAGE_EVERY = 3                        # draw every third streamline
PER_POCKET = 35                          # dots in a full pocket
VIEW = (3.2, 2.25)                       # in: half the width and height shown, round the pumping element
ORANGE = "#f47230"                       # the liquid: one identity colour, not a scale
SIZE = (12.0, 8.4)                       # in, at 100 dpi
RNG = np.random.default_rng(1)


# ---------- geometry ----------

def loops(solid, y=0.0, n=2000):
    """A solid's section at Y = y: one list of closed loops (outer first, then holes) per face, as (X, Z) in inches."""
    face = bd.Face.make_rect(400, 400, plane=bd.Plane(origin=(0, y * MM, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
    cut = solid & face
    out = []
    for f in ([] if cut is None else cut.faces()):
        rings = []
        for w in [f.outer_wire()] + list(f.inner_wires()):
            rings.append(np.array([(p.X, p.Z) for p in (w @ (i / n) for i in range(n))]) / MM)
        out.append(rings)
    return out


def area(pts):
    x, y = pts[:, 0], pts[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def path(rings):
    """A matplotlib path with holes: the outer loop one way round, the holes the other."""
    verts, codes = [], []
    for k, r in enumerate(rings):
        r = r if (area(r) > 0) == (k == 0) else r[::-1]
        verts += list(r) + [r[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r) - 1) + [MPath.CLOSEPOLY]
    return MPath(np.array(verts), codes)


def rotate(rings, deg):
    """Turn loops about the shaft axis, counterclockwise on screen (seen from the front) for positive deg."""
    a = math.radians(deg)
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return [r @ rot.T for r in rings]


def unit(th):
    """Radial and tangential unit vectors at th (degrees from +Z towards +X), as (X, Z)."""
    t = math.radians(th)
    return np.array([math.sin(t), math.cos(t)]), np.array([math.cos(t), -math.sin(t)])


class Element:
    """The pumping element in the plane: rotor radius, ring bore and its centre, vanes, ports."""

    def __init__(self, m, ports):
        a = math.radians(m["ring_centre_angle"])
        self.c = m["e"] * np.array([math.sin(a), math.cos(a)])
        self.R, self.r = m["r_bore"], m["r_rotor"]
        self.t, self.h, self.r_tip = m["t_vane"], m["h_vane"], m["r_tip"]
        self.ports = ports["ports"]                       # (start, end, span) in degrees, at the rotor radius
        self.half = math.degrees(math.asin(self.t / 2 / self.r))

    def face_point(self, th, q, centre, radius):
        """Where the vane face at offset q from the vane's centre line meets a circle."""
        u, n = unit(th)
        d = q * n - centre
        b = u @ d
        s = -b + math.sqrt(b * b - (d @ d - radius**2))
        return s * u + q * n

    def vane(self, th):
        u, n = unit(th)
        reach = self.R - self.r_tip
        uc = u @ self.c
        tip = uc + math.sqrt(reach**2 - self.c @ self.c + uc**2)     # tip centre, on the ring less the tip radius
        q = np.linspace(-self.t / 2, self.t / 2, 21)
        s = tip + np.sqrt(self.r_tip**2 - q**2)
        base = tip + self.r_tip - self.h
        local = [(-self.t / 2, base)] + list(zip(q, s)) + [(self.t / 2, base)]
        return np.array([sv * u + qv * n for qv, sv in local])

    def pocket(self, th_a, th_b, n=60):
        """The pocket between vane a and the next vane b (th_b > th_a, both in degrees from +Z towards +X)."""
        zero = np.zeros(2)
        p1 = self.face_point(th_a, self.t / 2, zero, self.r)
        p2 = self.face_point(th_b, -self.t / 2, zero, self.r)
        p3 = self.face_point(th_b, -self.t / 2, self.c, self.R)
        p4 = self.face_point(th_a, self.t / 2, self.c, self.R)
        ang = lambda p, c: math.degrees(math.atan2(p[0] - c[0], p[1] - c[1]))
        a1, a2 = ang(p1, zero), ang(p2, zero)
        a2 = a1 + (a2 - a1) % 360
        a3, a4 = ang(p3, self.c), ang(p4, self.c)
        a4 = a3 - (a3 - a4) % 360
        inner = [self.r * unit(t)[0] for t in np.linspace(a1, a2, n)]
        outer = [self.c + self.R * unit(t)[0] for t in np.linspace(a3, a4, n)]
        return np.array(inner + outer)

    def open_to(self, th_a, th_b):
        """Which port the pocket between two vanes is open to, at the rotor radius: 'in', 'out' or None."""
        span = np.linspace(th_a + self.half, th_b - self.half, 40) % 360
        for start, _, width in self.ports:
            if np.any((span - start) % 360 <= width):
                return "out" if 0 < (start + width / 2) % 360 < 180 else "in"    # +X is the outlet (Q34)
        return None

    def ring_radius(self, th):
        u, _ = unit(th)
        uc = u @ self.c
        return uc + math.sqrt(uc**2 - self.c @ self.c + self.R**2)


# ---------- the animation ----------

def main():
    print("Reading the CAD and the CFD...", flush=True)
    parts = cfd.load_model()
    m = pumping_element(parts)
    ports = porting(parts, m)
    el = Element(m, ports)
    rho = cfd.liquid()[0]

    housing = loops(one(parts, "01 Housing"))
    static = [r for n in ("04 Cam Ring",) for s in named(parts, n) for r in loops(s)]
    static += [r for n, ss in parts.items() if n.startswith("Hardened ground machine dowel pin") for s in ss
               for r in loops(s)]
    turning = [r for n in ("06 Rotor", "08 Shaft", "15a Rotor Key") for s in named(parts, n) for r in loops(s)]
    vanes0 = sorted(math.degrees(math.atan2(v.center().X, v.center().Z)) % 360 for v in named(parts, "07 Vane"))

    # the CFD: pressure on the cut, and the passage streamlines
    mesh, patches = cfd.flow_field()
    cut = mesh.slice(normal="y", origin=(0, 0.001, 0)).triangulate()
    tri = cut.faces.reshape(-1, 4)[:, 1:]
    xz = cut.points[:, [0, 2]]
    psig = P_INLET_PSIG + cut.cell_data["p"] * rho / PA_PER_PSI
    cfd.DOT_GAP_S = 60 / cfd.RPM / DOT_CYCLES
    paths = [p for s in cfd.seeds(patches, ports) for p in cfd.tracks(cfd.streamlines(mesh, s))][::PASSAGE_EVERY]
    offsets = RNG.random(len(paths))

    def in_liquid(xz_pts):
        """Dots are drawn only where the cut itself is liquid: elsewhere they run inside the metal's depth."""
        q = np.column_stack([xz_pts[:, 0], np.full(len(xz_pts), 0.001), xz_pts[:, 1]])
        return mesh.find_containing_cell(q) >= 0

    # pockets: the area through a turn, and each pocket's own dots (place in the pocket, area at which it appears)
    z = len(vanes0)
    turn = lambda f: -360 * f                         # vane angles fall as the rotor turns counterclockwise
    areas = [abs(area(el.pocket(vanes0[0] + turn(f), vanes0[0] + 360 / z + turn(f)))) for f in np.linspace(0, 1, 361)]
    a_min, a_max = min(areas), max(areas)
    dots = [dict(u=RNG.uniform(0.08, 0.92, PER_POCKET), w=RNG.uniform(0.15, 0.85, PER_POCKET),
                 at=RNG.uniform(a_min / a_max + 0.02, 1.0, PER_POCKET)) for _ in range(z)]

    def vane_angles(frame):
        return [(t + turn(frame / FRAMES)) for t in vanes0]

    def pocket_pairs(frame):
        th = vane_angles(frame)
        return [(th[i], th[(i + 1) % z] + (360 if i == z - 1 else 0)) for i in range(z)]

    # a sealed pocket keeps the pressure of the port it last left: run one turn first to know it at the start
    state = ["in"] * z
    for frame in list(range(FRAMES)) * 2:
        for i, (a, b) in enumerate(pocket_pairs(frame)):
            state[i] = el.open_to(a, b) or state[i]
    states = []
    for frame in range(FRAMES):
        for i, (a, b) in enumerate(pocket_pairs(frame)):
            state[i] = el.open_to(a, b) or state[i]
        states.append(list(state))

    # ---------- drawing ----------
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]
    cmap = mcolors.LinearSegmentedColormap.from_list("blues", cfd.BLUES)
    norm = mcolors.Normalize(P_INLET_PSIG, P_OUTLET_PSIG)
    fig = plt.figure(figsize=SIZE, dpi=100)
    ax = fig.add_axes([0.02, 0.07, 0.84, 0.91])
    ax.set_aspect("equal")
    ax.set_xlim(-VIEW[0], VIEW[0])
    ax.set_ylim(-VIEW[1], VIEW[1])
    ax.axis("off")

    ax.add_collection(PolyCollection(xz[tri], array=psig, cmap=cmap, norm=norm, edgecolors="face",
                                     linewidths=0.8, zorder=1))
    passage = ax.scatter([], [], s=14, color=ORANGE, linewidths=0, zorder=2)
    for rings in housing:
        ax.add_patch(PathPatch(path(rings), facecolor=cfd.GREYS["01 Housing"], edgecolor="#9a9ea4", lw=0.6,
                               alpha=0.8, zorder=3))
    for rings in static:
        ax.add_patch(PathPatch(path(rings), facecolor=cfd.GREYS["04 Cam Ring"], edgecolor="#6b7280", lw=0.6,
                               alpha=0.8, zorder=3))
    ax.add_patch(plt.Circle((0, 0), el.r, color="#e7e7e7", zorder=3.5))     # liquid under the vanes, in the slots
    pockets = [ax.add_patch(Polygon(np.zeros((3, 2)), closed=True, lw=0, zorder=4)) for _ in range(z)]
    carried = ax.scatter([], [], s=14, color=ORANGE, linewidths=0, zorder=5)
    rotor = [ax.add_patch(PathPatch(path([np.zeros((3, 2))]), facecolor=cfd.GREYS["06 Rotor"], edgecolor="#4a4f55",
                                    lw=0.6, zorder=6)) for _ in turning]
    vanes = [ax.add_patch(Polygon(np.zeros((3, 2)), closed=True, facecolor=cfd.GREYS["07 Vane"],
                                  edgecolor="#3a3f45", lw=0.6, zorder=6.5)) for _ in range(z)]
    for start, _, width in el.ports:                 # the kidney ports, in the end plates in front and behind
        th = np.linspace(start, start + width, 80)
        outline = [el.r * unit(t)[0] for t in th] + [el.ring_radius(t) * unit(t)[0] for t in th[::-1]]
        ax.add_patch(Polygon(np.array(outline), closed=True, fill=False, ls=(0, (4, 3)), lw=1.0,
                             edgecolor=cfd.INK2, zorder=7))

    text = dict(color=cfd.INK, fontsize=15, ha="center", va="center", zorder=8)
    ax.text(-2.75, -0.95, "Inlet\n55 psig", **text)
    ax.text(2.75, -0.95, "Outlet\n150 psig", **text)
    ax.annotate("Kidney port, in the end plates", xy=el.ring_radius(300) * unit(300)[0] - [0.02, 0.0],
                xytext=(-2.0, 2.05), arrowprops=dict(arrowstyle="-", color=cfd.INK2, lw=1.2), **text)
    fig.text(0.44, 0.035, f"Rotor at {cfd.RPM} RPM, shown {SLOW:.0f} times slower. In the passages the liquid follows "
             "the CFD; in the vane pockets it moves with the pocket.", color=cfd.INK2, fontsize=11, ha="center")
    cax = fig.add_axes([0.885, 0.3, 0.022, 0.45])
    bar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, ticks=[55, 100, 150])
    bar.set_label("Liquid pressure, psig", color=cfd.INK, fontsize=13)
    bar.ax.tick_params(colors=cfd.INK2, labelsize=12, length=0)
    bar.outline.set_visible(False)

    def draw(frame):
        deg = 360 * frame / FRAMES                    # counterclockwise on screen
        for patch, rings in zip(rotor, turning):
            patch.set_path(path(rotate(rings, deg)))
        for patch, th in zip(vanes, vane_angles(frame)):
            patch.set_xy(el.vane(th))
        pts, alpha = [], []
        for i, (a, b) in enumerate(pocket_pairs(frame)):
            poly = el.pocket(a, b)
            pockets[i].set_xy(poly)
            pockets[i].set_facecolor(cmap(norm(P_INLET_PSIG if states[frame][i] == "in" else P_OUTLET_PSIG)))
            f = abs(area(poly)) / a_max
            d = dots[i]
            phi = a + el.half + d["u"] * (b - a - 2 * el.half)
            rad = np.array([el.r + w * (el.ring_radius(p) - el.r) for p, w in zip(phi, d["w"])])
            t = np.radians(phi)
            pts.append(np.column_stack([rad * np.sin(t), rad * np.cos(t)]))
            alpha.append(np.clip((f - d["at"]) / 0.04, 0, 1))
        carried.set_offsets(np.vstack(pts))
        carried.set_alpha(None)
        carried.set_facecolors([(*mcolors.to_rgb(ORANGE), a) for a in np.concatenate(alpha)])
        xyz, _ = cfd.dots(paths, (frame / FRAMES * DOT_CYCLES) % 1, offsets)
        flat = xyz[:, [0, 2]]
        near = (np.abs(flat[:, 0]) < VIEW[0] + 0.2) & (np.abs(flat[:, 1]) < VIEW[1] + 0.2)
        flat = flat[near]
        passage.set_offsets(flat[in_liquid(flat)])
        return []

    out = cfd.FIGS / "pumping.gif"
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"Drawing {FRAMES} frames...", flush=True)
    FuncAnimation(fig, draw, frames=FRAMES).save(out, writer=PillowWriter(fps=FPS))
    print(f"Wrote {out.relative_to(cfd.ROOT)}: one revolution in {REV_S:.0f} s, {SLOW:.0f} times slower than real; "
          f"pocket area {a_min:.4f} to {a_max:.4f} in²")


if __name__ == "__main__":
    main()
