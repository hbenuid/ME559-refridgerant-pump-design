# Economics

Rubric: *ability to make economically sound design choices* (17.5%).

## Cost model structure

Per-unit cost at 7,000 units/yr:

```
unit cost = material
          + processing (machine rate × cycle time, per operation)
          + tooling / 35,000 units   (5-year horizon, D18)
          + purchased parts (motor, magnetic coupling, bearings, seals, valves)
          + assembly and test labour
          + overhead and scrap allowance
```

The plan was to cost the parts we make in aPriori 26 (in Citrix, [D6](decisions.md#d6-tooling)) from the teammates'
Onshape models. On 2026-12-10 aPriori was not working and the professor cancelled the cost analysis
([requirements.md](requirements.md#course-guidance)). What is left:

- A **rough estimate of the cost per pump** for the talk. Bought parts (motor, magnetic coupling, O-rings, fasteners)
  use catalog prices or quotes. Made parts get a simple estimate: material weight × price, plus machining time × a
  shop rate. Mark it as an estimate.
- The **economic reasoning**, which is still graded: why each process, material and make-or-buy choice is the cheaper
  sound option at 7,000 a year ([levers](#economic-levers)).
- No cost comparison PDF: that deliverable was dropped.

Cite every source in [references.md](references.md).

The team's tracker (2026-12-03) marks the costing done: each made part (material, casting, machining, heat treat,
in aPriori or by hand), purchased parts, assembly and test labour, and a unit cost summary with make-or-buy notes.
On 2026-12-10 the team had no cost numbers to start from, so the [rough cost per pump](#rough-cost-per-pump) below
starts fresh.

Purchased-part prices so far, at one-off distributor prices (a quote at 7,000/yr would be lower):

| Part | Model | Price each | Source |
|---|---|---|---|
| Motor ([D35](decisions.md)) | WEG 00236ET3E56C-S | about $448–526 | Distributor listings, 2026-12-01 ([references.md](references.md#motor-catalogs)) (check) |
| Motor, alternative | Baldor VEM3555 | about $1,075 | MRO Supply listing, 2026-12-01 (check) |

The final presentation states the predicted production cost per pump; a rough estimate is fine
([requirements.md](requirements.md#final-deliverables)). Each purchased part needs a vendor part number for its
drawing anyway, so catalog prices or quotes for those parts can feed the purchased-parts line directly.

## Rough cost per pump

The estimate and the economic reasoning behind the design are also written up for the team folder as
[cost-and-economic-choices.pdf](cost-and-economic-choices.pdf) (5 pages, 2026-12-10), built by
[calcs/cost_document.py](../calcs/cost_document.py), which runs the estimate itself.

From [calcs/cost_estimate.py](../calcs/cost_estimate.py), 2026-12-10, on the team's CAD of 2026-12-10. Each input has
a low and a high value. The low total takes every low input, the high total every high one, so the real cost should
fall inside the range, most likely near the middle. This is an estimate, not a quote (check).

**About $1,060–3,160 per pump, motor included.** That is the range for the talk. The presentation the team handed in
doesn't give it, on the slides or in their notes ([submission/](../submission/), [D51](decisions.md)).

| Line | Low | High | Share of the middle |
|---|---|---|---|
| Bought parts | $774 | $1,966 | 65% |
| Parts we make | $238 | $961 | 28% |
| Assembly and test | $35 | $120 | 4% |
| Scrap and rework | $14 | $108 | 3% |
| Tooling, spread over 35,000 pumps | $1.00 | $3.00 | 0% |
| **Cost per pump** | **$1,062** | **$3,158** | |

Without the motor: $593–$2,646. Without the motor and the coupling: $293–$1,226. The motor and the coupling together:
$769–$1,932, 64% of the middle. Middle of the range: $2,110.

What it means for the design:

- **Two bought parts set the cost.** The motor and the magnetic coupling are about two-thirds of it. The coupling
  alone spans $300–1,420, because KTR publishes no price. One quote from KTR would narrow the whole estimate more
  than any other number. The external catalog motor ([D33](decisions.md)) is the cheap part of that pair: about $470.
- **Tooling costs almost nothing per pump.** Three casting patterns and the machining fixtures come to $1–3 a pump
  over 35,000 pumps ([D18](decisions.md)). At 7,000 a year, sand casting the housing, cover and motor adapter needs
  no break-even argument.
- **Machining, not metal, is the made parts' cost.** Of the made parts' $238–961, the metal is $56–179 and the
  machining $152–672; nitriding and coating add $30–110. Fewer features and looser tolerances save money; a cheaper
  material barely does. The tolerance chart [below](#economic-levers) shows where.
- **The 17-4PH shaft's price doesn't matter.** Its bar costs $3.46–12, against $38–132 for the finished shaft. That
  bears out the reasoning of [D42](decisions.md): a dear material on a small part.
- **The rotor is the dearest small part**, $36–204, because of the wire-EDM slots and the nitriding.

### Parts we make

| Part | Material, form | Qty | Stock weight, lb | Metal, each | Machining, h | Extra operation | Each | Per pump | Work |
|---|---|---|---|---|---|---|---|---|---|
| 01 Housing | ductile iron, cast | 1 | 25.62 | $26–$77 | 0.50–1.00 | — | $51–$177 | $51–$177 | Bores, faces, ports, bolt holes |
| 02 Front Cover | ductile iron, cast | 1 | 9.86 | $9.86–$30 | 0.25–0.50 | — | $22–$80 | $22–$80 | Faces, O-ring groove, bolt holes |
| 13 Motor Adapter | gray iron, cast | 1 | 12.15 | $12–$36 | 0.30–0.60 | — | $27–$96 | $27–$96 | Pilots, faces, two bolt circles |
| 03 Front End Plate | gray iron, bar | 1 | 4.65 | $0.78–$2.70 | 0.30–0.60 | — | $16–$63 | $16–$63 | Ports, bushing bore, face lapped |
| 05 Rear End Plate | gray iron, bar | 1 | 4.65 | $0.78–$2.70 | 0.30–0.60 | — | $16–$63 | $16–$63 | Ports, bushing bore, face lapped |
| 04 Cam Ring | gray iron, bar | 1 | 2.92 | $0.49–$1.69 | 0.20–0.40 | — | $10–$42 | $10–$42 | Bored and honed |
| 06 Rotor | 4140, bar | 1 | 1.63 | $0.80–$3.67 | 0.50–1.50 | $10–$50 | $36–$204 | $36–$204 | Turned, slots wire EDM, ground; gas nitrided |
| 08 Shaft | 17-4PH, bar | 1 | 1.16 | $3.46–$12 | 0.30–0.60 | $20–$60 | $38–$132 | $38–$132 | Turned, keyways, ground; HVOF WC-Co journals |
| 07 Vane | carbon, bar | 7 | 0.01 | $0.08–$0.53 | 0.03–0.08 | — | $1.75–$8.87 | $12–$62 | Molded blank, ground (carbon supplier) |
| 09 Bushing | carbon, bar | 2 | 0.12 | $0.75–$5.02 | 0.08–0.17 | — | $4.91–$22 | $9.82–$43 | Molded blank, ground (carbon supplier) |
| **Total** | | | | | | | | **$238–$961** | |

### Bought parts

| Part | Qty | Price each | Per pump | Basis |
|---|---|---|---|---|
| Motor, WEG 00236ET3E56C-S | 1 | $469–$512 | $469–$512 | AutomationDirect and MRO Supply, 2026-12-08 |
| Magnetic coupling with can and both hubs (KTR MINEX-S SA 60/8 or equal) | 1 | $300–$1,420 | $300–$1,420 | No KTR price published. Low: a pump coupling listed at $300, torque not given. High: a 5 N·m coupling listed at ₹125,000 (check: ask KTR) |
| Socket head cap screws (items 20-22) | 20 | $0.10–$1.00 | $2.00–$20 | Estimate |
| Dowel pins (items 17, 18) | 3 | $0.20–$1.00 | $0.60–$3.00 | Estimate |
| Keys from key stock (items 15, 16) | 2 | $0.50–$2.00 | $1.00–$4.00 | Estimate |
| O-rings (items 19, 23) | 2 | $0.50–$3.00 | $1.00–$6.00 | Estimate |
| Hub nut and washer (items 24, 25) | 1 | $0.10–$0.50 | $0.10–$0.50 | Estimate |
| POE oil, thin coat at assembly (item 26) | 1 | $0.05–$0.50 | $0.05–$0.50 | Estimate |
| **Total** | | | **$774–$1,966** | |

### Inputs

| Input | Low | High | Basis |
|---|---|---|---|
| Part weights | — | — | Volume of each part in the 2026-12-10 STEP × a typical density (ductile iron 0.256, gray iron 0.260, 4140 0.284, 17-4PH 0.282, impregnated carbon 0.090 lb/in³) (check) |
| Casting weight | Finished weight × 1.15 | — | Machining stock (estimate) |
| Bar size | Smallest round bar holding the part, + 0.125 in on diameter and length | — | Turning, facing and cut-off (estimate) |
| Iron castings | $1.00/lb | $3.00/lb | Estimate. A Chinese foundry lists gray iron at about $0.54–0.59/lb; a US foundry costs more (check with a foundry) |
| Bar metal | Granta price per volume | 3 × Granta | Granta's price is for metal in bulk; distributor bar and cut-off cost more (estimate) |
| Shop rate | $50/h | $100/h | CNC lathe, US, 2026 (Fabcon); most parts are turned (check) |
| Machining hours | Per part, in the table | | Our estimates, not quotes (check) |
| Gas nitriding, rotor | $10 | $50 | Per part at high volume, from a supplier's guide (check) |
| HVOF WC-Co, shaft journals | $20 | $60 | Estimate. Spraying is fast; set-up, masking and grinding set the price (check) |
| Assembly and test | 1.0 h at $35/h | 2.0 h at $60/h | Assemble, pressure test, run test (estimate) |
| Scrap and rework | 5% | 10% | On made parts and assembly (estimate) |
| Tooling | $35,000 | $105,000 | Three patterns at $5,000–15,000 each, plus fixtures and gauges at $20,000–60,000 (estimate) |
| Rupee rate | 88 ₹/$ | — | For the one coupling price found in rupees (check) |

Sources are in [references.md](references.md#cost-estimate-sources). Prices are one-off catalog prices where one was
found. A quote at 7,000 a year would be lower, so the low end is not a floor.

### How it was checked

- **By hand (verification).** Housing, low end: 25.62 lb × $1.00/lb + 0.50 h × $50/h = $51, as in the table.
- **Against market prices (validation).** Catalog pumps sell for more than they cost to make, so they bound the
  estimate from above. A Fluid-o-Tech stainless rotary vane pump of 9.9 GPM, pump only and probably with a shaft seal,
  lists at $870.99. Our pump without the motor and the coupling costs $293–1,226: the top of that range is above
  what the Fluid-o-Tech pump sells for, so the high end is probably pessimistic and the real cost more likely sits in
  the lower half. An Oberdorfer 1 hp stainless magnetic-drive gear pump with its motor lists at $8,481.99, well
  above our $1,062–3,158. Both prices come from search summaries of Zoro listings; the pages refused automated
  reading (check).
- **Against the team's raw castings (2026-12-21).** The team's Onshape document, exported again after the course, models
  the three castings as cast ([raw castings](manufacturing.md#raw-castings-2026-12-21)). They weigh 1.320, 1.201 and
  1.075 times their machined parts, against the 1.15 assumed: the housing is heavier, the adapter lighter. With them,
  the cost per pump rises by $3.44 to $10.33, under 1% (`uv run calcs/casting_stock.py`). The estimate is left as it
  was. The CAD handed in changes no other input: it is the 2026-12-10 design, and `uv run calcs/cost_estimate.py` on it
  prints the same tables ([D51](decisions.md)).

## Economic levers

| Lever | Trade |
|---|---|
| Process choice per part | Tooling-heavy processes (PM, die casting) give low per-part cost but high fixed cost. At 7,000/yr the break-even must be checked per part, not assumed. |
| Vane layout ([D7](decisions.md), settled single-lobe in [D36](decisions.md)) | The balanced layout's non-circular ring costs more to make, but may let us use cheaper bearings and last longer. The round ring won. |
| Part count | Combining the pump body with a housing section or side plate, and integrating bearing seats, cuts machining and assembly. |
| Make vs. buy | Buying a standard motor, the magnetic coupling and the bearings is likely. PM rotors and rings may be bought from a PM supplier. |
| Material matching | Matched-expansion materials may cost more per kg but allow looser machining tolerances for the same leakage. |
| Tolerances | Cost climbs steeply as tolerances tighten. The GD&T lecture's chart (Woldman, [references.md](references.md#course-material)) gives approximate relative costs of 101% for rough machining (±0.030 in), 200% for standard machining (±0.005 in), 440% for fine machining (±0.001 in), 720% for very fine machining (±0.0005 in), 1,400% for fine grinding (±0.0002 in), 2,400% for very fine grinding (±0.0001 in) and 4,500% for lapping (±0.00005 in). The vanes (±0.0001 in) and the lapped end-plate faces sit at the expensive end, so they're where loosening a tolerance saves the most, if the stacks allow it ([manufacturing.md](manufacturing.md#tolerance-analysis)). |
| Reliability | At a 50,000 h MTBF ([D12](decisions.md)), about 175 of every 1,000 units in service fail each year. Each failure is a site visit to a basement. Warranty cost is a real line item, which justifies spending on wear life and infinite-life fatigue design. |
| Serviceability ([D13](decisions.md)–[D15](decisions.md)) | A bolted housing, isolation valves and a cartridge cost more up front. In return, a failure can be fixed with a wear kit instead of a new unit, and returned cores can be remanufactured and resold. Field repair vs. swap is settled per failure mode by life-cycle cost ([serviceability.md](serviceability.md#deciding-whats-worth-repairing-d14)). |
| Drive ([D33](decisions.md)) | A catalog motor in air replaces a refrigerant-rated motor and its terminal, and motor failures are fixed on site without refrigerant handling. The magnets and containment can add cost, and a metal can wastes some power as eddy-current heat. |
| Smallest practical pump ([D10](decisions.md)) | Less material, a smaller motor, lower power. The limit is the point where leakage makes a smaller pump inefficient. |

## Market and regulatory risk

Out of scope: the course is replacing R-134a in the assignment next year ([Q10](open-questions.md#answered)). A real
product would face the US AIM Act phase-down of R-134a (GWP ≈ 1,430), which shortens product life and changes
tooling amortization. That may be worth one sentence in the economics argument.
