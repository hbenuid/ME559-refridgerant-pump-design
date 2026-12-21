"""Swept volume of the pump as handed in, counted pocket by pocket and vane by vane from its CAD.

calcs/displacement.py gives 0.754 in³/rev for the CAD's size (D45). Its formula, V = 2eL(πD_c − zt), takes the vanes'
own volume off the delivery: it assumes the spaces under the vanes give back nothing. Whether they do depends on where
each under-vane space is connected as its vane slides in and out. In the CAD each end plate's groove is split into a
230° arc, joined by a notch to the +X port, and a 110° arc, joined to the −X port (docs/functional-design.md, CAD check,
point 23). The −X port is the inlet (R3-00, note 7; Q34), so the rotor turns from the top through −X: angles fall.

This script counts what goes in and out of each port over one turn, from the CAD's measured sizes (calcs/cad_check.py):
- Each pocket lies between two vane centrelines, φ and φ + 2π/z. Its volume is the ring width b times the area between
  rotor and ring, ½∫(ρ² − R²)dψ, less half of each vane's protruding part, t/2 × (ρ − R) for each vane, over the vane's
  length. ρ(ψ) is the ring's distance from the rotor centre: e cos(ψ − α) + √(R_c² − e² sin²(ψ − α)), with the ring
  centre at angle α. The vane tips are taken on the ring.
- A pocket draws from or delivers to a port while the opening between its vanes' faces overlaps that port's arc at the
  rotor's rim; between ports it is sealed.
- The space under each vane changes by t × its length × the change in its protrusion. It exchanges with the port its
  slot-root hole sits over: the +X port on the 230° arc, the −X port on the 110° arc, and nothing in the 10° breaks.

It prints three cases: the under-vane spaces always on the outlet (the vanes give back nothing, as displacement.py
assumes), switching at the dead centres (on the inlet while the vane slides out, the outlet while it slides in), and
the CAD's own groove arcs.

Checks: the vane-pocket model (calcs/vane_pocket_model.py) counts pockets its own way; set to its assumptions, this
script must give its swept volume for both feeds (verification). The two feeds must differ by exactly z t L × 2e, the
vanes' full stroke. With the vanes giving nothing back, the pockets alone should match the 11.47 GPM the moving-vane
CFD displaced (validation, docs/functional-design.md).

Prints Markdown tables quoted in docs/functional-design.md (swept volume). Takes about 15 s (it reads the CAD).

    uv run calcs/swept_volume.py
"""
import math

import numpy as np

import vane_pocket_model as vpm
from cad_check import STEP, load, porting, pumping_element
from displacement import IN3_PER_GAL, SPEED_RPM, single_lobe_in3

STEPS = 36_000                   # rotor positions per turn
SLIP_RPM = 3450                  # a 2-pole induction motor under load (Q4)
CFD_DISPLACED_GPM = 11.47        # pockets only, moving-vane CFD of the 2026-12-08 CAD (docs/functional-design.md)


def in_arc(a, arc):
    """Whether angle a (degrees) lies within arc (start, end, span), which runs from start the way angles grow."""
    return (a - arc[0]) % 360 <= arc[2]


def overlaps(a0, a1, arc):
    """Whether the span from a0 to a1 (degrees, a1 a little beyond a0) overlaps arc."""
    width = (a1 - a0) % 360
    return in_arc(a0, arc) or in_arc(a1, arc) or (arc[0] - a0) % 360 <= width


class Pump:
    """The pumping element's sizes, in inches and radians; angles from the top (+Z) towards +X."""

    def __init__(self, R, Rc, e, alpha, z, t, b, L_vane):
        self.R, self.Rc, self.e, self.alpha, self.z, self.t, self.b, self.L = R, Rc, e, alpha, z, t, b, L_vane
        self.delta = 2 * math.pi / z
        grid = np.linspace(0, 2 * math.pi, 200_001)
        f = (self.rho(grid) ** 2 - R**2) / 2
        self._grid = grid
        self._cum = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(grid))])
        self._turn = self._cum[-1]

    def rho(self, psi):
        d = psi - self.alpha
        return self.e * np.cos(d) + np.sqrt(self.Rc**2 - (self.e * np.sin(d)) ** 2)

    def sector(self, a, b):
        """½∫(ρ² − R²)dψ from a to b (b > a, within a turn of it)."""
        def F(x):
            turns, rest = np.divmod(x, 2 * math.pi)
            return turns * self._turn + np.interp(rest, self._grid, self._cum)
        return F(b) - F(a)

    def pocket_volume(self, phi):
        """Volume of the pocket between the vane at phi and the next one up, in³."""
        h0, h1 = self.rho(phi) - self.R, self.rho(phi + self.delta) - self.R
        return self.b * self.sector(phi, phi + self.delta) - self.L * self.t / 2 * (h0 + h1)

    def under_vane(self, phi):
        """Volume under the vane at phi, less a constant, in³: it grows as the vane slides out."""
        return self.L * self.t * (self.rho(phi) - self.R)


def turn(pump, pocket_port, vane_port, rotation=-1):
    """Volume per turn into and out of each port: {port: (drawn in, delivered)}, in³, for the pockets and for the
    under-vane spaces, and the volume change while sealed. pocket_port(a0, a1) and vane_port(a) name the port at an
    opening (degrees) or a vane angle, or None if sealed. The rotor turns the way `rotation` says (−1: angles fall)."""
    theta = np.linspace(0, 2 * math.pi, STEPS + 1)
    k = np.arange(pump.z)
    tally = {"pockets": {}, "vanes": {}}
    half_vane = math.degrees(pump.t / 2 / pump.R)
    for i in range(STEPS):
        a, b = theta[i], theta[i + 1]
        mid = (a + b) / 2
        phi0 = rotation * a + k * pump.delta
        phi1 = rotation * b + k * pump.delta
        phim = np.degrees(rotation * mid + k * pump.delta) % 360
        dv = pump.pocket_volume(phi1) - pump.pocket_volume(phi0)
        du = pump.under_vane(phi1) - pump.under_vane(phi0)
        for j in k:
            port = pocket_port(phim[j] + half_vane, phim[j] + math.degrees(pump.delta) - half_vane)
            drawn, out = tally["pockets"].get(port, (0.0, 0.0))
            tally["pockets"][port] = (drawn + max(dv[j], 0), out + max(-dv[j], 0))
            port = vane_port(phim[j])
            drawn, out = tally["vanes"].get(port, (0.0, 0.0))
            tally["vanes"][port] = (drawn + max(du[j], 0), out + max(-du[j], 0))
    return tally


def delivered(tally, outlet, inlet):
    """Net volume per turn through the outlet and through the inlet, and the net change while sealed."""
    net = {}
    for part in tally.values():
        for port, (drawn, out) in part.items():
            net[port] = net.get(port, 0.0) + out - drawn
    return net.get(outlet, 0.0), -net.get(inlet, 0.0), net.get(None, 0.0)


def gpm(v, rpm=SPEED_RPM):
    return v * rpm / IN3_PER_GAL


def verification():
    """This script set to the vane-pocket model's assumptions must give the model's swept volume, for both feeds."""
    print("### Verification against the vane-pocket model\n")
    print("Set to the model's assumptions (ring touching the rotor at the top, vanes 0.10 in thick, switching at the "
          "dead centres), per inch of length.\n")
    print("| e, in | Vanes | Feed | Vane-pocket model, in³/rev | This script, in³/rev | Off |")
    print("|---|---|---|---|---|---|")
    worst = 0.0
    for e, z in ((0.05, 8), (0.07, 7)):
        R = vpm.displacement.ROTOR_DIA_IN / 2
        pump = Pump(R, R + e, e, math.pi, z, vpm.VANE_T_IN, 1.0, 1.0)
        # The model's ideal ports: a pocket switches as its centre crosses a dead centre
        dead = lambda a0, a1: "inlet" if (a0 + ((a1 - a0) % 360) / 2) % 360 > 180 else "outlet"
        for feed in vpm.FEEDS:
            g = vpm.Geometry(e, z, feed)
            model = g.displacement_per_rev() / vpm.M_PER_IN**2
            vane = (lambda a: "outlet") if feed == "outlet" else (lambda a: "inlet" if a % 360 > 180 else "outlet")
            mine = delivered(turn(pump, dead, vane), "outlet", "inlet")[0]
            worst = max(worst, abs(mine / model - 1))
            print(f"| {e:.3f} | {z} | {vpm.FEEDS[feed].lower()} | {model:.5f} | {mine:.5f} | "
                  f"{abs(mine / model - 1) * 100:.3f}% |")
    assert worst < 1e-3, "this script and the vane-pocket model disagree"
    return worst


def main():
    parts = load(STEP)
    m = pumping_element(parts)
    po = porting(parts, m)
    pump = Pump(m["r_rotor"], m["r_bore"], m["e"], math.radians(m["ring_centre_angle"]), m["z"], m["t_vane"],
                m["ring_t"], m["L_vane"])
    ports = {("inlet" if (arc[0] + arc[2] / 2) % 360 > 180 else "outlet"): arc for arc in po["ports"]}
    grooves = {("inlet" if (arc[0] + arc[2] / 2) % 360 > 180 else "outlet"): arc for arc in po["groove_arcs"]}
    assert set(ports) == set(grooves) == {"inlet", "outlet"}, (po["ports"], po["groove_arcs"])

    # The rotor turns so that the pockets over the inlet (−X) grow
    mid_in = math.radians(ports["inlet"][0] + ports["inlet"][2] / 2)
    rotation = -1
    grow = pump.pocket_volume(rotation * 0.01 + mid_in - pump.delta / 2) - pump.pocket_volume(mid_in - pump.delta / 2)
    assert grow > 0, "pockets don't grow over the inlet with angles falling"

    def cad_ports(a0, a1):
        on = [p for p, arc in ports.items() if overlaps(a0, a1, arc)]
        assert len(on) < 2, "a pocket open to both ports"
        return on[0] if on else None

    def cad_grooves(a):
        on = [p for p, arc in grooves.items() if in_arc(a, arc)]
        return on[0] if on else None

    def dead_centres(a):
        return "inlet" if a % 360 > 180 else "outlet"    # sliding out over −X, in over +X

    cases = [
        ("Under-vane spaces always on the outlet: the vanes give nothing back", lambda a: "outlet"),
        ("Under-vane spaces switching at the dead centres", dead_centres),
        ("The CAD's grooves: 230° arc on the outlet, 110° arc on the inlet", cad_grooves),
    ]
    formula = single_lobe_in3(m["e"], m["L_rotor"], z=m["z"], t=m["t_vane"])
    team = 4 * m["z"] * m["ring_t"] * m["r_bore"] * m["e"] * math.sin(math.pi / m["z"])
    stroke = m["z"] * m["t_vane"] * m["L_vane"] * 2 * m["e"]

    print(f"## Swept volume: {STEP.name}\n")
    print(f"Rotor Ø{2 * m['r_rotor']:.4f}, ring bore Ø{2 * m['r_bore']:.4f} offset {m['e']:.4f} towards "
          f"{m['ring_centre_angle']:.0f}°, ring {m['ring_t']:.4f} wide, {m['z']} vanes {m['t_vane']:.4f} thick and "
          f"{m['L_vane']:.4f} long. Ports: inlet {ports['inlet'][0]:.0f}° to {(ports['inlet'][0] + ports['inlet'][2]) % 360:.0f}°, "
          f"outlet {ports['outlet'][0]:.0f}° to {(ports['outlet'][0] + ports['outlet'][2]) % 360:.0f}°. Grooves: inlet "
          f"{grooves['inlet'][0]:.0f}° to {(grooves['inlet'][0] + grooves['inlet'][2]) % 360:.0f}°, outlet "
          f"{grooves['outlet'][0]:.0f}° to {(grooves['outlet'][0] + grooves['outlet'][2]) % 360:.0f}°. Lengths in inches.\n")
    print("| Case | Delivered, in³/rev | Drawn in, in³/rev | Change while sealed, in³/rev | GPM at 3600 RPM, "
          "delivered (drawn in) | GPM at 3450 RPM, delivered |")
    print("|---|---|---|---|---|---|")
    results = {}
    for name, vane_port in cases:
        out, into, sealed = delivered(turn(pump, cad_ports, vane_port, rotation), "outlet", "inlet")
        results[name] = out
        print(f"| {name} | {out:.4f} | {into:.4f} | {sealed + 0:+.4f} | {gpm(out):.2f} ({gpm(into):.2f}) | "
              f"{gpm(out, SLIP_RPM):.2f} |")

    nothing, switching, cad = (results[c[0]] for c in cases)
    print("\n### Against the formulas\n")
    print("| Figure | in³/rev | GPM at 3600 RPM | Against this script's count |")
    print("|---|---|---|---|")
    print(f"| displacement.py, V = 2eL(πD_c − zt) on the rotor's length (D45) | {formula:.4f} | {gpm(formula):.2f} | "
          f"{round((formula / cad - 1) * 100, 1) + 0:+.1f}% |")
    print(f"| The team's V = 4zbR_c e sin(π/z), no vane term (Vane_calculations.pdf) | {team:.4f} | {gpm(team):.2f} | "
          f"{round((team / cad - 1) * 100, 1) + 0:+.1f}% |")
    print(f"| This script, the CAD's grooves | {cad:.4f} | {gpm(cad):.2f} | — |")
    print(f"\nThe 85% pass mark of D34 on this count: {gpm(0.85 * cad):.2f} GPM delivered at 3600 RPM "
          f"({gpm(0.85 * formula):.2f} on displacement.py's).")

    print("\n### Checks\n")
    worst = None
    print("| Check | Expected | Got | Off |")
    print("|---|---|---|---|")
    print(f"| Switching less outlet feed = the vanes' full stroke, z t L × 2e | {stroke:.5f} in³ | "
          f"{switching - nothing:.5f} in³ | {abs((switching - nothing) / stroke - 1) * 100:.3f}% |")
    print(f"| Vanes giving nothing back, against the moving-vane CFD's pockets (2026-12-08 CAD, same sizes) | "
          f"{CFD_DISPLACED_GPM:.2f} GPM | {gpm(nothing):.2f} GPM | {abs(gpm(nothing) / CFD_DISPLACED_GPM - 1) * 100:.1f}% |")
    assert abs((switching - nothing) / stroke - 1) < 2e-3, "the feeds don't differ by the vanes' stroke"
    print()
    worst = verification()
    print(f"\nLargest difference from the vane-pocket model: {worst * 100:.3f}%.")


if __name__ == "__main__":
    main()
