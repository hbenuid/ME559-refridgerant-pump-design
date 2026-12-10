"""Tolerance stacks S1-S8: the team's workbook, reproduced, then checked against the locked CAD.

Reads the team's tolerance workbook (notes/tolerance-analysis-2026-11-30.xlsx), one sheet per stack, and works each
stack out again three ways, as in the ME559 Tolerance Analysis lecture:

    worst case   gap = mean ± sum of |sensitivity| x half-range
    RSS          gap = mean ± sqrt(sum of (sensitivity x half-range)^2)
    Monte Carlo  200,000 random assemblies, seed 559

Each contributor is first turned into a mid-limit ± half-range (0.1252 +0.0003/-0 becomes 0.12535 ± 0.00015), and its
mean contribution is direction x sensitivity x mid-limit. A sensitivity of 0.5 is a diameter acting as a radius.

The Monte Carlo follows the workbook's Method sheet:

- a size is normal about its mid-limit with sigma = half-range / 3, clipped to its limits;
- a position or runout zone is a 2-D vector, normal in each direction with sigma = zone radius / 3, clipped to the
  zone;
- a clearance (dowel or screw float) is a 2-D vector anywhere inside its clearance circle at its largest.

The 1-D stacks add their sizes. S3 and S8 take the length of the vector sum (the offset between two centres) off the
sizes; in S3 the sum starts from the basic eccentricity. S6 takes off only the radial part of the sum at the pin,
since the cartridge turns freely until the pin engages. The workbook's own results (formula values and the Monte
Carlo values pasted from the team's script) are read too, and the script stops if its worst case or RSS differ.

Then, where the team's CAD of 2026-12-08 (locked, D45) differs from the workbook:

- S3: the rear end plate's ring-dowel holes are clearance holes too (Ø0.1881, cad_check.py), a float the workbook
  leaves out. It enters like the front plate's, at half.
- S6: the rear end plate's pin hole is drawn Ø0.1873, the housing's press-fit size, not the workbook's Ø0.1950
  clearance hole. The pin is then pressed into the plate too, so the hole has to line up with the pin within the
  cartridge's float in the housing bore: the margin is that float less the radial misalignment.
- S8: the containment can has no register; its six 1/4-20 screws in Ø0.281 holes (cad_check.py) let it float.

plus the workbook's own check of the slot limits it replaced (S4), and the shift of S1-S4 from the 68 °F build to
-20 °F and 150 °F from the parts' expansion.

Prints Markdown tables quoted in docs/manufacturing.md (tolerance analysis). Takes a few seconds.

    uv run calcs/tolerance_stacks.py [workbook.xlsx]
"""
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import openpyxl

WORKBOOK = Path(__file__).resolve().parent.parent / "notes" / "tolerance-analysis-2026-11-30.xlsx"
N, SEED = 200_000, 559
PPM_CHECK = 2_700            # the workbook's rule: PASS at 0 ppm, CHECK below 2,700 ppm (3 sigma), FAIL above

# How the Monte Carlo treats each row of the 2-D stacks; any row not named is a size.
MC_KIND = {
    "3 TDC gap": {"b": "basic", "d": "zone", "e": "float", "f": "float", "g": "zone", "h": "zone", "i": "zone",
                  "j": "zone"},
    "6 Pin fit": {"e": "zone", "f": "zone", "g": "zone"},
    "8 Coupling gap": {"b": "float", "c": "zone", "d": "zone", "e": "float", "f": "zone"},
}
MODE = {"3 TDC gap": "offset", "6 Pin fit": "radial", "8 Coupling gap": "offset"}     # the rest add in a line

# From the 2026-12-08 CAD (calcs/cad_check.py, docs/functional-design.md#cad-check)
CAN_HOLE_DIA, CAN_SCREW_DIA = 0.281, 0.250      # can flange holes, 1/4-20 screws
CAN_GAP_INSIDE = (2.440 - 2.300) / 2            # can ID less inner magnet hub OD, on the radius
BUSHING_SLEEVE_IN = 0.875                       # bushing from its flange seat to the plate's sealing face

# Expansion, µstrain/°F. Gray iron and 4140 as in the workbook's S1 note; carbon-graphite about 2-3 (materials.md,
# a class value, not the supplier's grade: check).
ALPHA = {"gray iron": 6.0, "4140": 6.8, "carbon": (2.0, 3.0)}
T_BUILD, T_RANGE = 68, (-20, 150)               # °F
T_COLD = f"−{-T_RANGE[0]}"                       # printed with a minus sign

# Anti-rotation pin load (workbook S6 note 2): reaction torque over the pin radius, sheared across one 3/16 pin.
PIN_RADIUS, PIN_DIA = 1.30, 0.1875
TORQUES = {"workbook's reaction torque": 25, "coupling slip torque, direct on line (team's spec)": 90}  # in·lbf


@dataclass
class Row:
    letter: str
    name: str
    part: str
    kind: str          # the workbook's type: Size, Basic, Geometric, Clearance, Purchased
    nominal: float
    upper: float
    lower: float
    direction: int
    sensitivity: float
    mc: str = "size"
    callout: str = ""  # the drawing callout, as the team wrote it

    @property
    def mid(self):
        return self.nominal + (self.upper + self.lower) / 2

    @property
    def half(self):
        return (self.upper - self.lower) / 2


@dataclass
class Stack:
    sheet: str
    title: str
    req_min: float | None
    req_max: float | None
    rows: list
    mode: str = "line"

    @property
    def tag(self):
        return "S" + self.sheet.split()[0]


# ---------- reading the workbook ----------

def read(path):
    """The stacks, and the workbook's own results for each: formula values and the pasted Monte Carlo values."""
    wb = openpyxl.load_workbook(path, data_only=True)
    stacks, theirs = [], {}
    for ws in wb.worksheets:
        if not ws.title[0].isdigit():
            continue
        rows, r = [], 7
        while ws[f"A{r}"].value and len(str(ws[f"A{r}"].value)) == 1:
            v = lambda col: ws[f"{col}{r}"].value
            rows.append(Row(v("A"), v("B"), v("C"), v("D"), v("F"), v("G"), v("H"), v("K"), v("L"),
                            MC_KIND.get(ws.title, {}).get(v("A"), "size"), v("E")))
            r += 1
        stacks.append(Stack(ws.title, ws["A1"].value.split("·", 1)[1].strip(), ws["F3"].value, ws["I3"].value, rows,
                            MODE.get(ws.title, "line")))
        labels = {str(ws[f"A{i}"].value).split("  ")[0].strip(): ws[f"F{i}"].value for i in range(r, ws.max_row + 1)}
        theirs[ws.title] = {key: labels[label] for key, label in [
            ("mean", "Mean gap"), ("wc_min", "Worst-case minimum"), ("wc_max", "Worst-case maximum"),
            ("rss_min", "RSS minimum"), ("rss_max", "RSS maximum"), ("mc_mean", "MC mean"),
            ("mc_sd", "MC standard deviation σ"), ("ppm", "Out of spec, parts per million")]}
    return stacks, theirs


# ---------- the three methods ----------

def linear(stack):
    mean = sum(r.direction * r.sensitivity * r.mid for r in stack.rows)
    wc = sum(abs(r.sensitivity) * r.half for r in stack.rows)
    terms = [(r.sensitivity * r.half) ** 2 for r in stack.rows]
    rss = math.sqrt(sum(terms))
    top = max(range(len(terms)), key=terms.__getitem__)
    share = terms[top] / sum(terms) if sum(terms) else 0
    return {"mean": mean, "wc": wc, "rss": rss, "wc_min": mean - wc, "wc_max": mean + wc,
            "rss_min": mean - rss, "rss_max": mean + rss, "top": stack.rows[top].name, "share": share}


def monte_carlo(stack, n=N, seed=SEED):
    rng = np.random.default_rng(seed)
    total = np.zeros(n)
    offset = np.zeros((n, 2))
    for r in stack.rows:
        if r.mc == "size":
            x = np.full(n, r.mid) if r.half == 0 else np.clip(rng.normal(r.mid, r.half / 3, n), r.mid - r.half,
                                                              r.mid + r.half)
            total += r.direction * r.sensitivity * x
        elif r.mc == "basic":
            offset[:, 1] += r.sensitivity * r.nominal          # the basic offset; the others point any way
        elif r.mc == "zone":
            v = rng.normal(0, r.half / 3, (n, 2))
            length = np.hypot(v[:, 0], v[:, 1])
            v *= np.minimum(1, r.half / np.maximum(length, 1e-30))[:, None]
            offset += r.sensitivity * v
        elif r.mc == "float":
            rad, ang = r.half * np.sqrt(rng.random(n)), 2 * math.pi * rng.random(n)
            offset += r.sensitivity * np.column_stack((rad * np.cos(ang), rad * np.sin(ang)))
    if stack.mode == "offset":
        gap = total - np.hypot(offset[:, 0], offset[:, 1])
    elif stack.mode == "radial":
        gap = total - np.abs(offset[:, 0])
    else:
        gap = total
    lo = stack.req_min if stack.req_min is not None else -np.inf
    hi = stack.req_max if stack.req_max is not None else np.inf
    out = np.count_nonzero((gap < lo - 1e-12) | (gap > hi + 1e-12))
    return {"mc_mean": gap.mean(), "mc_sd": gap.std(), "mc_min": gap.min(), "mc_max": gap.max(), "ppm": out / n * 1e6}


def verdict(stack, lo, hi):
    ok_lo = stack.req_min is None or round(lo, 7) >= stack.req_min
    ok_hi = stack.req_max is None or round(hi, 7) <= stack.req_max
    return "PASS" if ok_lo and ok_hi else "FAIL"


def mc_verdict(ppm):
    return "PASS" if ppm == 0 else "CHECK" if ppm < PPM_CHECK else "FAIL"


def solve(stack):
    res = linear(stack) | monte_carlo(stack)
    res["results"] = (verdict(stack, res["wc_min"], res["wc_max"]), verdict(stack, res["rss_min"], res["rss_max"]),
                      mc_verdict(res["ppm"]))
    return res


# ---------- printing ----------

def f(x):
    if x is None:
        return "—"
    return f"{x:.5f}" if abs(x) < 0.01 else f"{x:.4f}"


def requirement(stack):
    if stack.req_max is None and stack.req_min == 0:
        return "≥ 0"
    if stack.req_max is None:
        return f"≥ {f(stack.req_min)}"
    return f"{f(stack.req_min)} to {f(stack.req_max)}"


def span(a, b):
    return f"{f(a)} to {f(b)}"


def main(path):
    stacks, theirs = read(path)
    print(f"Workbook: {path.name}. Inches throughout; a gap is positive when there is clearance.\n")

    print("### Stacks as in the workbook\n")
    print("| Stack | What must hold | Required | Mean | Worst case | RSS | Monte Carlo mean, σ | Out of spec (ppm) "
          "| Worst case / RSS / Monte Carlo | Largest share of the RSS variance |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    solved = {}
    for s in stacks:
        res = solved[s.sheet] = solve(s)
        print(f"| {s.tag} | {s.title} | {requirement(s)} | {f(res['mean'])} | {span(res['wc_min'], res['wc_max'])} "
              f"| {span(res['rss_min'], res['rss_max'])} | {f(res['mc_mean'])}, {f(res['mc_sd'])} "
              f"| {res['ppm']:,.0f} | {' / '.join(res['results'])} | {res['top']}, {res['share']:.0%} |")

    print("\n### Against the workbook's own numbers\n")
    print("Worst case and RSS must match the workbook's formulas, or the script stops. The Monte Carlo can't match "
          "draw for draw (a different random sequence), only in its mean and spread.\n")
    print("| Stack | Largest difference, worst case and RSS limits | Monte Carlo mean: here, workbook "
          "| σ: here, workbook | Out of spec (ppm): here, workbook |")
    print("|---|---|---|---|---|")
    for s in stacks:
        res, wb = solved[s.sheet], theirs[s.sheet]
        diff = max(abs(res[k] - wb[k]) for k in ("mean", "wc_min", "wc_max", "rss_min", "rss_max"))
        assert diff < 1e-9, f"{s.tag}: worst case or RSS differs from the workbook by {diff}"
        print(f"| {s.tag} | {diff:.0e} | {f(res['mc_mean'])}, {f(wb['mc_mean'])} | {f(res['mc_sd'])}, {f(wb['mc_sd'])} "
              f"| {res['ppm']:,.0f}, {wb['ppm']:,.0f} |")

    by = {s.sheet[0]: s for s in stacks}
    variants = []
    s3 = by["3"]
    front = next(r for r in s3.rows if r.letter == "f")
    variants.append(("S3 with the rear plate's dowel float, as in the CAD", replace(s3, rows=s3.rows + [replace(
        front, letter="f2", name="Dowel float in rear plate holes (half reaches rotor)", part="05 + dowels")])))
    s6 = by["6"]
    variants.append(("S6 with the rear plate's pin hole a press fit, as in the CAD: the hole must line up with the pin "
                     "within the cartridge's float", replace(s6, rows=[r for r in s6.rows if r.letter not in "ab"])))
    s8 = by["8"]
    can = (CAN_HOLE_DIA - CAN_SCREW_DIA) / 2
    variants.append(("S8 with the can's float on its screws (no register), as in the CAD", replace(s8, rows=s8.rows + [
        Row("g", "Can float: 1/4-20 screws in Ø0.281 holes", "11 Can / screws", "Clearance", 0, can, -can, 1, 1,
            "float")])))
    s4 = by["4"]
    variants.append(("S4 with the slot limits before the workbook's change, 0.1252/0.1256", replace(s4, rows=[
        replace(r, upper=0.0004) if r.letter == "a" else r for r in s4.rows])))

    print("\n### Where the CAD of 2026-12-08 differs\n")
    print("| Case | Required | Mean | Worst case | RSS | Monte Carlo mean, σ | Out of spec (ppm) "
          "| Worst case / RSS / Monte Carlo |")
    print("|---|---|---|---|---|---|---|---|")
    for label, s in variants:
        res = solve(s)
        print(f"| {label} | {requirement(s)} | {f(res['mean'])} | {span(res['wc_min'], res['wc_max'])} "
              f"| {span(res['rss_min'], res['rss_max'])} | {f(res['mc_mean'])}, {f(res['mc_sd'])} | {res['ppm']:,.0f} "
              f"| {' / '.join(res['results'])} |")

    print(f"\nInside the can (not a stack in the workbook): nominal gap from the inner magnet hub to the can "
          f"{f(CAN_GAP_INSIDE)}; the can's float on its screws alone, {f(can)}, takes "
          f"{can / CAN_GAP_INSIDE:.0%} of it.")

    # Expansion from the 68 °F build. Lengths are the workbook's nominals; carbon over its range.
    gi, steel = ALPHA["gray iron"], ALPHA["4140"]
    lengths = {r.name: r.nominal for s in stacks for r in s.rows}
    ring, rotor_w, vane_l = lengths["Cam ring thickness"], lengths["Rotor width"], lengths["Vane length (axial)"]
    bore, rotor_d = lengths["Cam bore diameter (acts as radius)"], lengths["Rotor OD (acts as radius)"]
    ecc = lengths["Eccentricity, cam bore to shaft axis"]
    slot, vane_t = lengths["Vane slot width (PROPOSED limits)"], lengths["Vane thickness"]

    s1 = {r.letter: r for r in by["1"].rows}
    proud_lo, proud_hi = s1["c"].nominal + s1["c"].lower, s1["c"].nominal + s1["c"].upper    # lapped 0 to +0.0001

    def at(key, dt, a_c):
        """Worst-case limits of one stack at a temperature change dt from the build, for a carbon expansion a_c."""
        e6 = 1e-6 * dt
        rr = (ring * gi - rotor_w * steel) * e6
        if key.startswith("S1, with"):
            # Each bushing's end moves against the plate face by its sleeve length times the expansion difference.
            # Below the face it no longer touches the rotor, so the face sets the gap.
            rise = BUSHING_SLEEVE_IN * (a_c - gi) * e6
            lo = s1["a"].mid - s1["a"].half - s1["b"].mid - s1["b"].half + rr - 2 * max(0, proud_hi + rise)
            hi = s1["a"].mid + s1["a"].half - s1["b"].mid + s1["b"].half + rr - 2 * max(0, proud_lo + rise)
            return lo, hi
        shift = {"S1": rr, "S2": (ring * gi - vane_l * a_c) * e6,
                 "S3": (bore / 2 * gi - ecc * gi - rotor_d / 2 * steel) * e6,
                 "S4": (slot * steel - vane_t * a_c) * e6}[key[:2]]
        res = solved[by[key[1]].sheet]
        return res["wc_min"] + shift, res["wc_max"] + shift

    rows = ["S1, ring against rotor (the workbook's note)",
            "S1, with the carbon bushings free to slide in their bores (a bound)",
            "S2, ring against carbon vanes", "S3, cam bore against rotor at the top",
            "S4, rotor slot against carbon vane"]
    print(f"\n### Expansion from the {T_BUILD} °F build\n")
    print(f"Gray iron {gi}, 4140 {steel}, carbon-graphite {ALPHA['carbon'][0]}–{ALPHA['carbon'][1]} µstrain/°F, "
          "taken over that range. Worst-case limits.\n")
    print(f"| Stack | Required | At {T_BUILD} °F | At {T_COLD} °F | At {T_RANGE[1]} °F "
          f"| Result at {T_COLD} °F / {T_RANGE[1]} °F |")
    print("|---|---|---|---|---|---|")
    for key in rows:
        s = by[key[1]]
        cells, results = [], []
        for t in (T_BUILD,) + T_RANGE:
            pairs = [at(key, t - T_BUILD, a_c) for a_c in ALPHA["carbon"]]
            lo, hi = min(p[0] for p in pairs), max(p[1] for p in pairs)
            cells.append(span(lo, hi))
            if t != T_BUILD:
                results.append(verdict(s, lo, hi))
        print(f"| {key} | {requirement(s)} | {' | '.join(cells)} | {' / '.join(results)} |")
    rise = [BUSHING_SLEEVE_IN * (a_c - gi) * 1e-6 * (t - T_BUILD) for t in T_RANGE for a_c in ALPHA["carbon"]]
    print(f"\nEach carbon bushing's end, free to slide, rises {f(min(rise[:2]))} to {f(max(rise[:2]))} in above the "
          f"plate face at {T_COLD} °F and sinks {f(-max(rise[2:]))} to {f(-min(rise[2:]))} in below it at "
          f"{T_RANGE[1]} °F (sleeve {BUSHING_SLEEVE_IN} in from its flange seat).")

    # The workbook's side checks on S6 and S7
    a = {r.letter: r for r in s6.rows}
    hole_pin = ((a["a"].nominal + a["a"].upper) - (a["b"].nominal + a["b"].lower)) / 2   # largest, on the radius
    bore_od = ((a["c"].nominal + a["c"].upper) - (a["d"].nominal + a["d"].lower)) / 2
    play = hole_pin + bore_od + a["e"].half + a["f"].half + a["g"].half
    turn = math.degrees(play / PIN_RADIUS)
    p = {r.letter: r for r in by["7"].rows}
    stick_out = (p["c"].nominal + p["c"].lower) - (p["a"].nominal + p["a"].upper)
    print("\n### Side checks\n")
    print(f"- S6, clocking: largest tangential play at the pin {f(play)} in, so the cartridge turns at most "
          f"{turn:.2f}° (the workbook allows 2°).")
    print(f"- S7, engagement: the pin stands at least {stick_out:.3f} in out of the housing, into the rear plate "
          f"(the workbook asks about one pin diameter, 0.15 in).")
    area = math.pi / 4 * PIN_DIA ** 2
    for label, torque in TORQUES.items():
        load = torque / PIN_RADIUS
        print(f"- Pin load at the {label}, {torque} in·lbf: {load:.0f} lbf, {load / area:,.0f} psi shear on one "
              f"Ø{PIN_DIA} pin.")
    # S1: the rotor floats on its key, so its total clearance can sit all on one face. Leakage goes as gap cubed.
    total = solved[by["1"].sheet]["wc_max"]
    centred, one_side = 2 * (total / 2) ** 3, total ** 3
    print(f"- S1, rotor pushed to one side: with the worst-case total of {f(total)} in all on one face, face leakage "
          f"(gap cubed, both faces) is {one_side / centred:.0f} times that of the rotor centred, "
          f"{f(total / 2)} in a face.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else WORKBOOK)
