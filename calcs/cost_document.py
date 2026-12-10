"""Cost and economic choices (PDF) for the final deliverables' Supporting Documentation folder.

Builds docs/cost-and-economic-choices.pdf: the rough cost per pump from calcs/cost_estimate.py (computed live, so
the PDF always matches the script), then the economic reasoning behind the process, make-or-buy and design choices,
as recorded in docs/economics.md, docs/manufacturing.md, docs/serviceability.md, docs/bom.md and docs/decisions.md.

The formal cost analysis was cancelled on 2026-12-10 (aPriori was down); the economics criterion is still graded on
the reasoning. Edit the text here, not the PDF, and rerun. Takes about 15 s (the cost estimate reads the STEP file).

    uv run calcs/cost_document.py
"""
import io

import matplotlib
import matplotlib.pyplot as plt
from PIL import Image

import cost_estimate as ce
from cost_estimate import estimate, money, span
from pdf_doc import CAPTION, H1, H2, ROOT, Spacer, bullets, build, figure, p, table, title_block

matplotlib.use("Agg")
plt.rcParams["font.family"] = "Arial"

OUT = ROOT / "docs" / "cost-and-economic-choices.pdf"
DATE = "2026-12-10"

SERIES, TEXT, TEXT2, GRID = "#257de0", "#191919", "#666666", "#e4e4e4"


def tens(x):
    return f"${round(x / 10) * 10:,.0f}"


def cost_chart(e):
    """Horizontal low-to-high bars, one per cost line, largest at the top."""
    lines = sorted(e["lines"], key=lambda l: sum(l[1]))
    fig, ax = plt.subplots(figsize=(7.0, 2.5), dpi=220)
    for i, (name, (lo, hi)) in enumerate(lines):
        ax.barh(i, hi - lo, left=lo, height=0.42, color=SERIES, edgecolor="none")
        ax.text(lo - 18, i, money(lo).replace("$", r"\$"), va="center", ha="right", fontsize=7.5, color=TEXT)
        ax.text(hi + 18, i, money(hi).replace("$", r"\$"), va="center", ha="left", fontsize=7.5, color=TEXT)
    ax.set_yticks(range(len(lines)), [l[0] for l in lines], fontsize=8, color=TEXT)
    ax.set_xlim(-250, max(hi for _, (_, hi) in lines) * 1.15)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"\\${v:,.0f}" if v >= 0 else ""))
    ax.tick_params(axis="x", labelsize=7.5, colors=TEXT2, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Cost per pump by line, low and high estimate (USD)", fontsize=9, color=TEXT, loc="left",
                 fontweight="bold")
    fig.text(0.01, 0.01, f"Total {span(e['total'])} per pump. Rough estimate, {DATE}: catalog prices and our own "
             "estimates, not quotes.".replace("$", r"\$"), fontsize=6.8, color=TEXT2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf)


# ---------- content ----------

def headline(e):
    lo, hi = e["total"]
    both = e["both"]
    split = e["split"]
    made = {r[0]: r for r in e["made"]}
    shaft, rotor = made["08 Shaft"], made["06 Rotor"]
    return [
        *title_block("Cost and Economic Choices", "Sealless rotary vane pump for liquid R-134a, magnetic-coupling "
                     "drive, 7,000 pumps a year", DATE),
        p("This document gives a rough production cost per pump and the economic reasoning behind the design. The "
          "formal cost analysis in aPriori was cancelled on 2026-12-10 because the software was not working, so the "
          "cost is a hand estimate, shown as a low-to-high range. Every number in Section 1 is computed by the "
          "team's script <i>calcs/cost_estimate.py</i> from the part volumes in the team's CAD of 2026-12-09."),
        p("1. Cost per pump", H1),
        p(f"<b>About {tens(lo)}–{tens(hi)} per pump, motor included.</b> Each input has a low and a high value; the "
          "low total takes every low input and the high total every high one, so the real cost should fall inside "
          "the range, most likely in its lower half (Section 6)."),
        figure(cost_chart(e), "Cost per pump by line. Bought parts are mostly the motor and the magnetic coupling; "
               "tooling is too small to see at this scale.", width=0.95),
        table([["Line", "Low", "High", "Share of the middle"]]
              + [[n, money(a), money(b), f"{(a + b) / 2 / e['mid']:.0%}"] for n, (a, b) in e["lines"]]
              + [["Cost per pump", money(lo), money(hi), ""]],
              [0.46, 0.18, 0.18, 0.18], chosen=(len(e["lines"]) + 1,), bold_last=True),
        Spacer(1, 6),
        p("What it means for the design", H2),
        bullets([
            f"<b>Two bought parts set the cost.</b> The motor and the magnetic coupling come to {span(both)}, about "
            f"{(both[0] + both[1]) / 2 / e['mid']:.0%} of the middle of the range. The coupling alone spans "
            f"{span(e['coupling'])} because its maker publishes no price: one quote would narrow the estimate more "
            f"than any other number. The external catalog motor is the cheap half of the pair, about "
            f"{money(e['motor'][0])}.",
            f"<b>Machining, not metal, is the cost of the parts we make.</b> Of their {span(e['made_total'])}, the "
            f"metal is {span(split['Metal'])} and the machining {span(split['Machining'])}; nitriding and coating "
            f"add {span(split['Extra operations'])}. Fewer features and looser tolerances save money; a cheaper "
            "material barely does (Section 4).",
            f"<b>Tooling is almost free per pump.</b> Three casting patterns and the machining fixtures come to "
            f"{span(dict(e['lines'])['Tooling, spread over 35,000 pumps'])} a pump over 35,000 pumps, so sand "
            "casting the housing, front cover and motor adapter needs no break-even argument.",
            f"<b>A dear material on a small part doesn't matter.</b> The 17-4PH shaft's bar costs {span(shaft[5])} "
            f"of the finished shaft's {span(shaft[8])}.",
            f"<b>The rotor is the dearest small part</b>, {span(rotor[8])}, because of its wire-EDM vane slots and "
            "the nitriding.",
        ]),
    ]


def processes(e):
    cost = {r[0]: span((r[8][0] * r[3], r[8][1] * r[3])) for r in e["made"]}
    return [
        p("2. Volume and process choice", H1),
        p("7,000 pumps a year is about 28 a working day, or 3.5 an hour on one shift: medium volume. It is high enough "
          "to pay for dedicated tooling (casting patterns, fixtures) and low enough that cells of CNC machines with "
          "dedicated fixtures, not a transfer line, are the likely pattern. Every tooling cost is spread over 35,000 "
          "pumps (5 years), which favours processes with low tooling cost: a tooling-heavy process such as die "
          "casting or powder metal has to justify itself over that volume. In this design none had to, because each "
          "lost on technical grounds first (porosity at sealing faces, iron can't be die cast, aluminium's "
          "expansion)."),
        table([
            ["Part", "Process chosen", "Lost, and why", "Cost per pump"],
            ["Housing (R3-01)", "Ductile iron A536 60-40-18, green-sand cast with one core; ferritizing anneal; CNC "
             "in one clamping; vacuum impregnated; proof test at 450 psig and helium leak test; painted",
             "Investment casting: better surface at a much higher price, and every critical surface is machined "
             "anyway. Die casting: iron can't be die cast. Cast steel: dearer to pour and heat-treat. Gray iron: same "
             "price, but a crack bursts rather than leaks", cost["01 Housing"]],
            ["Front cover (R3-02)", "Ductile iron, green-sand cast, no core; CNC turned in two operations; vacuum "
             "impregnated", "Steel bar: more material and machining than a near-net casting. Die-cast aluminium: "
             "binds at 150 °F, porosity in a pressure part. Ductile bar: reopened now A536 is chosen (to check "
             "with the team)", cost["02 Front Cover"]],
            ["End plates (R3-03, R3-05)", "Gray iron A48 Class 40 continuous-cast bar; turned, ports milled, "
             "double-disc ground, inner face lapped", "Sand-cast blank: porosity at the lapped sealing face, and a "
             "pattern. Powder metal: a press of several hundred tons, and porosity leaks across a sealing plate",
             span((made_cost(e, "03 Front End Plate")[0] * 2, made_cost(e, "03 Front End Plate")[1] * 2))
             + " (both)"],
            ["Cam ring (R3-04)", "The same gray iron bar; bored and honed", "Class 45: about 40% more per volume for "
             "strength not needed. Nitrided 4140: three times the price or more", cost["04 Cam Ring"]],
            ["Rotor (R3-06)", "AISI 4140 bar; slots wire EDM; keyway broached; gas nitrided; ground",
             "Powder metal with formed slots: shifts cost into tooling. 40CrMoV13-9: about 20% dearer, 30% slower "
             "to machine, not stocked like 4140", cost["06 Rotor"]],
            ["Shaft (R3-08)", "17-4PH H1025 bar; turned and ground; HVOF WC-Co journals", "4140: a quarter of the "
             "price, but rusts if moisture gets in. 416: cheapest, but weakest", cost["08 Shaft"]],
            ["Vanes (R3-07), bushings (R3-09)", "Antimony-impregnated carbon, molded and ground by a carbon "
             "supplier to our drawing; bushings finish-bored after pressing in", "PEEK: dearer per volume. M2 steel: "
             "needs oil and a hardened ring. Silicon carbide bushings: brittle, need a shaft sleeve",
             span(tuple(made_cost(e, "07 Vane")[i] * 7 + made_cost(e, "09 Bushing")[i] * 2 for i in (0, 1)))],
            ["Motor adapter (R3-13)", "Gray iron A48 Class 30, green-sand cast", "A356-T6 aluminium: less stiff, "
             "about three times the price per volume. Ductile iron: toughness not needed", cost["13 Motor Adapter"]],
        ], [0.15, 0.3, 0.4, 0.15]),
        Spacer(1, 4),
        p("Common grades throughout: A536 60-40-18 is the common US ductile iron, 4140 the most common US nitriding "
          "steel, A48 Class 30 the usual cast motor bracket, and ASTM A574 the most common socket head cap screw. "
          "One gray iron bar makes the ring and both end plates, and one carbon supplier makes the vanes and "
          "bushings.", CAPTION),
    ]


def made_cost(e, name):
    r = next(r for r in e["made"] if r[0] == name)
    return r[8]


def buy_and_design(e):
    return [
        p("3. Make or buy", H1),
        p("We make the parts that set the pump's clearances and pressure boundary, and buy standard parts and "
          "specialist parts made to our drawing. None of the vendors is chosen yet: a prototype can be bought from a "
          "catalog distributor, and at 7,000 a year each part should be quoted by its maker."),
        table([
            ["Bought", "Why buy", "Candidate supplier"],
            ["Motor (2 hp, 2-pole, 3-phase, TEFC, 56C)", "A catalog motor in air: no refrigerant-rated insulation or "
             "hermetic terminal. A 56C face means a smaller motor changes only the catalog number", "WEG "
             "00236ET3E56C-S (AutomationDirect, MRO Supply); ask WEG for an OEM price"],
            ["Magnetic coupling, can and both hubs", "A specialist catalog part; magnets and can are not ours to make",
             "KTR MINEX-S SA 60/8; backup jbj Techniques"],
            ["Carbon vanes and bushings", "Made to our drawing by a carbon specialist: molding and grinding carbon "
             "is their process", "Metallized Carbon (Metcar) or Helwig Carbon"],
            ["O-rings, screws, dowels, nut, washer, keys", "Standard parts", "Parker; McMaster-Carr for the "
             "prototype, Fastenal for production"],
        ], [0.27, 0.43, 0.3]),
        p("4. Design choices with an economic side", H1),
        bullets([
            "<b>A standard motor outside the housing, through a magnetic coupling</b>, instead of a hermetic or "
            "canned motor. The catalog motor runs in air, so it needs no refrigerant-rated insulation, and a motor "
            "failure is fixed on site with no refrigerant recovery, evacuation or recharge. The cost is the magnets "
            "and the containment can, which also wastes some power as eddy-current heat. A 3-phase motor has no "
            "start capacitor or centrifugal switch, the usual failure points of single-phase motors.",
            "<b>A single-lobe vane layout with a round ring.</b> A round bore is simply bored and honed; a balanced "
            "layout's non-circular ring needs profile grinding, jig grinding or wire EDM. The round ring also keeps "
            "the end plates and housing simpler. What it costs: a steady side load on the bushings and rotating "
            "bending in the shaft, both checked in the design calculations.",
            "<b>Built to be repaired, not scrapped.</b> At a 50,000 h MTBF about 175 of every 1,000 pumps in service "
            "fail each year, and each failure is a site visit to a basement, so service cost is a real line item. A "
            "bolted housing (not welded), built-in isolation valves and a pumping cartridge cost more up front but "
            "let a technician fix a failure with a wear kit instead of a new unit, recovering only the pump's own "
            "small charge. Returned cores are remanufactured and resold. For each failure mode, field repair is "
            "chosen when it costs less than a swap: wear kit + labour + refrigerant handling + downtime, against "
            "unit price − core credit + labour + downtime.",
            "<b>Spend on wear life and infinite-life fatigue design</b>, because each failure avoided saves a site "
            "visit: steels with an endurance limit on the parts loaded about 10<super>10</super> times, and cheap, "
            "replaceable carbon vanes that wear instead of the ring.",
            "<b>Tolerances only where function needs them.</b> Cost climbs steeply as tolerances tighten (below). "
            "The vanes (±0.0001 in) and the lapped end-plate faces sit at the expensive end, so they are where "
            "loosening a tolerance would save most, if the tolerance stacks allow it. The 85% volumetric-efficiency "
            "target was chosen because it allows ordinary precision machining with a modest pump.",
        ]),
        table([
            ["Process", "Rough machining", "Standard machining", "Fine machining", "Very fine machining",
             "Fine grinding", "Very fine grinding", "Lapping"],
            ["Tolerance (in)", "±0.030", "±0.005", "±0.001", "±0.0005", "±0.0002", "±0.0001", "±0.00005"],
            ["Relative cost", "101%", "200%", "440%", "720%", "1,400%", "2,400%", "4,500%"],
        ], [0.16, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12]),
        p("Approximate relative cost against tolerance, from Woldman, <i>Machinability and Machining of Metals</i>, "
          "as reproduced in the course GD&amp;T lecture.", CAPTION),
    ]


def details(e):
    made_rows = [["Part", "Material, form", "Qty", "Stock weight (lb)", "Metal, each", "Machining (h)", "Extra "
                  "operation", "Per pump"]]
    for name, material, form, qty, lb, metal, hours, extra, each, work in e["made"]:
        made_rows.append([name[3:], f"{material}, {form}", str(qty), f"{lb:.2f}", span(metal),
                          f"{hours[0]:.2f}–{hours[1]:.2f}", span(extra) if extra else "—",
                          span((each[0] * qty, each[1] * qty))])
    made_rows.append(["Total", "", "", "", "", "", "", span(e["made_total"])])
    bought_rows = [["Part", "Qty", "Price each", "Per pump", "Basis"]]
    for desc, qty, price, per, basis in e["bought"]:
        bought_rows.append([desc, str(qty), span(price), span(per), basis])
    bought_rows.append(["Total", "", "", span(e["bought_total"]), ""])
    lo, hi = 0, 1
    inputs = [
        ["Input", "Low", "High", "Basis"],
        ["Part weights", "—", "—", "Each part's volume in the 2026-12-09 STEP × a typical density (check)"],
        ["Casting weight", f"Finished × {ce.CASTING_ALLOWANCE}", "—", "Machining stock (estimate)"],
        ["Bar size", f"Smallest round bar + {ce.BAR_ALLOWANCE} in", "—", "Turning, facing and cut-off (estimate)"],
        ["Iron castings", f"${ce.CASTING_PER_LB[lo]:.2f}/lb", f"${ce.CASTING_PER_LB[hi]:.2f}/lb",
         "Estimate; an offshore foundry lists gray iron at about $0.54–0.59/lb (check with a foundry)"],
        ["Bar metal", "Granta price per volume", f"{ce.BAR_MARKUP[hi]} × Granta", "Granta's price is for metal in "
         "bulk; distributor bar and cut-off cost more (estimate)"],
        ["Shop rate", f"${ce.SHOP_RATE[lo]}/h", f"${ce.SHOP_RATE[hi]}/h", "CNC lathe, US, 2026 (Fabcon) (check)"],
        ["Machining hours", "Per part, above", "", "Our estimates, not quotes"],
        ["Assembly and test", f"{ce.ASSEMBLY_HOURS[lo]} h at ${ce.ASSEMBLY_RATE[lo]}/h",
         f"{ce.ASSEMBLY_HOURS[hi]} h at ${ce.ASSEMBLY_RATE[hi]}/h", "Assemble, pressure test, run test (estimate)"],
        ["Scrap and rework", f"{ce.SCRAP[lo]:.0%}", f"{ce.SCRAP[hi]:.0%}", "On made parts and assembly (estimate)"],
        ["Tooling", f"${ce.TOOLING[lo]:,}", f"${ce.TOOLING[hi]:,}", "Three patterns and the fixtures and gauges "
         "(estimate), spread over 35,000 pumps"],
    ]
    return [
        p("5. The estimate in detail", H1),
        p("Parts we make", H2),
        table(made_rows, [0.15, 0.15, 0.05, 0.1, 0.13, 0.12, 0.12, 0.18], chosen=(len(made_rows) - 1,),
              bold_last=True),
        p("Each part: stock weight × price per pound, plus machining hours × the shop rate, plus any extra "
          "operation. Castings are priced per pound of finished casting; bar from Granta's price per volume.",
          CAPTION),
        p("Bought parts", H2),
        table(bought_rows, [0.33, 0.06, 0.14, 0.14, 0.33], chosen=(len(bought_rows) - 1,), bold_last=True),
        Spacer(1, 6),
        p("Inputs", H2),
        table(inputs, [0.16, 0.2, 0.17, 0.47]),
        Spacer(1, 4),
        p("6. How it was checked, and what it leaves out", H1),
        bullets([
            "<b>By hand.</b> Housing, low end: 25.62 lb × $1.00/lb + 0.50 h × $50/h = $51, as in the table.",
            f"<b>Against market prices.</b> A catalog stainless rotary vane pump of 9.9 GPM, pump only, lists at "
            f"$870.99. Our pump without the motor and coupling costs {span(e['without_both'])}: the top of that "
            "range is above what the catalog pump sells for, so the high end is probably pessimistic and the real "
            "cost more likely sits in the lower half. A 1 hp stainless magnetic-drive gear pump with its motor lists "
            f"at $8,481.99, well above our {span(e['total'])}. Both prices are from search summaries of distributor "
            "listings (check).",
            "<b>One-off prices.</b> Catalog prices are for single units; quotes at 7,000 a year would be lower, so "
            "the low end is not a floor.",
            "<b>Not included:</b> the built-in isolation valves and the relief valve are not yet in the bill of "
            "materials, so they are not costed; nor are the housing's ferritizing anneal, vacuum impregnation and "
            "paint as separate lines, or service and warranty cost.",
            "<b>To narrow the range:</b> a quote from the coupling maker first, then a foundry price per pound and "
            "a machine shop's times for the housing and rotor.",
        ]),
    ]


def main():
    e = estimate()
    story = headline(e) + processes(e) + buy_and_design(e) + details(e)
    build(OUT, "Cost and economic choices", DATE, story, "Sealless rotary vane pump for liquid R-134a")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
