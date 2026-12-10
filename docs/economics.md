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

The repo has no numbers yet for the parts we make. The plan was to cost them in aPriori 26 (in Citrix,
[D6](decisions.md#d6-tooling)) from the teammates' Onshape models. On 2026-12-10 aPriori was not working and the
professor cancelled the cost analysis ([requirements.md](requirements.md#course-guidance)). What is left:

- A **rough estimate of the cost per pump** for the talk. Bought parts (motor, magnetic coupling, O-rings, fasteners)
  use catalog prices or quotes. Made parts get a simple estimate: material weight × price, plus machining time × a
  shop rate. Mark it as an estimate.
- The **economic reasoning**, which is still graded: why each process, material and make-or-buy choice is the cheaper
  sound option at 7,000 a year ([levers](#economic-levers)).
- No cost comparison PDF: that deliverable was dropped.

Cite every source in [references.md](references.md).

The team's tracker (2026-12-03) marks the costing done: each made part (material, casting, machining, heat treat,
in aPriori or by hand), purchased parts, assembly and test labour, and a unit cost summary with make-or-buy notes.
Those numbers aren't in the repo yet ([references.md](references.md#team-files-not-in-the-repo)).

Purchased-part prices so far, at one-off distributor prices (a quote at 7,000/yr would be lower):

| Part | Model | Price each | Source |
|---|---|---|---|
| Motor ([D35](decisions.md)) | WEG 00236ET3E56C-S | about $448–526 | Distributor listings, 2026-12-01 ([references.md](references.md#motor-catalogs)) (check) |
| Motor, alternative | Baldor VEM3555 | about $1,075 | MRO Supply listing, 2026-12-01 (check) |

The final presentation states the predicted production cost per pump; a rough estimate is fine
([requirements.md](requirements.md#final-deliverables)). Each purchased part needs a vendor part number for its
drawing anyway, so catalog prices or quotes for those parts can feed the purchased-parts line directly.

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
