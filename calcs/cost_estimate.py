"""Rough production cost per pump, as a low-to-high range, at 7,000 pumps a year for 5 years (D18).

aPriori was not working and the professor cancelled the cost analysis on 2026-12-10. A rough estimate of the cost per
pump is still wanted in the talk (docs/requirements.md, course guidance). This is that estimate. Every input has a low
and a high value; the low total takes every low, the high total every high.

    made part   = stock weight x price per lb + machining hours x shop rate + extra operation (nitriding, coating)
    cost / pump = made parts + bought parts + assembly and test + tooling / 35,000 + scrap allowance

- Weights come from the team's CAD of 2026-12-09 (cad/, the locked design of D45): each part's volume times its
  density. Castings get a machining allowance on top; bar parts are cut from the smallest round bar that holds them.
- Cast iron is priced per pound of finished casting (the foundry's price, which covers the metal, the mould and the
  cleaning). Bar is priced from Granta's price per volume, which is for metal in bulk; the high end allows for a
  distributor's markup and cut-off.
- Machining hours per part are our estimates, not quotes. The shop rate covers the machine, the operator and the
  shop's overhead.
- The carbon-graphite vanes and bushings are made to our drawing by a carbon supplier (docs/bom.md, vendors). They are
  costed the same way: material plus grinding time at the shop rate.
- Bought parts use catalog prices where one was found, and estimates otherwise. At 7,000 a year, quotes would be lower
  than one-off catalog prices.

Every estimate is marked (check) in docs/economics.md. Sources are in docs/references.md (supplier sources).
Prints Markdown tables quoted in docs/economics.md. Takes about 10 s (reading the STEP file).

    uv run calcs/cost_estimate.py
"""
from cad_check import STEP, MM, load

UNITS = 7_000 * 5                 # D18: 7,000 a year for 5 years

# ---------- rates ----------

SHOP_RATE = (50, 100)             # $/h, CNC lathe, US 2026 (Fabcon); most parts are turned (check)
ASSEMBLY_RATE = (35, 60)          # $/h, assembler with overhead (estimate, check)
ASSEMBLY_HOURS = (1.0, 2.0)       # assemble, pressure test, run test (estimate)
CASTING_PER_LB = (1.00, 3.00)     # $/lb of finished iron casting, sand cast (estimate, check with a foundry)
CASTING_ALLOWANCE = 1.15          # casting weight / finished weight: machining stock (estimate)
BAR_ALLOWANCE = 0.125             # in, added to the bar's diameter and length for turning, facing and cut-off
BAR_MARKUP = (1, 3)               # distributor bar against Granta's bulk price (estimate)
SCRAP = (0.05, 0.10)              # scrap and rework, on made parts and assembly (estimate)
TOOLING = (3 * 5_000 + 20_000,    # $: three casting patterns at $5,000-15,000 each, plus machining fixtures and
           3 * 15_000 + 60_000)   # gauges at $20,000-60,000 (estimate), spread over UNITS

FT3 = 1728                        # in³ per ft³

# Materials: density (lb/in³, typical handbook value) and Granta price per volume (USD/ft³) for bar.
MATERIALS = {
    "ductile iron": (0.256, None),                  # A536 60-40-18: priced as castings
    "gray iron": (0.260, (75, 86.9)),               # A48 Class 30/40; Granta EN GJL 250, materials.md
    "4140": (0.284, (241, 368)),                    # Granta, materials.md (rotor steel)
    "17-4PH": (0.282, (1_460, 1_650)),              # Granta H1025, materials.md (shaft screen)
    "carbon": (0.090, (940, 2_110)),                # Granta metal impregnated carbon: 0.0723-0.108 lb/in³
}

# Parts we make, or have made to our drawing: CAD name, material, form, machining hours (low, high), extra $ (low, high)
MADE = [
    ("01 Housing", "ductile iron", "cast", (0.50, 1.00), None, "Bores, faces, ports, bolt holes"),
    ("02 Front Cover", "ductile iron", "cast", (0.25, 0.50), None, "Faces, O-ring groove, bolt holes"),
    ("13 Motor Adapter", "gray iron", "cast", (0.30, 0.60), None, "Pilots, faces, two bolt circles"),
    ("03 Front End Plate", "gray iron", "bar", (0.30, 0.60), None, "Ports, bushing bore, face lapped"),
    ("05 Rear End Plate", "gray iron", "bar", (0.30, 0.60), None, "Ports, bushing bore, face lapped"),
    ("04 Cam Ring", "gray iron", "bar", (0.20, 0.40), None, "Bored and honed"),
    ("06 Rotor", "4140", "bar", (0.50, 1.50), (10, 50), "Turned, slots wire EDM, ground; gas nitrided"),
    ("08 Shaft", "17-4PH", "bar", (0.30, 0.60), (20, 60), "Turned, keyways, ground; HVOF WC-Co journals"),
    ("07 Vane", "carbon", "bar", (2 / 60, 5 / 60), None, "Molded blank, ground (carbon supplier)"),
    ("09 Bushing", "carbon", "bar", (5 / 60, 10 / 60), None, "Molded blank, ground (carbon supplier)"),
]

# Bought parts: description, qty, price each (low, high), basis
INR_PER_USD = 88                  # exchange rate used for the one coupling price found in rupees (check)
BOUGHT = [
    ("Motor, WEG 00236ET3E56C-S", 1, (469.00, 511.69), "AutomationDirect and MRO Supply, 2026-12-08"),
    ("Magnetic coupling with can and both hubs (KTR MINEX-S SA 60/8 or equal)", 1, (300, 125_000 / INR_PER_USD),
     "No KTR price published. Low: a pump coupling listed at $300, torque not given. High: a 5 N·m coupling listed "
     "at ₹125,000 (check: ask KTR)"),
    ("Socket head cap screws (items 20-22)", 6 + 6 + 8, (0.10, 1.00), "Estimate"),
    ("Dowel pins (items 17, 18)", 3, (0.20, 1.00), "Estimate"),
    ("Keys from key stock (items 15, 16)", 2, (0.50, 2.00), "Estimate"),
    ("O-rings (items 19, 23)", 2, (0.50, 3.00), "Estimate"),
    ("Hub nut and washer (items 24, 25)", 1, (0.10, 0.50), "Estimate"),
    ("POE oil, thin coat at assembly (item 26)", 1, (0.05, 0.50), "Estimate"),
]


def stock(solid, form):
    """Stock weight's volume, in³: the casting with its allowance, or the smallest round bar that holds the part."""
    if form == "cast":
        return solid.volume / MM**3 * CASTING_ALLOWANCE
    bb = solid.bounding_box()
    dia = max(bb.size.X, bb.size.Z) / MM + BAR_ALLOWANCE
    length = bb.size.Y / MM + BAR_ALLOWANCE
    return 3.14159265 * dia**2 / 4 * length


def made_parts(parts):
    rows = []
    for name, material, form, hours, extra, work in MADE:
        solids = parts[name]
        density, price_ft3 = MATERIALS[material]
        lb = stock(solids[0], form) * density
        if form == "cast":
            metal = tuple(lb * p for p in CASTING_PER_LB)
        else:
            metal = (lb / density * price_ft3[0] / FT3 * BAR_MARKUP[0],
                     lb / density * price_ft3[1] / FT3 * BAR_MARKUP[1])
        each = tuple(metal[i] + hours[i] * SHOP_RATE[i] + (extra[i] if extra else 0) for i in (0, 1))
        rows.append((name, material, form, len(solids), lb, metal, hours, extra, each, work))
    return rows


def money(x):
    return f"${x:,.0f}" if x >= 10 else f"${x:,.2f}"


def span(pair):
    return f"{money(pair[0])}–{money(pair[1])}"


def estimate():
    """Every number the estimate reports, low and high, as a dict (also used by calcs/cost_document.py)."""
    made = made_parts(load(STEP))
    made_total = [sum(each[i] * qty for _, _, _, qty, _, _, _, _, each, _ in made) for i in (0, 1)]
    split = {"Metal": [0.0, 0.0], "Machining": [0.0, 0.0], "Extra operations": [0.0, 0.0]}
    for _, _, _, qty, _, metal, hours, extra, _, _ in made:
        for i in (0, 1):
            split["Metal"][i] += metal[i] * qty
            split["Machining"][i] += hours[i] * SHOP_RATE[i] * qty
            split["Extra operations"][i] += (extra[i] if extra else 0) * qty
    bought = [(desc, qty, price, (price[0] * qty, price[1] * qty), basis) for desc, qty, price, basis in BOUGHT]
    bought_total = [sum(b[3][i] for b in bought) for i in (0, 1)]
    assembly = tuple(ASSEMBLY_HOURS[i] * ASSEMBLY_RATE[i] for i in (0, 1))
    tooling = tuple(t / UNITS for t in TOOLING)
    scrap = tuple(SCRAP[i] * (made_total[i] + assembly[i]) for i in (0, 1))
    lines = [
        ("Bought parts", tuple(bought_total)),
        ("Parts we make", tuple(made_total)),
        ("Assembly and test", assembly),
        ("Scrap and rework", scrap),
        ("Tooling, spread over 35,000 pumps", tooling),
    ]
    total = tuple(sum(v[i] for _, v in lines) for i in (0, 1))
    motor, coupling = BOUGHT[0][2], BOUGHT[1][2]
    both = (motor[0] + coupling[0], motor[1] + coupling[1])
    return {
        "made": made, "made_total": tuple(made_total), "split": split, "bought": bought,
        "bought_total": tuple(bought_total), "lines": lines, "total": total, "mid": sum(total) / 2,
        "motor": motor, "coupling": coupling, "both": both,
        "without_motor": tuple(total[i] - motor[i] for i in (0, 1)),
        "without_both": tuple(total[i] - both[i] for i in (0, 1)),
    }


def main():
    e = estimate()

    print("### Parts we make\n")
    print("| Part | Material, form | Qty | Stock weight, lb | Metal, each | Machining, h | Extra operation | "
          "Each | Per pump | Work |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, material, form, qty, lb, metal, hours, extra, each, work in e["made"]:
        per = (each[0] * qty, each[1] * qty)
        print(f"| {name} | {material}, {form} | {qty} | {lb:.2f} | {span(metal)} | {hours[0]:.2f}–{hours[1]:.2f} | "
              f"{span(extra) if extra else '—'} | {span(each)} | {span(per)} | {work} |")
    print(f"| **Total** | | | | | | | | **{span(e['made_total'])}** | |")
    print("\nMade parts split: " + "; ".join(f"{k.lower()} {span(v)}" for k, v in e["split"].items()) + ".")

    print("\n### Bought parts\n")
    print("| Part | Qty | Price each | Per pump | Basis |")
    print("|---|---|---|---|---|")
    for desc, qty, price, per, basis in e["bought"]:
        print(f"| {desc} | {qty} | {span(price)} | {span(per)} | {basis} |")
    print(f"| **Total** | | | **{span(e['bought_total'])}** | |")

    print("\n### Cost per pump\n")
    print("| Line | Low | High | Share of the middle |")
    print("|---|---|---|---|")
    for name, (lo, hi) in e["lines"]:
        print(f"| {name} | {money(lo)} | {money(hi)} | {((lo + hi) / 2) / e['mid']:.0%} |")
    print(f"| **Cost per pump** | **{money(e['total'][0])}** | **{money(e['total'][1])}** | |")

    both = e["both"]
    print(f"\nWithout the motor: {span(e['without_motor'])}. Without the motor and the "
          f"coupling: {span(e['without_both'])}. The motor and the coupling together: "
          f"{span(both)}, {(both[0] + both[1]) / 2 / e['mid']:.0%} of the middle. Middle of the range: "
          f"{money(e['mid'])}.")


if __name__ == "__main__":
    main()
