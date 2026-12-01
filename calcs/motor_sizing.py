"""Motor sizing: the shaft power the pump needs, and how a 2 hp, 2-pole motor carries it.

Runs the Level 1 vane-pocket model (calcs/vane_pocket_model.py) at the team's CAD size of 2026-11-19 and at the two
smallest sizes that pass 85% volumetric efficiency at a 0.0005 in side gap (D34), over both under-vane feeds, the
three vane materials, and 150 °F and -20 °F. It then sets the heaviest case against the motor of D35: 2 hp, 2-pole,
3-phase, TEFC, NEMA 56C face.

The catalog speeds are typed in from distributor listings read on 2026-12-01 (docs/references.md); check them against
the makers' data sheets. Speed at part load is estimated by taking slip as proportional to load, which is roughly
true for an induction motor between no load and full load.

The model leaves out bushing friction, eddy-current loss in a metal containment can, and start-up, so the motor needs
margin above these figures.

    uv run calcs/motor_sizing.py
"""
import vane_pocket_model as vpm

SIZES = [  # name, eccentricity (in), rotor length (in), vanes
    ("Team CAD, 2026-11-19", 0.070, 0.579, 7),
    ("Smallest passing, outlet feed", 0.04, 0.5, 8),
    ("Smallest tried, switching feed", 0.015, 0.5, 8),
]
MOTOR_HP = (1.5, 2.0)
CHOSEN_HP = 2.0
SYNC_RPM = 3600
MOTORS = {  # rated full-load speed (RPM) at 60 Hz
    "WEG 00236ET3E56C-S": 3520,
    "Baldor VEM3555": 3490,
}
HP_RPM_TO_INLBF = 63025


def run(e, L, z):
    rows = []
    for feed in vpm.FEEDS:
        cases = vpm.cases_for(L_in=(L,))
        r = vpm.simulate(vpm.Geometry(e, z, feed), cases)
        for i in range(len(cases["t_f"])):
            rows.append(dict(feed=feed, vane=cases["material"][i], t_f=cases["t_f"][i],
                             hp=r["p_shaft"][i] / vpm.W_PER_HP, gpm=vpm.gpm(r["q_del"][i]),
                             t_peak=r["t_max"][i] / vpm.NM_PER_INLBF))
    return rows


def main():
    results = {name: run(e, L, z) for name, e, L, z in SIZES}

    print("### Shaft power by pump size\n")
    print("Side gap 0.0005 in; both under-vane feeds, three vane materials, 150 °F and -20 °F.\n")
    print("| Size | e × L (in), vanes | Delivered (GPM) | Shaft power, lightest to heaviest case (hp) "
          "| Heaviest case | " + " | ".join(f"Load on {hp:g} hp" for hp in MOTOR_HP)
          + " | Highest peak torque (in·lbf) |")
    print("|---|---|---|---|---|" + "---|" * len(MOTOR_HP) + "---|")
    for name, e, L, z in SIZES:
        rows = results[name]
        lo, hi = min(rows, key=lambda r: r["hp"]), max(rows, key=lambda r: r["hp"])
        q_lo, q_hi = min(r["gpm"] for r in rows), max(r["gpm"] for r in rows)
        loads = " | ".join(f"{lo['hp'] / hp * 100:.0f}–{hi['hp'] / hp * 100:.0f}%" for hp in MOTOR_HP)
        print(f"| {name} | {e} × {L}, {z} | {q_lo:.1f}–{q_hi:.1f} | {lo['hp']:.2f}–{hi['hp']:.2f} "
              f"| {vpm.FEEDS[hi['feed']].lower()}, {hi['vane'].lower()}, {hi['t_f']:.0f} °F | {loads} "
              f"| {max(r['t_peak'] for r in rows):.1f} |")
    print()

    worst = max(r["hp"] for r in results[SIZES[0][0]])
    load = worst / CHOSEN_HP
    print(f"### Catalog motors at the team CAD's heaviest case ({worst:.2f} hp, {load * 100:.0f}% of {CHOSEN_HP:g} hp)\n")
    print("| Motor | Rated speed (RPM) | Full-load torque (in·lbf) | Speed at this load, estimated (RPM) "
          "| Swept flow below the 3600 RPM figure |")
    print("|---|---|---|---|---|")
    for model, rpm in MOTORS.items():
        n = SYNC_RPM - (SYNC_RPM - rpm) * load
        print(f"| {model} | {rpm} | {CHOSEN_HP * HP_RPM_TO_INLBF / rpm:.1f} | {n:.0f} | {(1 - n / SYNC_RPM) * 100:.1f}% |")
    print()


if __name__ == "__main__":
    main()
