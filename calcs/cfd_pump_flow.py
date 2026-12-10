"""Streamlines through the whole-pump CFD (calcs/cfd_pump.py) at every saved moment, for viewing in ParaView.

ParaView's own stream tracer can't follow the liquid across the pump's sliding interfaces (pockets to slots, slots to
passages): it runs off the mesh there. So the streamlines are traced here, one set per saved time step, with
PyVista's cell-locator interpolation, checked to stay inside the liquid, and seeded in each part of the flow path:

- across the inlet pipe;
- inside the inlet slots, in both end plates;
- inside each vane pocket, wherever it has turned to at that moment;
- just above the outlet slots, in the outlet chamber.

Each set is written to tmp/cfd_pump/flow/ with a ParaView collection file, streamlines.pvd, that
calcs/cfd_pump_view.py loads so the streamlines play in step with the vanes.

Run:
    uv run calcs/cfd_pump_flow.py      # after calcs/cfd_pump.py; a few seconds a time step
"""

import math
from pathlib import Path

import numpy as np
import pyvista as pv

import cfd_pump
import cfd_vanes
from cad_check import named, porting, pumping_element

M = 0.0254
FT = 0.3048
OUT = cfd_pump.CASE / "flow"
RNG = np.random.default_rng(3)


def crescent_points(el, start, width, y, n):
    """Random points in the crescent between the rotor radius and the ring bore, over an arc, at height y (m)."""
    th = start + width * RNG.random(n)
    frac = 0.15 + 0.7 * RNG.random(n)
    r = np.array([el.r + f * (el.ring_radius(t) - el.r) for t, f in zip(th, frac)])
    return np.column_stack([r * np.sin(th), np.full(n, y), r * np.cos(th)])


def seeds(el, t, omega, y_rim):
    half = el.half_len
    face_x = 3.55 * M
    pts = []
    rr = np.sqrt(RNG.random(150)) * 0.7 * M
    tt = 2 * np.pi * RNG.random(150)
    pts.append(np.column_stack([np.full(150, -(face_x + 0.75 * M)), rr * np.sin(tt), rr * np.cos(tt)]))
    for start, width in el.ports:
        outlet = 0 < (start + width / 2) % (2 * math.pi) < math.pi
        for sign in (-1, 1):
            if outlet:      # in the outlet chamber, just above the slot top
                pts.append(crescent_points(el, start, width, sign * (y_rim + 0.04 * M), 50))
            else:           # halfway up the inlet slot
                pts.append(crescent_points(el, start, width, sign * (half + y_rim) / 2, 40))
    turn = -omega * t
    c, s = math.cos(turn), math.sin(turn)
    for k in range(el.z):       # inside each pocket, as it stands at time t
        xi = 0.1 + 0.8 * RNG.random(16)
        eta = 0.2 + 0.6 * RNG.random(16)
        ys = (RNG.random(16) - 0.5) * 1.6 * half
        for x_i, e_i, y_i in zip(xi, eta, ys):
            px, pz = el.pocket_point(k, x_i, e_i, turn)
            pts.append(np.array([[c * px + s * pz, y_i, -s * px + c * pz]]))
    return pv.PolyData(np.vstack(pts))


def main():
    parts = cfd_pump.ports_cfd.load_model()
    m = pumping_element(parts)
    prt = porting(parts, m)
    vanes0 = sorted(math.degrees(math.atan2(v.center().X, v.center().Z)) % 360 for v in named(parts, "07 Vane"))
    el = cfd_vanes.Element(m, prt, vanes0)
    y_rim = cfd_pump.rim_top(parts, m) * M
    omega = cfd_pump.RPM * 2 * math.pi / 60
    reader = pv.OpenFOAMReader(str(cfd_pump.CASE / "case.foam"))
    reader.cell_to_point_creation = True
    times = [t for t in reader.time_values if t > 0]
    OUT.mkdir(exist_ok=True)
    entries = []
    for i, t in enumerate(times):
        reader.set_active_time_value(t)
        mesh = reader.read()["internalMesh"]
        mesh.point_data["speed_ft_s"] = np.linalg.norm(mesh.point_data["U"], axis=1) / FT
        lines = mesh.streamlines_from_source(seeds(el, t, omega, y_rim), vectors="U", integration_direction="forward",
                                             interpolator_type="cell", initial_step_length=0.2, max_steps=4000,
                                             max_length=0.5, terminal_speed=1e-5)
        stray = (mesh.find_containing_cell(lines.points) < 0).mean() if lines.n_points else 0.0
        name = f"streamlines_{i:04d}.vtp"
        lines.save(OUT / name)
        entries.append(f'    <DataSet timestep="{t:.10g}" file="{name}"/>')
        print(f"  t {t:.6f} s: {lines.n_cells} streamlines, {stray:.2%} of points outside the liquid", flush=True)
    (OUT / "streamlines.pvd").write_text(
        '<?xml version="1.0"?>\n<VTKFile type="Collection" version="0.1">\n  <Collection>\n'
        + "\n".join(entries) + "\n  </Collection>\n</VTKFile>\n")
    print(f"Wrote {len(entries)} sets of streamlines to {OUT}")


if __name__ == "__main__":
    main()
