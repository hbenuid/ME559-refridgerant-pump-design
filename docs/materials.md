# Materials

Rubric: *ability to choose appropriate materials* (17.5%).

Every made part has a chosen material, decided on 2026-12-03 from the Granta screens ([below](#selection-in-granta))
and recorded as [D37–D44](decisions.md), summarized under [Current choices](#current-choices). The team's own picks
of 2026-11-30 are kept, with what changed, under [team's choices](#teams-choices-2026-11-30). Bought parts take the
maker's material. Candidates further down are the starting points the screens worked from; material properties are
typical values to confirm against a specific grade's data sheet.

A material comparison document (PDF) is one of the [final deliverables](requirements.md#final-deliverables). It is
[material-comparison.pdf](material-comparison.pdf) (11 pages, 2026-12-10), built from this file's Granta screens and
D37–D44 by [calcs/material_comparison.py](../calcs/material_comparison.py): for each made part, the candidates, their
Granta data, the deciding chart and why the choice won; then the bought parts, what was ruled out, and the check
against refrigerant machinery. Edit the script and rerun it, rather than editing the PDF.

## Current choices

First written 2026-11-05; the chosen materials updated 2026-12-03 ([D37–D44](decisions.md)). Each part follows the
same method: requirements become numeric limits in Granta, only materials sure
to pass are kept (whole-record rule, [D22](decisions.md)), the survivors are ranked on cost charts, and the result is
checked against what real refrigerant pumps and compressors use.

| Part | Leading choice | Why | Still open |
|---|---|---|---|
| Cam ring | Gray iron ASTM A48 Class 40, continuous-cast bar ([D40](decisions.md), 2026-12-03) | 2–9× harder than the carbon vanes, so the vanes wear and not the ring ([Stage 7](#ring-track-hardness-vs-price-stage-7)). Cheapest material passing every stack requirement, by 2–4× ([Stage 6](#ranking-fatigue-strength-vs-price-stage-6)). Graphite helps under boundary lubrication. Expands like the steel shaft (about 6–7 µstrain/°F), so clearances hold over −20 °F to 150 °F. Rotary refrigerant compressors use cast iron cylinders ([check](#check-against-refrigerant-pumps)). | — (if the vanes were ever steel, the ring track would need hardening) |
| Side plates | Gray iron ASTM A48 Class 40, continuous-cast bar ([D38](decisions.md), 2026-12-03) | Same reasons as the ring. Loads are mostly compressive with low alternating stress, so cost and wear decide. Bar has no porosity at the lapped sealing face. | — |
| Rotor | AISI 4140, quenched and tempered, gas nitrided to AMS 2759/6 ([D41](decisions.md), 2026-12-03) | Both gray iron and steel pass the stack screen and match its expansion; 4140 has about three times gray iron's fatigue strength for the 10¹⁰ slot load cycles ([rotor steel](#rotor-steel)). Nitriding gives the hard, galling-resistant faces. | The rotor stress estimate sets the margin on Granta's fatigue strength. |
| Vanes | Antimony-impregnated carbon-graphite ([D39](decisions.md), 2026-12-03) | Light, so a low tip force; the strongest and hardest carbon in Granta, and better against oil than the resin grades ([vane screen](#vane-screen-in-granta)). Carbon, filled polymer and tool steel are all used in real vane pumps; running oil-free favours carbon. The team's wear estimate argues for nitrided or PVD-coated steel on a hardened ring ([vane tip wear](functional-design.md#vane-tip-wear)), and the team expects to add a lubricant ([Q3](open-questions.md)). | Supplier grade and PV rating ([D23](decisions.md)); vane bending stress; settle oil ([Q3](open-questions.md)). |
| Housing | Ductile iron ASTM A536 60-40-18 ([D37](decisions.md), 2026-12-03) | Same price as gray iron (about 74–86 USD/ft³) with about 1.7× the yield strength and twice the toughness. The wall-cost and leak-before-break lines (2026-12-03) put ductile iron ahead of gray iron and every castable metal except cast steels, which cost more ([housing screen](#housing-screen-in-granta)). The common US grade; it replaces the low-temperature EN GJS 350-22-LT ([D25](decisions.md)). | Toughness at −20 °F isn't certified by A536 ([Q40](open-questions.md)). |
| Shaft | 17-4PH stainless H1025, HVOF WC-Co journals ([D42](decisions.md), 2026-12-03) | The strongest, toughest and most water-resistant of the shaft steels read in the [shaft screen](#shaft-screen-in-granta); about four times 4140's price per volume, on a small part. Steels have a true endurance limit, which a part loaded about 10¹⁰ times needs. | Cost per shaft in the rough cost estimate; coating spec on the drawing. |
| Containment can | Not chosen: 316 stainless or Hastelloy; carbon-fibre PEEK or ceramic | Holds the 300 psig design pressure ([D32](decisions.md)) inside the coupling's magnetic gap ([D33](decisions.md)). Metal is strong and simple but heats the liquid with eddy currents. Austenitic stainless is ruled out only in the stack. | [Q28](open-questions.md). |
| O-rings, bearings, motor, magnetic coupling | Set by the supplier | Purchased parts; compatibility with R-134a (and POE) is checked for the parts in the liquid. The motor runs in air ([D33](decisions.md)). O-rings in HNBR or neoprene, not FKM ([candidates](#candidates-by-component)). | Confirm against compatibility charts. |

### Team's choices (2026-11-30)

The tracker marks "Finalise the material for every part" done on 2026-11-30, and the manufacturing notes give the
materials of three parts ([references.md](references.md#received-2026-12-03)). Not all parts are named in the notes.
These are working choices until each is confirmed and recorded in [decisions.md](decisions.md).

| Part | Team's material | Against the leading choice above |
|---|---|---|
| 01 Housing | Ductile iron EN-GJS-350-22-LT (EN 1563) | The same ([D25](decisions.md)). Changed to ASTM A536 60-40-18 on 2026-12-03 ([D37](decisions.md)) |
| 02 Front cover | Ductile iron EN-GJS-350-22-LT, as the housing | A new part since the screen; matches the housing. Changed with it to A536 60-40-18 ([D37](decisions.md)) |
| 03/05 End plates | Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal) | The same family; sets the grade that was open. Confirmed 2026-12-03 ([D38](decisions.md)) |
| 04 Cam ring | Not in the notes | Set to gray iron A48 Class 40 bar, as the end plates, on 2026-12-03 ([D40](decisions.md)) |
| 06 Rotor | Steel, gas nitrided to AMS 2759/6 (grade not in the notes) | Steel, not gray iron: the fatigue-strength side of the rotor choice. Grade set to AISI 4140 on 2026-12-03 ([D41](decisions.md)) |
| 07 Vanes | Carbon-graphite (grade not in the notes) | One of the three candidates; suits oil-free running. Set to antimony-impregnated carbon on 2026-12-03 ([D39](decisions.md)) |
| 08 Shaft | 17-4PH stainless, H1025, with HVOF WC-Co coating | On the list ([D30](decisions.md)). The coating, presumably on the journals, gives a hard running surface for the carbon bushings (check). Confirmed 2026-12-03 ([D42](decisions.md)) |
| 09 Bushings | Carbon-graphite | The sleeve option of [D16](decisions.md), which the final design settles ([D51](decisions.md)). Set to antimony-impregnated carbon, the vanes' material, on 2026-12-03 ([D43](decisions.md)) |
| 11 Containment can | 316L stainless, bought with the coupling | Metal option of [Q28](open-questions.md), which stays open. Drawn on 2026-12-10 as KTR's SA 60/8 can, stainless 1.4571 (a titanium-stabilized 316) ([D49](decisions.md)) |
| 13 Motor adapter | Cast (material not in the notes) | Set to gray iron A48 Class 30, sand cast, on 2026-12-03 ([D44](decisions.md)) |
| O-rings | EPDM "per the spec", or HNBR, to confirm with the O-ring supplier; port fittings ordered in the same compound | EPDM is not on the candidate list below, which has HNBR and neoprene. Set to HNBR, Parker compound N1239-70, on 2026-12-10 ([D50](decisions.md)) |

**Bought parts (2026-12-03).** The motor (14), the inner and outer magnet hubs (10, 12), the containment can (11),
the socket head cap screws, both keys (15a rotor key, 15b hub key), the dowel pins and the O-rings are bought, so
their makers set the materials and Granta isn't used to choose them. What we specify when ordering: the parts that
sit in liquid R-134a (inner hub and its magnet covering, can, O-rings, dowels, both keys) must suit R-134a and any oil
([Q3](open-questions.md)); the can is rated for 300 psig ([D32](decisions.md)). Since 2026-12-10 the O-rings are HNBR
([D50](decisions.md)) and the keys are bought rounded, in the maker's 1008–1045 carbon steel ([D49](decisions.md)).

**Ruled out:**

| Material | Where | Why |
|---|---|---|
| Aluminium | Ring, rotor, side plates | Expands about twice as much as the steel shaft (about 12 against 6.5 µstrain/°F), opening clearances by about 0.003 in over the range ([thermal expansion](#thermal-expansion)). No true endurance limit. |
| Austenitic stainless | Ring, rotor, side plates | Expands about 9–10 µstrain/°F, also too far from the steel shaft. |
| Ceramics and glasses | All structural parts | Too brittle: fracture toughness below about 5 ksi·in^0.5 ([D23](decisions.md)). |
| Ni-Resist | Stack | Costs more than most steels and has less fatigue strength ([Stage 6](#ranking-fatigue-strength-vs-price-stage-6)). |
| Cast lead and magnesium | Housing | Lead is weak and toxic; magnesium corrodes and is kept away from halogenated refrigerants ([D31](decisions.md)). |

## What every material must satisfy

- **Compatibility with R-134a**, and with POE oil if oil is present ([Q3](open-questions.md)). This covers swelling,
  extraction and chemical attack. The motor is outside ([D33](decisions.md)), so this applies to the coupling's
  encapsulated inner rotor and the containment can rather than to motor insulation.
- **The −20 °F to 150 °F range**, including toughness at −20 °F and expansion over 170 °F.
- **Wear in a fluid thinner than water**, under boundary lubrication. This affects vanes, ring, side plates and
  bearings most.
- **Matched expansion** between the rotor, ring and side plates, so clearances hold across the range.
- **Cleanliness and dryness**: no porous materials that hold moisture or contaminants unless they are sealed.
  Moisture plus POE oil makes acid in refrigerant systems.
- **Fatigue**: rotating parts see about 10¹⁰ load cycles ([functional-design.md](functional-design.md#fatigue)), so
  cyclically loaded parts need materials designed for infinite life (see [below](#fatigue)).
- **Volume and cost**: 7,000 units/yr (see [economics.md](economics.md)).
- **Separable for recycling**: avoid bonding or potting dissimilar materials, and mark major parts by material
  ([serviceability.md](serviceability.md)).

What helps: dry R-134a is clean, not corrosive to common metals, and not an electrolyte
([requirements.md](requirements.md#r-134a-as-a-pumped-liquid)). Corrosion resistance doesn't force stainless steel,
and dissimilar metals can be paired without galvanic corrosion. Cost and fatigue can drive the choice instead.

## Selection method

Ashby's method, which Granta EduPack is built around ([D21](decisions.md)). For each group of parts:

1. **Translate** the requirements into a function, constraints (pass/fail), an objective (what to minimize or
   maximize) and free variables.
2. **Screen**: remove every material that fails a constraint (Granta's Limit and Tree stages).
3. **Rank** the survivors on property charts or a performance index (Chart/Index stage). Keep the top 3–5.
4. **Gather what Granta doesn't hold**: compatibility with R-134a and POE, wear under boundary lubrication in a fluid
   thinner than water, what comparable products use, and supplier availability.
5. **Check in the models** ([functional-design.md](functional-design.md#modeling-plan)): expansion → clearance change
   → leakage; density → vane tip force → wear; fatigue strength → corrected endurance limit → safety factor. If a
   check fails, tighten that constraint and screen again.
6. **Pair with a process and cost it.** Material and process go together (PM steel with powder metallurgy, gray iron
   with sand casting). Granta's Part Cost Estimator at 7,000/yr over 35,000 units ([D18](decisions.md)) compares
   the candidates during screening. The final part costs were to come from aPriori; since 2026-12-10 a rough hand
   estimate replaces it ([economics.md](economics.md#cost-model-structure)).
7. **Record** each group's choice in [decisions.md](decisions.md): constraints, chart, finalists, choice and reason.

### Part groups

Parts that constrain each other are chosen together, and effort scales with how much the part matters.

| Group | Parts | Why together | Treatment |
|---|---|---|---|
| A. Pumping stack | Ring, rotor, side plates | Matched expansion holds the running clearances, which set leakage | Full method, done first |
| B. Vanes | Vanes | Wear pair with the ring | Full method |
| C. Housing | Bolted housing sections | Pressure boundary and the largest casting | Full method |
| D. Shaft | Shaft, journals | Rotating fatigue | A standard steel plus a fatigue check |
| E. Standard parts | Bolts, dowels, keys | Standard answers | One line each |
| F. Purchased parts | O-rings, bearings, motor, magnetic coupling, valves | The supplier sets the material | Cite the source and check R-134a/POE compatibility |

### Spec for each group

| Group | Function | Constraints | Objective | Ranking |
|---|---|---|---|---|
| A. Stack | Hold the running clearances; carry vane contact on the ring | −20 °F to 150 °F; expansion matched across the stack; grindable to a fine finish; dimensionally stable; endurance limit (rotor); hard ring track; R-134a/POE compatible | Minimum cost | Expansion vs. price per unit volume; hardness vs. price |
| B. Vanes | Slide in the slot and seal at the tip | Wear in a thin fluid; fatigue at about 10¹⁰ cycles; stable at 150 °F | Low density: centrifugal tip force scales with it, and tip force drives wear | Fatigue strength vs. density |
| C. Housing | Contain the 300 psig design pressure ([D32](decisions.md)), plus any code factor ([Q7](open-questions.md)) | Toughness at −20 °F; castable; machinable | Minimum cost (mass doesn't matter in a basement) | Minimize C_m·ρ/σ_y (wall t = pR/σ); leak-before-break K_IC²/σ_y |
| D. Shaft | Carry torque and bending | Endurance limit; hardenable journals | Minimum cost | Screen only |

A sand-cast housing wall is often set by the minimum castable thickness rather than by pressure. In that case price
per unit volume matters more than the index.

**How closely the stack has to match.** Axial clearance is the ring width minus the rotor length, and the rotor runs
inside the ring, so the ring and rotor matter most. The side plates matter at their clamped faces and bores. Each
1 µstrain/°F of mismatch shifts the 3.1 in diameter by 1 × 10⁻⁶ × 3.1 × 170 ≈ 0.0005 in over the range, and a 1 in
rotor length by about 0.0002 in. The allowed mismatch comes from the clearance budget, which the leakage model will
set ([Q2](open-questions.md)). Until then, the placeholder is within about 1 µstrain/°F of each other. That leaves two
consistent families: ferrous (irons and steels, about 6–7 µstrain/°F) or all carbon-graphite (about 2–3). Bronze side
plates (about 10) sit outside the ferrous band; check what that does at the clamped faces before ruling bronze out.

## Candidates by component

| Component | Candidates | Notes |
|---|---|---|
| Cam ring | Gray cast iron; hardened alloy steel; powder-metal (PM) steel; carbon-graphite insert | Gray iron's graphite helps under boundary lubrication and it damps vibration. Hardness and finish matter more than bulk strength. |
| Rotor | PM steel; gray cast iron; carbon-graphite | Expansion should match the ring and side plates. PM can form the slots near net shape. |
| Vanes | Carbon-graphite; filled PEEK (carbon/PTFE/graphite); tool steel | Rotary vane pumps for water and other thin fluids commonly pair carbon-graphite vanes and rotors with brass or stainless housings, which makes them a useful analog to research. Steel vanes are the norm in oil hydraulics but rely on an oil film. |
| Side / port plates | Gray cast iron; bronze; carbon-graphite faced | These form the axial clearance, the largest leak path. |
| Bearings | Carbon-graphite sleeve; silicon carbide sleeve; rolling-element (steel or hybrid ceramic) | Product-lubricated in liquid R-134a. Load depends on the vane layout trade ([functional-design.md](functional-design.md#vane-layout-trade-study)). |
| Shaft | Alloy steel (e.g. 4140); martensitic or precipitation-hardening stainless | Carries the coupling's inner magnet rotor; bearing journals may need hardening or a sleeve. |
| Housing (pump body) | Gray cast iron; cast aluminium | Aluminium is lighter but expands about twice as much as iron or steel (see below). |
| Housing sections | Gray cast iron; ductile iron; cast aluminium | Bolted sections with O-ring joints ([D13](decisions.md)). It is a pressure boundary, designed for 300 psig ([D32](decisions.md)). Ductile iron gives more toughness at −20 °F. |
| Isolation valves | Purchased refrigeration service valves (brass or steel bodies) | Must be compatible with R-134a and rated for the design pressure. |
| Containment can | 316 stainless; Hastelloy C; carbon-fibre PEEK; ceramic (zirconia) | Holds 300 psig in the magnetic gap. Metal cans heat the liquid with eddy currents; non-metallic cans don't ([Q28](open-questions.md)). |
| Magnetic coupling | Purchased: neodymium or samarium-cobalt magnets, the inner rotor encapsulated (stainless sleeve or polymer) | Only the encapsulated inner rotor sits in R-134a ([D33](decisions.md)). The motor runs in air, so no hermetic terminal or refrigerant-rated insulation is needed. |
| O-rings / static seals | HNBR, neoprene (CR) | Housing joints and cartridge seals; replaced at every service. FKM (Viton) is commonly listed as not recommended for R-134a. Check the compatibility chart for both R-134a and the oil. |

## Viable material families

| Family | Viable? | Where | Comparable pumps |
|---|---|---|---|
| Cast irons (gray, ductile) | Yes | Ring, rotor, side plates, housing | LPG sliding-vane pumps: gray iron liner and side discs, ductile iron rotor and casing. Rotary refrigerant compressors: gray iron cylinder. |
| Steels (carbon, alloy, tool, martensitic stainless) | Yes | Rotor, shaft, steel vanes | Rotary refrigerant compressors: high-speed tool steel vanes, often nitrided or coated, running on cast iron |
| Carbon-graphite | Yes | Vanes, bearings, or an all-carbon stack | Water vane pumps (e.g. Procon): carbon-graphite vanes, liner and bearings |
| Engineering polymers (filled PEEK and similar) | Vanes only | Vanes | LPG sliding-vane pumps use proprietary non-metallic vanes |
| Aluminium, bronze | Not in the stack: they don't match a ferrous stack, shaft or steel vanes, and an all-aluminium stack fails on fatigue (no endurance limit at 10¹⁰ cycles) and on wear (soft ring track) unless coated | Housing (aluminium); bushings or side-plate faces (bronze) | Water vane pumps: brass housings |
| Elastomers | Seals only | O-rings (purchased) | — |
| Technical ceramics (SiC) | Bearings only | Sleeve bearings (purchased) | — |
| Foams, natural materials, glasses, fibre composites | No | — | — |

For the pumping stack this leaves cast irons, steels and carbon-graphite, which matches the two expansion families
([above](#spec-for-each-group)). The closest analog, the LPG sliding-vane pump, moves a thin volatile liquid like ours
with an all-iron stack and non-metallic vanes. Sources are in [references.md](references.md).

## Selection in Granta

Granta EduPack 2026 R1, run through the university's Citrix virtual apps. The settings below are enough to repeat the
screen.

| Setting | Value |
|---|---|
| Database | Level 3, for grade-level data (fatigue strength, fracture toughness, expansion) |
| Select from | MaterialUniverse: All materials (4,392 records) |
| Units | US: °F, µstrain/°F, USD/ft³ |
| Project files | `pump-stack.ces`, `pump-vanes.ces`, `pump-housing.ces` and `pump-shaft.ces` in `X:\ME559`, on the personal X: network drive (not in this repo). The Citrix desktop doesn't keep Documents between sessions: the first save there was gone on 2026-11-05. |
| Exported results | [data/granta/](../data/granta/), one tab-separated file per project, copied from Granta's Pass/Fail table on 2026-11-05 with the current settings. Each row is one of the 4,392 records: its name, how many stages it passed, and Pass or Fail for each stage. A chart stage fails a record only when it lacks data for an axis. |

### Approach

Every requirement that can be written as a number goes in as a Limit stage, set to pass only on the **whole record**
([D22](decisions.md)). No material families are picked by hand. Whatever unsuitable material still passes points to a
requirement that hasn't been entered yet, which then becomes the next stage. Requirements Granta can't filter
(compatibility with R-134a and POE, wear in a thin fluid) are judged by hand on the shortlist.

**How Granta treats ranges.** Granta stores most properties as a range, and each stage has a "Pass when" setting
(stage Settings → Pass when) with two options ([Ansys help](references.md)):

- **Any part of record within selection** (Granta's default): a record passes if any part of its range is inside the
  limit.
- **Whole record within selection** (used here): the whole range must be inside the limit, so a material passes only
  if it is sure to meet the requirement.

### Stages

Project `pump-stack`, built 2026-11-03 and rebuilt on 2026-11-05 with the same pass counts. Later on 2026-11-05 the
expansion cap went from 7.5 to 7.6 µstrain/°F ([D29](decisions.md)); the table shows the current settings.

| Stage | Type | Settings | Pass when | Pass |
|---|---|---|---|---|
| 1 | Limit | Thermal properties. Maximum service temperature: minimum 150 °F. Minimum service temperature: maximum −20 °F. Logic AND. | Whole record | 2,866 of 4,392 |
| 2 | Limit | Price per unit volume: maximum 1,500 USD/ft³. Thermal expansion coefficient: maximum 7.6 µstrain/°F. Logic AND. | Whole record | 458 of 4,392 (434 at 7.5) |
| 3 | Chart | Y: Fracture toughness (ksi·in^0.5), logarithmic, autoscale. X: Price per unit volume (USD/ft³), logarithmic, autoscale. No selection box. | — | 458 of 4,392 |
| 4 | Limit | Impact & fracture properties. Fracture toughness: minimum 10 ksi·in^0.5. | Whole record | 316 of 4,392 (293 at 7.5) |
| 5 | Limit | Mechanical properties. Hardness - Vickers: minimum 100 HV. | Whole record | 305 of 4,392 (282 at 7.5) |
| 6 | Chart | Y: Fatigue strength at 10⁷ cycles (ksi), logarithmic, autoscale. X: Price per unit volume (USD/ft³), logarithmic, autoscale. No selection line yet. | — | 305 of 4,392 |
| 7 | Chart | Added 2026-12-03. Y: Hardness - Vickers (HV). X: Price per unit volume (USD/ft³). Both logarithmic, autoscale ([below](#ring-track-hardness-vs-price-stage-7)). | — | 305 of 4,392 |

Notes:

- **Stage 1** uses the brief's range with no margin for heat inside the housing ([Q22](open-questions.md)). With "whole record" it
  passes 2,866 materials; Granta's default would pass 3,757. Ductile iron EN GJS 400-18-LT drops out here: its minimum
  service temperature is −193 to 14 °F, so it isn't sure to work at −20 °F.
- **Price is per unit volume**, not per pound. The 3.1 in rotor fixes the stack's size, so material cost is volume ×
  price per volume.
- **The expansion cap** is set by the steel shaft, about 6.5 µstrain/°F, running through the rotor
  ([thresholds](#stack-thresholds)). At 7.5 it removed AISI 4140, whose listed range is 6.39–7.5, so it was raised to
  7.6 ([D29](decisions.md)).
- **What 7.6 adds**: 23 records pass all stages that failed at 7.5, all steels. AISI 4140 (annealed, normalized,
  tempered at 425, 540 and 650 °C), 41L40, 5140, 5150, 81B45, the free-machining carbon steels 1137 and 1141, and the
  duplex stainless LDX2101. Nothing that passed at 7.5 drops out. The family breakdowns below were taken at 7.5; the
  23 steels are the only difference.

### What survives Stages 1 and 2

The 434 records, copied out of Granta's results list and sorted by family:

| Family | Records | Notes |
|---|---|---|
| Low-alloy and alloy steels | 104 | AISI 41xx, 43xx, 86xx and similar, in several heat treatments |
| Tool steels | 49 | |
| Martensitic stainless | 35 | Includes AISI 410, 416, 420, 440C and cast CA-15, CA-40, CA-6NM |
| Carbon steels | 34 | AISI 10xx and 11xx, and cast SA216 WCC |
| Sheet and wire steels | 26 | HSLA, dual phase, TRIP and similar; sheet forms, not stock for a rotor |
| Ferritic stainless | 17 | |
| Structural steels | 8 | |
| Gray cast iron | 6 | EN GJL 100 to 350 |
| Austenitic ductile iron (Ni-Resist) | 4 | EN GJSA XNi35 and similar |
| Pure and wrought iron | 3 | |
| Superferritic stainless (listed as duplex) | 3 | |
| Lanthanum | 1 | A reactive rare-earth metal |
| Carbon and graphite | 28 | Includes "Resin impregnated carbon" and "Carbon/resin", the type used for pump vanes and liners |
| Glasses | 45 | |
| Concrete, brick and stone | 20 | |
| Foams | 14 | |
| Technical ceramics | 13 | Alumina 85–90%, mullite, steatite, cordierite, porcelain |
| Glass ceramics | 9 | |
| Polymer composites | 9 | Carbon- or glass-fibre filled; low expansion along the fibres |
| Fibres | 6 | Asbestos, E-glass, silica |

Notes:

- **What "whole record" removed** compared with the first pass: every ordinary ductile iron (EN GJS) grade
  (GJS 400-18-LT on temperature; the others not checked, but most likely the same); the cast austenitic stainless records; and dense silicon
  carbide.
- **Unsuitable materials still pass**: about 100 records of glass, concrete, stone, foam, fibre and brittle ceramic.
  They are cheap, expand little and survive the temperature range, but they crack or crumble. Nothing entered so far
  says the part must not crack.

The Stage 3 chart shows the missing requirement. Colours are material families, matching the icons in the results
list; grey has been filtered out:

| Family (colour) | Fracture toughness (ksi·in^0.5, read from chart) |
|---|---|
| Irons and steels (teal) | About 10 to 150 |
| Ceramics, including carbon and graphite (yellow); glasses (magenta); concrete and stone (olive); fibres such as asbestos (black) | About 0.3 to 5 |
| Foams (green) | About 0.01 to 0.1 |
| A few polymers (blue) and non-ferrous metals (red) | Scattered, about 3 to 30 |

Between about 5 and 10 ksi·in^0.5 there is almost nothing. A minimum fracture toughness in that gap separates the
metals from the brittle materials. It would also remove carbon-graphite, which runs in real vane pumps at low loads, so
carbon needs its own route rather than being lost to a filter meant for metals.

### What survives Stage 4

Stage 4 sets the minimum at 10 ksi·in^0.5, in the gap. Before and after, from the copied results lists:

| Family | After Stage 2 | After Stage 4 |
|---|---|---|
| Low-alloy and alloy steels | 104 | 103 |
| Tool steels | 49 | 49 |
| Martensitic stainless | 35 | 35 |
| Carbon steels | 34 | 34 |
| Sheet and wire steels | 26 | 26 |
| Ferritic and superferritic stainless | 20 | 20 |
| Structural steels | 8 | 8 |
| Gray cast iron | 6 | 6 |
| Austenitic ductile iron (Ni-Resist) | 4 | 4 |
| Pure and wrought iron | 3 | 3 |
| Lanthanum | 1 | 1 |
| Polymer composites | 9 | 4 |
| Carbon and graphite | 28 | 0 |
| Glasses, glass ceramics, technical ceramics | 67 | 0 |
| Concrete, brick, stone, foams, fibres | 40 | 0 |
| **Total** | **434** | **293** |

- **Every brittle material is gone**, and so is carbon-graphite, as expected. The all-carbon stack is judged from
  supplier data instead ([D23](decisions.md)).
- **The only metal removed** is AISI 52100 in the annealed condition, whose toughness range presumably dips below 10.
- **Five unsuitable records remain**: lanthanum (a reactive rare-earth metal) and four fibre-filled polymers (PA66 with
  30% carbon fibre, PPA with 60% glass fibre, an FR-5 epoxy/glass laminate and a unidirectional epoxy/carbon
  laminate). They point to one more missing requirement: the ring track and rotor faces have to resist sliding wear,
  which these soft materials can't.

### What survives Stage 5

Stage 5 sets a hardness floor of 100 HV. Every sliding surface needs at least this, whatever the vane material; a ring
running against steel vanes would need far more, which waits for the vane choice. It removed 11 records:

- The four fibre-filled polymers and lanthanum, as intended.
- The softest metals, none of which would be used for a wear surface: gray iron EN GJL 100, AISI 1010 annealed, cast
  SA216 WCC annealed, a drawing-quality sheet steel and two commercially pure irons.

The 282 that pass are all irons and steels:

| Family | Records |
|---|---|
| Low-alloy and alloy steels | 103 |
| Tool steels | 49 |
| Martensitic stainless | 35 |
| Carbon steels | 32 |
| Sheet and wire steels | 25 |
| Ferritic and superferritic stainless | 20 |
| Structural steels | 8 |
| Gray cast iron (EN GJL 150, 200, 250, 300, 350) | 5 |
| Austenitic ductile iron (Ni-Resist) | 4 |
| Wrought iron | 1 |

No unsuitable family is left, so the screen now does what the Tree stage of the first pass did by hand. From here the
choice is between grades, on cost, wear pairing with the vanes, machinability and fatigue.

### Ranking: fatigue strength vs. price (Stage 6)

All 282 have fatigue data, so the chart drops none. Points identified by hovering; values read off the log axes, so
roughly ±20%:

| Record | Price per volume (USD/ft³) | Fatigue strength at 10⁷ cycles (ksi) |
|---|---|---|
| Gray cast iron (EN GJL 150–350; GJL 300 hovered) | About 75–100 | About 6–20 |
| Bake hardening sheet steel YS260 | About 250 | About 23 |
| Carbon steel AISI 1015, normalized | About 210 | About 35 |
| Martensitic stainless AISI 440B, tempered (top of the cluster) | About 350 | About 105 |
| Martensitic stainless AISI 414, intermediate temper | About 500 | About 60 |
| Tool steel AISI S5, tempered at 205 °C | About 850 | About 90 |
| Ni-Resist EN GJSA XNi35 | About 1,200 | About 27 |
| Patented steel wire (black point, clicked) | 227–348 | 377–392 |

What the ranking shows:

- **The highest point is a wire product.** Patented steel wire passes every stage and sits far above the cluster,
  and AISI 431 wire also passes. Nothing in the screen tests product form, and a ring, rotor or plate can't be made
  from wire, so these records are ignored here.
- **Gray iron is the cheapest material by a factor of 2–4** and has the lowest fatigue strength. Its datasheet value
  for GJL 250 is 10.4–19.6 ksi at 75–87 USD/ft³ ([below](#datasheet-values)).
- **Steels buy fatigue strength roughly in proportion to price.** Fatigue strength per dollar (a line of slope 1 on
  this chart) is about 0.15–0.2 ksi per USD/ft³ for gray iron and carbon steel, and about 0.3 for the best martensitic
  stainless. Material price isn't the whole cost: machining and heat treatment add to the steels.
- **Ni-Resist is dominated**: it costs more than almost every steel and has less fatigue strength than the carbon
  steels. Its low expansion isn't needed in a ferrous stack, so it drops out on this ranking.
- **Per part**: the ring and side plates carry mostly compressive contact and low alternating stress, so cost and wear
  decide, and gray iron fits. The rotor carries vane-slot bending and torque for about 10¹⁰ cycles, so its choice
  waits for a stress estimate, which sets a horizontal line on this chart. A steel rotor in a gray iron ring matches
  in expansion (about 6.5 against 6.1–7.2 µstrain/°F).

**Labels added (2026-12-03):** gray iron GJL 250 and GJL 300, and AISI 4140 oil quenched and tempered at 650 °C, for
the end plate, cam ring and rotor choices.

![Stage 6, fatigue strength vs. price, with gray iron and 4140 labelled](figures/granta/stack-stage6-fatigue-vs-price.png)

### Ring track hardness vs. price (Stage 7)

Added on 2026-12-03 for the cam ring, whose bore is the vane track. Stage 7 is a chart of Hardness - Vickers (HV)
against price per unit volume (USD/ft³), both logarithmic, autoscale, with all 305 survivors of Stages 1–5. Labelled:
gray iron GJL 300, AISI 4140 tempered at 650 °C, and the vane material, metal-impregnated carbon
([D39](decisions.md)), which fails the stack screen and shows grey.

![Stage 7, hardness vs. price, with gray iron, 4140 and the vane carbon labelled](figures/granta/stack-stage7-hardness-vs-price.png)

Gray iron records from the datasheets ([screenshots](figures/granta/datasheet-gray-iron-gjl250.png),
[hardness](figures/granta/datasheet-gray-iron-gjl250-hardness.png)):

| Granta record | UNS (from Granta) | Tensile strength (ksi) | Hardness (HV) | Fatigue strength at 10⁷ cycles (ksi) | Price per volume (USD/ft³) | Galling resistance | Machining speed (sfm) |
|---|---|---|---|---|---|---|---|
| Cast iron, gray, EN GJL 250 | F12801 | 36.3–43.5 | 152–285 | 10.4–19.6 | 75–86.9 * | Excellent | 83 |
| Cast iron, gray, EN GJL 300 | F13101 | 43.5–58 | 171–285 | 12.3–22.9 | 110–126 * | Excellent | 90 |
| Metal impregnated carbon (vane) | — | 1.74–5.22 * | 30–90 | 2.44–2.85 * | 940–2,110 * | — | — |

What it shows:

- **GJL 250 is the Granta record for ASTM A48 Class 40.** Its UNS number, F12801, is the one ASTM A48 Class 40
  carries (check), and its tensile range brackets Class 40's 40 ksi. GJL 300 (F13101) matches Class 45.
- **The ring is 2–9 times harder than the vane** (152–285 against 30–90 HV). With a soft carbon vane on a harder
  iron track, the vane is the part that wears, and it is the cheap, replaceable one
  ([serviceability.md](serviceability.md)). A steel vane (M2, 700–840 HV) would be harder than the iron and wear the
  track instead, which is why steel vanes would need a hardened ring.
- **Gray iron is in the cheapest, hard-enough corner.** Only 4140 and other steels reach higher hardness, at three
  times the price or more. Granta rates gray iron's galling resistance Excellent, the graphite effect noted for the
  side plates.
- **GJL 300 buys a little strength and hardness for about 40% more per volume.** The ring's loads are mostly
  compressive, so that strength isn't needed.

### Rotor steel

Read on 2026-12-03 for the 06 Rotor, which the team makes in steel, gas nitrided to AMS 2759/6
([process routes](manufacturing.md#other-made-parts)). Granta has no record for AMS 2759/6's usual "Nitralloy"
grades; searching "nitriding" finds two European nitriding steels, 24CrMo13-6 and 40CrMoV13-9. The 4140 record is
the 650 °C temper, the one labelled on Stages 6 and 7 ([datasheet](figures/granta/datasheet-4140-tempered-650c.png)).

| Granta record | Yield strength (ksi) | Hardness (HV) | Fatigue strength at 10⁷ cycles (ksi) | Fracture toughness (ksi·in^0.5) | Expansion (µstrain/°F) | Price per volume (USD/ft³) | Machining speed (sfm) |
|---|---|---|---|---|---|---|---|
| AISI 4140, oil quenched & tempered at 650 °C (UNS G41400) | 86.3–104 | 210–260 | 47.3–55 * | 45.5–72.8 * | 6.39–7.5 | 241–368 * | 70 |
| 40CrMoV13-9, quenched & tempered (EN nitriding steel) | 109–117 | 270–303 * | 76.9 | 19.1–142 * | 6.17–7.22 | 297–428 * | 49.9 |
| Gray iron EN GJL 250 (for comparison) | 23.5–28.3 | 152–285 | 10.4–19.6 | 14.6–18.2 * | 6.11–7.22 | 75–86.9 * | 83 |

What it shows:

- **4140 has about three times gray iron's fatigue strength** (47–55 against 10–20 ksi) at about three to four times
  the price per volume. The rotor's vane slots are bent once per revolution, about 10¹⁰ times in its life, so this
  is where the extra strength goes.
- **It expands like the gray iron ring and plates** (6.39–7.5 against 6.11–7.22 µstrain/°F, 6.51 at 73 °F), so the
  rotor-to-plate side gap holds over the temperature range ([D29](decisions.md)).
- **The 650 °C temper is hotter than gas nitriding** (about 500–550 °C, check), so the core keeps its strength
  through the nitriding cycle. Granta gives this temper 210–260 HV, roughly 20–25 HRC; the nitrided case is much
  harder but isn't in the record.
- **The nitriding steel is stronger** (76.9 ksi fatigue) for about 20% more per volume, but it is a European grade,
  machines about 30% slower, and is not stocked like 4140 in the US.
- Granta lists 4140 for "heavy duty shafts, connecting rods, high tensile bolts", and rates its galling resistance
  Acceptable, against gray iron's Excellent: the reason the rotor is nitrided and runs against iron plates.

### Check against refrigerant pumps

How the screen's answer compares with what refrigerant machinery is made of
([references](references.md)):

| Part | Liquid refrigerant pumps (ammonia, HFC) | Rotary vane refrigerant compressors | Screen result |
|---|---|---|---|
| Ring / cylinder | — (mostly centrifugal) | Cast iron cylinder; sintered iron liner in aluminium automotive bodies | Gray iron passes ✓ |
| Side plates | — | Cast iron, matched to the rotor | Gray iron passes ✓ |
| Rotor / impeller | Cast iron impeller | Cast iron or steel rotor | Steel and gray iron pass ✓ |
| Vanes | — | Tool steel (often nitrided or coated), nodular iron, sintered iron | Tool steels pass; sintered iron has no record |
| Casing / housing | Ductile iron (low-temperature grades) or cast steel; canned-motor pumps rated to −60 °F | Cast iron or aluminium | **Ductile iron removed** (Stage 1) |
| Shaft | 304 stainless | Hardened steel | Shaft isn't screened here (group D) |

So the stack result matches practice: gray iron ring and side plates, iron or steel rotor. Two gaps:

- **Ductile iron** is a standard refrigerant pump material at low temperature, yet every ordinary grade fails Granta's
  −20 °F rating on the whole-record rule. Low-temperature grades (e.g. EN GJS 350-22-LT) are what industry uses, so
  ductile iron should come back for the rotor and housing on that evidence. For the housing it does, as a documented
  exception ([D25](decisions.md)).
- **Sintered (PM) iron and steel**, used for vanes and liners, have no material record in Level 3.

Most of the 282 are not standard for these parts: sheet and structural steels, ferritic stainless, Ni-Resist, and tool
steels anywhere but the vanes.

### Stack thresholds

All pass/fail filters go in before any datasheet lookups; datasheets are only for the finalists.

| Filter | Value | Why | Status |
|---|---|---|---|
| Service temperature | −20 °F to 150 °F | The brief | Applied (Stage 1) |
| Thermal expansion coefficient | ≤ 7.6 µstrain/°F (7.5 until [D29](decisions.md)) | The steel shaft (about 6.5) runs through the rotor, so the stack can't expand much more than steel. Removes aluminium (about 12) and austenitic stainless (about 9–10). 7.6 rather than 7.5 so AISI 4140 (6.39–7.5) passes. | Applied (Stage 2) |
| Price per unit volume | ≤ 1,500 USD/ft³ | About 18× cast iron, generous at 7,000/yr | Applied (Stage 2) |
| Fracture toughness | ≥ 10 ksi·in^0.5 | The chart shows a gap between about 5 and 10 ksi·in^0.5. A minimum there removes glasses, ceramics, concrete and foams, and also carbon-graphite. | Applied (Stage 4) |
| Fatigue strength at 10⁷ cycles | — | Needs the vane and rotor stress estimate first | Deferred |
| Hardness | ≥ 100 HV | A floor for any sliding surface. Steel vanes would need a much harder ring; that waits for the vane choice. | Applied (Stage 5) |

### First pass (2026-10-29, superseded)

The first screen wasn't saved in Granta, and it differed from the one above in two ways: it used Granta's default
"any part of record" rule, and a Tree stage that picked seven families by hand (ferrous, aluminium, titanium, and
carbon, carbide, nitride and oxide ceramics). That left 548 materials, including four cast austenitic stainless
records whose expansion ranges presumably dip under 7.5 µstrain/°F. Its findings that still hold:

- **Three expansion tiers.** On an expansion vs. price chart, irons and steels sit at about 6 µstrain/°F, graphite at
  about 2.3 and cast aluminium at about 12. Mixing tiers costs 0.002–0.003 in on the 3.1 in diameter over 170 °F, far
  outside the placeholder budget of 1 µstrain/°F. So the stack is all ferrous or all carbon. Gray iron, ductile iron
  and steel match each other.
- **Pump-grade carbon is only generic in Level 3.** Searching "graphite" found bulk graphites; the 2026-11-03 results
  list also shows generic "Resin impregnated carbon" and "Carbon/resin" records. Specific resin- or metal-impregnated
  grades still need supplier data (selection step 4).
- **No PM steel record.** Searching "sinter" and "powder" turned up sintered ceramics, magnet alloys and metal-matrix
  composites but no PM steel. Powder metallurgy is listed as a process (ProcessUniverse), not a material. PM ferrous
  parts should expand like wrought steel; confirm with supplier data.
- **Price removed titanium but not the ceramics:** silicon carbide and some aluminas cost under 1,500 USD/ft³.
- **Housing toughness**: EN 1563 impact-tests GJS 400-18-LT at −20 °C (−4 °F) and GJS 350-22-LT at −40 °C, so only
  the 350 grade is tested below our −20 °F (−29 °C) (verify against the standard). Settled in [D25](decisions.md).

### Datasheet values

From the Granta datasheets. A `*` in Granta marks an estimated value.

| Granta record | Expansion (µstrain/°F) | Price (USD/lb) | Price per volume (USD/ft³) | Hardness (HV) | Fatigue strength at 10⁷ cycles (ksi) | Fracture toughness (ksi·in^0.5) | Min. service temp. (°F) |
|---|---|---|---|---|---|---|---|
| Cast iron, gray, flake graphite, EN GJL 250 | 6.11–7.22 (4.99 at 73.4 °F) | 0.168–0.192 * | 75–86.9 * | 152–285 | 10.4–19.6 | 14.6–18.2 * | −238 to −58 |
| Cast iron, nodular graphite, EN GJS 400 18 LT | 5.56–6.94 | 0.168–0.192 * | 74.2–85.8 * | 135–150 | 28.3–29.2 | 30–49.1 | −193 to 14 |

- Gray and ductile iron cost the same per volume. Ductile iron has about twice the fatigue strength and toughness;
  gray iron is harder and its graphite flakes help under boundary lubrication.
- Gray iron's datasheet also gives expansion against temperature: 4.99 µstrain/°F at 73.4 °F. The headline range
  covers a wider temperature span, so compare materials on the headline values and use the temperature curve for
  the clearance calculation.
- GJS 400-18-LT fails Stage 1 under "whole record", and no other ordinary ductile iron grade in Level 3 passes
  Stages 1 and 2 either. GJS 350-22-LT fails Stage 1 too: Granta gives it the same minimum service temperature,
  −238 to 14 °F ([housing screen](#housing-screen-in-granta)). EN 1563 impact-tests it at −40 °C, so it comes back
  into the housing screen by hand ([D25](decisions.md)).

## Vane screen in Granta

Project `X:\ME559\pump-vanes.ces`, built 2026-11-05: Level 3, MaterialUniverse: All materials (4,392 records), every
Limit passing on the whole record. The thresholds are in [D24](decisions.md): no toughness or expansion limit, and a
price cap of 10,000 USD/ft³ instead of the stack's 1,500.

| Stage | Type | Settings | Pass when | Pass |
|---|---|---|---|---|
| 1 | Limit | Thermal properties. Maximum service temperature: minimum 150 °F. Minimum service temperature: maximum −20 °F. Logic AND. | Whole record | 2,866 of 4,392 |
| 2 | Limit | Price per unit volume: maximum 10,000 USD/ft³. | Whole record | 2,446 of 4,392 |
| 3 | Chart | Y: Fatigue strength at 10⁷ cycles (ksi), logarithmic, autoscale. X: Density (lb/in³), logarithmic, autoscale. No selection line yet. | — | 2,258 of 4,392 |

A chart stage drops records that lack data for either axis. Stage 3 drops 188 this way: honeycombs (aluminium, aramid,
glass/phenolic, glass/polyimide, polycarbonate), foams, cork and natural fibres. No vane candidate is among them.

**Candidates still in after Stage 3:**

- **Carbon and graphite**: "Resin impregnated carbon", "Metal impregnated carbon", "Carbon/resin", and the bulk carbons
  and graphites. Still generic records; specific grades come from supplier data ([D23](decisions.md)).
- **Polymers**: PEEK unfilled, 30% carbon fibre and 30% glass fibre; PAI unfilled and filled, including "PAI (graphite
  and PTFE)"; PPS grades, several with carbon fibre and PTFE; PTFE.
- **Tool steels**: all 82 records.

**PEEK wear grades fail Stage 1 for missing data.** Stage 1 removes "PEEK-modified (25-35% carbon filled, wear
grade)", "PEEK-modified (45-55% carbon filled, wear grade, high load)", "PEEK (30% carbon fiber, lubricated)",
"PEEK (40% carbon fiber)" and the other PEEK-modified records. The 25–35% wear grade (tradename AvaSpire) has no
minimum or maximum service temperature in its datasheet at all, so any temperature Limit removes it. It isn't
rated too warm or too cold: Granta has no rating. Its other values (from the datasheet; `*` marks estimates):

| Property | Value |
|---|---|
| Composition | PEEK blend (possibly with PPSU), 15–25% carbon fibre, 0–10% graphite, 0–10% PTFE * |
| Glass temperature | 303–334 °F * |
| Thermal expansion coefficient | 5.49–5.61 µstrain/°F |
| Density | 0.0524–0.0535 lb/in³ |
| Fatigue strength at 10⁷ cycles | 7.69–8.5 ksi * |
| Fracture toughness | 6.03–6.48 ksi·in^0.5 * |
| Hardness | 33–35 HV * |
| Price per unit volume | 3,060–3,260 USD/ft³ * |

Its expansion sits within about 1 µstrain/°F of the iron and steel stack, unlike unfilled PEEK (about 26). Its price
is why the stack's 1,500 cap would have been wrong for vanes. They come back by hand on the vane chart
([D26](decisions.md)). The other failing PEEK records weren't opened, so their reason isn't checked.

**Stage 3 read (2026-12-03).** Five candidates labelled on the chart (Search → right-click → Label): the three
generic carbons, M2 tool steel and the PEEK wear grade (which fails Stage 1 and shows grey).

![Stage 3, fatigue strength vs. density, with the vane candidates labelled](figures/granta/vanes-stage3-fatigue-vs-density.png)

Datasheet values (Level 3; `*` marks Granta estimates). Screenshots of each datasheet's price and mechanical
properties are in [figures/granta/](figures/granta/) (`datasheet-*.png`).

| Granta record | Density (lb/in³) | Fatigue strength at 10⁷ cycles (ksi) | Flexural strength (ksi) | Hardness (HV) | Price per volume (USD/ft³) | Max. service temp. (°F) | Expansion (µstrain/°F) |
|---|---|---|---|---|---|---|---|
| Metal impregnated carbon ([datasheet](figures/granta/datasheet-metal-impregnated-carbon.png)) | 0.0723–0.108 | 2.44–2.85 * | 10.2–14.5 | 30–90 | 940–2,110 * | 171–266 * | 1.11–2.78 |
| Resin impregnated carbon ([datasheet](figures/granta/datasheet-resin-impregnated-carbon.png)) | 0.0614–0.0723 | 2.03–2.37 * | 5.08–11.6 | 36–75 | 799–1,410 * | 230–428 * | 0.722–2.78 |
| Carbon/resin (CY2C, carbon-fibre filled) ([datasheet](figures/granta/datasheet-carbon-resin.png)) | 0.0658–0.0679 | 1.88–2.19 * | 7.61–8.34 | 45.6–50.4 | 855–1,330 * | 230–428 * | 2.51–2.72 |
| PEEK-modified (25–35% carbon filled, wear grade) ([datasheet](figures/granta/datasheet-peek-wear-grade.png)) | 0.0524–0.0535 | 7.69–8.5 * | 30.5–31 | 33–35 * | 3,060–3,260 * | No data (glass temperature 303–334 *) | 5.49–5.61 |
| Tool steel, AISI M2, regular carbon ([datasheet](figures/granta/datasheet-tool-steel-m2.png)) | 0.292–0.298 | 86.9–103 * | 289–343 * | 700–840 | 1,930–2,210 * | 986–1,080 * | 5.56–5.78 * |

What it shows:

- **Weight sets the tip force.** The carbons and the PEEK wear grade weigh 0.05–0.11 lb/in³ and M2 steel 0.29, so
  a steel vane presses on the ring several times harder for the same size. That matches the vane-pocket model's
  friction results ([functional-design.md](functional-design.md#what-it-means)).
- **Of the carbons, metal-impregnated is the strongest and hardest**: the highest fatigue and flexural strength and
  hardness up to 90 HV. It is denser and costs a little more than the resin grades. Its organic-solvent resistance is
  rated Excellent against Acceptable for the resin grades, which matters if POE oil is added
  ([Q3](open-questions.md)) (check).
- **All carbons are weak in bending**, with fatigue strength about 2–3 ksi. Whether that is enough depends on the
  vane bending stress where it leaves the slot, which isn't calculated yet (check).
- **The PEEK wear grade** is lighter and several times stronger in fatigue than carbon, but costs more per volume
  and has no service-temperature rating in Granta ([D26](decisions.md)).
- **M2 steel** is by far the strongest and hardest and is recyclable, at a price per volume close to metal-impregnated
  carbon, but it is the heaviest and relies on oil and a hardened ring.
- **Not in Granta:** the impregnating metal (the record says "metal"; antimony is the supplier's grade), wear rate in
  liquid R-134a, and self-lubrication. Granta marks every carbon record not recyclable (landfill).

## Housing screen in Granta

Project `X:\ME559\pump-housing.ces`, built 2026-11-05: Level 3, MaterialUniverse: All materials, every Limit passing
on the whole record. Thresholds are in [D27](decisions.md): the stack's temperature, price and toughness, a casting
limit, and no expansion limit.

| Stage | Type | Settings | Pass when | Pass |
|---|---|---|---|---|
| 1 | Limit | Thermal properties. Maximum service temperature: minimum 150 °F. Minimum service temperature: maximum −20 °F. Logic AND. | Whole record | 2,866 of 4,392 |
| 2 | Limit | Price per unit volume: maximum 1,500 USD/ft³. | Whole record | 1,724 of 4,392 |
| 3 | Limit | Impact & fracture properties. Fracture toughness: minimum 10 ksi·in^0.5. | Whole record | 793 of 4,392 |
| 4 | Limit | Processing properties. Metal casting: Acceptable or Excellent. | Whole record | 129 of 4,392 |
| 5 | Chart | Y: Yield strength (elastic limit) (ksi). X: Price per unit volume (USD/ft³). Both logarithmic, autoscale. From 2026-12-03, a slope-1 index line through GJS 350-22-LT ([below](#housing-screen-in-granta)). | — | 129 of 4,392; 3 with the line |
| 6 | Chart | Y: Fracture toughness (ksi·in^0.5). X: Yield strength (elastic limit) (ksi). Both logarithmic, autoscale. From 2026-12-03, a slope-0.5 index line through GJS 350-22-LT, with Stage 5 turned off. | — | 129 of 4,392; 41 with the line |

**What passes Stage 4, by family:**

| Family | Records | Examples |
|---|---|---|
| Cast aluminium | 45 | 356.0 and A356.0 sand and permanent mold T6; die-cast 380.0, A380.0, 383.0 |
| Cast magnesium | 27 | AZ91, AM60, WE43 |
| Cast austenitic stainless | 16 | CF-8, CF-8M, CF-3 |
| Ni-Resist (austenitic cast iron) | 11 | EN GJSA XNi22, XNi35 |
| Cast martensitic stainless | 9 | CA-15, CA-40, CA-6NM |
| Gray cast iron | 6 | EN GJL 100–350 |
| Cast lead alloys | 6 | Lead-calcium, lead-antimony |
| Cast carbon steel | 4 | SA216 WCC (a pressure-vessel valve-body grade) |
| Cast ferritic stainless | 3 | CB-30, CC-50 |
| Cast low alloy steel | 2 | SAE 4130, 4335M |

Lead and magnesium alloys are casting-capable but have no business in a refrigerant pressure housing, so the 33 of
them (6 lead, 27 magnesium) are removed by hand, leaving 96 ([D31](decisions.md)). What rules them out isn't in
Granta: lead is weak (about 5 ksi yield) and toxic, and magnesium corrodes and is generally kept out of contact with
halogenated refrigerants. They still show in the project file and in
[data/granta/pump-housing.tsv](../data/granta/pump-housing.tsv).

**Stage 5 readings** (clicked; ±20% off the log axes):

| Record | Price per volume (USD/ft³) | Yield strength (ksi) |
|---|---|---|
| Gray cast iron EN GJL 200 | 75.9–88.3 | 18.9–20.7 |
| Ductile iron EN GJS 350-22-LT (added by hand, D25; fails the screen) | 74.2–85.8 | 31.2–37.6 |
| Aluminium A390.0, permanent mold cast, F | 229–253 | 28.9–29 |
| Martensitic stainless CA-15, tempered at 315 °C (top of the cluster) | About 400 | About 150 |
| Lead-calcium alloy, cast, 0.3% Sn | 762–833 | 4.93–5.66 |

**GJS 350-22-LT datasheet** (Level 3; `*` marks estimates): fracture toughness 30–49.1 ksi·in^0.5, fatigue strength
26.1–28.3 ksi, elongation 22–29%, hardness 115–140 HV, expansion 5.56–6.94 µstrain/°F, price 74.2–85.8 USD/ft³ *,
minimum service temperature −238 to 14 °F. That last range is why it fails Stage 1. It is labelled on both charts
and costs the same as gray iron with about 1.7× the yield strength and twice the toughness. So it sits up and to the
left of everything else in the cheap corner of the yield vs. price chart.

Wall thickness t = pR/σ, so material cost per housing scales with price × ρ / σ_y. Leak-before-break is K_IC²/σ_y
on Stage 6. Both lines were drawn on 2026-12-03 (below).

**Wall-cost index line (2026-12-03).** Price × ρ is Granta's price per unit volume, so the index is price per unit
volume ÷ yield strength. On Stage 5 it is a line of slope 1: a material above the line gives more yield strength per
dollar of wall. Settings: Index and display lines → Slope 1, Maximize the index, placed through GJS 350-22-LT (cursor
at 75.6 USD/ft³, 32.5 ksi). Saved in `X:\ME559\pump-housing.ces` on 2026-12-03, with both lines.

![Stage 5 with the slope-1 wall-cost line through GJS 350-22-LT](figures/granta/housing-stage5-wall-cost-line.png)

Only 3 of the 129 pass, all cast steels:

- Low alloy steel, SAE 4335M, cast, quenched & tempered
- Stainless steel, martensitic, ASTM CA-15, cast, tempered at 315 °C
- Stainless steel, martensitic, ASTM CA-40, cast, tempered at 315 °C

Gray iron, cast aluminium and the other castable metals fall below the line. So for a wall sized by pressure,
low-temperature ductile iron is beaten only by these cast steels. Two things count against them that the index
leaves out: Granta's price is the raw material only, and steel costs more to pour and heat-treat than iron (check).
And if the wall is set by the thinnest section a foundry can pour rather than by pressure (see
[Spec for each group](#spec-for-each-group)), the ranking is plain price per unit volume, where ductile and gray
iron are the cheapest.

**Leak-before-break index line (2026-12-03).** A crack in a pressure wall either grows through the wall first, so the
housing weeps and the leak is found, or reaches its critical size first, so the housing bursts. The longer the
critical crack compared with the wall, the safer the material; for a wall sized by pressure the index is K_IC²/σ_y, a
line of slope 0.5 on Stage 6. Settings: Stage 5 turned off (unticked, its line kept) so that all 129 show; then Index
and display lines → Slope 0.5, Maximize the index, placed through GJS 350-22-LT (cursor at 33.1 ksi,
37.4 ksi·in^0.5). Saved with Stage 5 still turned off.

![Stage 6 with the slope-0.5 leak-before-break line through GJS 350-22-LT](figures/granta/housing-stage6-leak-before-break-line.png)

41 of the 129 pass, copied from the results list:

| Family | Above the line |
|---|---|
| Cast austenitic stainless | 16: CE-30 (as cast and water quenched), CF-3, CF-3A, CF-3M, CF-3MA, CF-8, CF-8A, CF-8C, CF-8M, CF-12M, CF-16F, CF-20, CG-8M, CH-10, CH-20 |
| Cast ferritic and martensitic stainless | 5: CB-30; CC-50, high and low nickel; CA-15 tempered at 790 °C; CA-40 tempered at 760 °C |
| Cast carbon steel | 4: SA216 WCC, annealed, normalized, normalized & tempered, quenched & tempered |
| Cast low alloy steel | 2: SAE 4130 normalized & tempered; SAE 4335M quenched & tempered |
| Cast aluminium | 5: 356.0 and 443.0 sand cast F; A356.0 sand cast F and T6; commercial purity LM0-M |
| Lead and magnesium (struck by hand, [D31](decisions.md)) | 7: four lead-calcium, two lead-antimony, commercial-purity magnesium |
| Cast iron | 2: gray EN GJL 100, the weakest gray iron; austenitic flake iron EN GJLA XNiMn 13 7 |

What it shows:

- **Gray iron falls below the line**, except the weakest grade, GJL 100. GJL 150 to 350 cost the same as ductile
  iron, but a crack in them is more likely to burst the housing than to leak. This is the main reason to pick
  ductile iron over gray iron for the pressure shell.
- **GJS 350-22-LT sits on the line.** What lies clearly above it is either cast steel (stainless, WCC, 4130, 4335M),
  which costs more to buy and to pour, or metal so weak that the index flatters it (lead, pure aluminium and
  magnesium, GJL 100), which would need thick walls and is ruled out on other grounds.
- **Cast aluminium A356.0-T6 is above the line**, but it stays out of the housing on expansion against the iron
  cartridge and on price ([Current choices](#current-choices)).
- The index assumes a wall sized by pressure. If the wall is thicker because of the foundry's minimum section, it
  runs at lower stress, and the critical crack is longer than this ranking assumes (check).

### Motor adapter (Stage 7)

Added on 2026-12-03 for the 13 Motor adapter, a casting that bolts the NEMA 56C motor face to the housing's rear
face and surrounds the outer magnet hub ([manufacturing.md](manufacturing.md#other-made-parts)). It carries no
pressure, so it needs stiffness to keep the motor in line with the pump, not toughness at a crack. Stage 7 charts
Young's modulus (10⁶ psi) against price per unit volume (USD/ft³), both logarithmic, autoscale, on the 129 castable
metals of Stages 1–4 (Stages 5 and 6 turned off, their lines kept). Labelled: gray iron GJL 200 (UNS F12101,
ASTM A48 Class 30), cast aluminium A356.0-T6, and ductile iron GJS 400-18-LT (the closest Granta record to the
housing's A536 60-40-18, [D37](decisions.md); it fails Stage 1 and shows grey).

![Housing Stage 7, Young's modulus vs. price, with the motor adapter candidates labelled](figures/granta/housing-stage7-stiffness-vs-price-adapter.png)

| Granta record | UNS | Young's modulus (10⁶ psi) | Yield strength (ksi) | Expansion (µstrain/°F) | Damping (loss coefficient) | Magnetic | Machining speed (sfm) | Price per volume (USD/ft³) |
|---|---|---|---|---|---|---|---|---|
| Cast iron, gray, EN GJL 200 ([datasheet](figures/granta/datasheet-gray-iron-gjl200.png)) | F12101 | 14.9–17.4 | 18.9–20.7 | 6.11–7.22 | 0.01–0.035 | Yes | 120 | 75.9–88.3 * |
| Aluminium, A356.0, sand cast, T6 | A13560 | 10.4–10.8 | 28.5–31 | 11.5–12.4 | 0.0258–0.0294 * | No | 320 | 207–236 * |

What it shows:

- **Gray iron is about 1.5 times stiffer than A356-T6 at about a third of the price per volume.** For the same
  shape it holds the motor pilot in line better, and the adapter is mostly a stiffness part.
- **It expands like the housing it bolts to** (6.11–7.22 against A356's 11.5–12.4 µstrain/°F), so the pilot fit and
  the bolted face don't change with temperature.
- **Damping is similar** (loss coefficient about 0.01–0.035 for both), so neither has a clear noise advantage in
  Granta.
- **A356 is non-magnetic and machines about 2.7 times faster** (320 against 120 sfm) and weighs about a third as
  much. Gray iron is magnetic; with the outer magnet hub spinning inside the adapter, whether a magnetic bell
  housing drags on the coupling depends on the gap and the hub's back iron (check with the coupling maker).

## Shaft screen in Granta

Project `X:\ME559\pump-shaft.ces`, built 2026-11-05 ([D28](decisions.md)). It repeats the stack's Stages 1, 2 and 4,
then charts fatigue strength against price. Stage 2 was first built with the stack's 1,500 USD/ft³ and 7.5 µstrain/°F
(434 and 293 passing); later on 2026-11-05 it was changed to 2,000 USD/ft³ ([D30](decisions.md)) and 7.6 µstrain/°F
([D29](decisions.md)). Current settings:

| Stage | Type | Settings | Pass when | Pass |
|---|---|---|---|---|
| 1 | Limit | Maximum service temperature ≥ 150 °F; minimum service temperature ≤ −20 °F | Whole record | 2,866 of 4,392 |
| 2 | Limit | Price per unit volume ≤ 2,000 USD/ft³; thermal expansion ≤ 7.6 µstrain/°F | Whole record | 538 of 4,392 |
| 3 | Limit | Fracture toughness ≥ 10 ksi·in^0.5 | Whole record | 370 of 4,392 |
| 4 | Chart | Y: Fatigue strength at 10⁷ cycles (ksi). X: Price per unit volume (USD/ft³). Both logarithmic, autoscale. | — | 370 of 4,392 |

The shaft has no hardness stage, and its price cap is higher than the stack's, so it passes more (370 against the
stack's 305).

**The two shaft steels named in [Candidates by component](#candidates-by-component) failed Stage 2 at first:**

- **AISI 4140**: normalized 4140 has expansion 6.39–7.5 µstrain/°F (6.51 at 73.4 °F), so its top value landed on the
  7.5 cap and the whole-record rule removed it. Its price, 241–368 USD/ft³, passes. The same happened in the stack's
  rotor screen. With the cap at 7.6 it passes, except the tempers at 205 °C and 315 °C, which fail Stage 1.
- **17-4PH stainless**: price 1,460–1,660 USD/ft³ (H1150) ran over 1,500. 15-5PH failed the same way. At 2,000 every
  17-4PH and 15-5PH record passes.

The two changes add 77 records, mostly stainless (50) and low alloy steels (18). AISI 4340, 416 and 420 passed
before and still do.

**Stage 4 read (2026-12-03).** Three candidates labelled: the team's 17-4PH H1025, AISI 416 annealed (a common
free-machining pump-shaft stainless) and AISI 4140 tempered at 650 °C (the rotor steel, [D41](decisions.md)).

![Shaft Stage 4, fatigue strength vs. price, with 17-4PH H1025, 416 and 4140 labelled](figures/granta/shaft-stage4-fatigue-vs-price.png)

Datasheet values ([17-4PH H1025 screenshot](figures/granta/datasheet-17-4ph-h1025.png)):

| Granta record | UNS | Yield strength (ksi) | Hardness | Fatigue strength at 10⁷ cycles (ksi) | Fracture toughness (ksi·in^0.5) | Fresh water | Expansion (µstrain/°F) | Price per volume (USD/ft³) | Machining speed (sfm) |
|---|---|---|---|---|---|---|---|---|---|
| Stainless steel, martensitic, 17-4PH, H1025 | S17400 | 145–160 | 36–41 HRC (354–402 HV *) | 52.8–78.6 * | 106–129 | Excellent | 6.94–7.3 | 1,460–1,650 * | 44 |
| Stainless steel, martensitic, AISI 416, annealed | S41600 | 39.9–54.4 | 165–192 HV | 37.3–43.5 * | 77.8–93.7 * | Acceptable | 5–6.11 | 351–513 * | 130 |
| Low alloy steel, AISI 4140, oil quenched & tempered at 650 °C | G41400 | 86.3–104 | 210–260 HV | 47.3–55 * | 45.5–72.8 * | not read | 6.39–7.5 | 241–368 * | 70 |

What it shows:

- **17-4PH H1025 is the strongest and toughest of the three**: about three times 416's yield strength and the
  highest fatigue strength, with toughness over 100 ksi·in^0.5. Granta lists it for "processing of potentially
  corrosive liquids" and rates it Excellent in fresh water, which matters if moisture gets into the refrigerant.
- **It costs about four times as much per volume** as 4140 or 416 and machines slowest (44 sfm). The shaft is small
  (0.625 in at the bushings), so the material cost per pump stays small (check in the rough cost estimate,
  [economics.md](economics.md)).
- **4140 is close in fatigue strength at a quarter of the price**, but it is a plain alloy steel: it would need a
  coating or plating against moisture, and Granta doesn't rate its water resistance here.
- **416 machines fastest and is cheap, but it is the weakest**, annealed; hardened 416 would close some of the gap.
- **All three are magnetic** (Granta: 17-4PH "Magnetic"), which is normal for a shaft carrying the inner magnet hub.
- **Not in Granta:** the HVOF WC-Co coating on the journals, which gives the hard running surface for the carbon
  bushings, and the team's Goodman factor of 4.7 ([fatigue](functional-design.md#fatigue)).

## Bushing screen in Granta

Project `X:\ME559\pump-bushings.ces`, built 2026-12-03 for the 09 Bushings, two flanged sleeves pressed into the end
plates and running on the shaft's coated journals in liquid R-134a
([bearing trade study](functional-design.md#bearing-trade-study)). Level 3, MaterialUniverse: All materials.

| Stage | Type | Settings | Pass when | Pass |
|---|---|---|---|---|
| 1 | Limit | Maximum service temperature ≥ 150 °F; minimum service temperature ≤ −20 °F | Whole record | 2,866 of 4,392 |
| 2 | Chart | Y: Hardness - Vickers (HV). X: Thermal expansion coefficient (µstrain/°F). Both logarithmic, autoscale. | — | 2,652 of 4,392 |

Hardness against expansion, because a sleeve bearing needs a hard, wear-resistant bore, and its running clearance on
the steel shaft changes with the difference in expansion. Labelled: the three bearing candidates of the
[trade study](functional-design.md#bearing-trade-study) that Granta holds, and the 17-4PH shaft
([D42](decisions.md)). Leaded tin bronze C93200, the common bushing bronze, is in Level 3 but has no hardness or
service-temperature data, so it fails Stage 1 and isn't plotted; its datasheet values are in the table.

![Bushing Stage 2, hardness vs. expansion, with the bearing candidates and the shaft labelled](figures/granta/bushings-stage2-hardness-vs-expansion.png)

| Granta record | Hardness (HV) | Expansion (µstrain/°F) | Flexural strength (ksi) | Fracture toughness (ksi·in^0.5) | Max. service temp. (°F) | Price per volume (USD/ft³) |
|---|---|---|---|---|---|---|
| Metal impregnated carbon | 30–90 | 1.11–2.78 | 10.2–14.5 | 10.9–13.7 * | 171–266 * | 940–2,110 * |
| Resin impregnated carbon | 36–75 | 0.722–2.78 | 5.08–11.6 | — | 230–428 * | 799–1,410 * |
| Silicon carbide (sintered) | 2,380–2,630 | 1.5–1.56 | 53–58.5 | 1.91–2.28 | 2,670–2,800 | 1,230–1,880 * |
| Bronze, C93200, sand-cast (UNS C93200) | no data | 9.78 | — | — | no data | 2,670–2,830 * |
| 17-4PH H1025 (the shaft) | 354–402 * | 6.94–7.3 | — | 106–129 | — | 1,460–1,650 * |

What it shows:

- **Silicon carbide is by far the hardest** (about 2,500 HV) and the strongest, but its toughness is about
  2 ksi·in^0.5: it cracks rather than yields if the shaft knocks it or the press fit squeezes it unevenly. It also
  needs a hard mating sleeve, not a coated shaft alone, and liquid always present.
- **Metal-impregnated carbon is soft but self-lubricating**, about four times tougher than SiC in Granta's values, and
  the same material as the vanes ([D39](decisions.md)): one supplier, one grade.
- **Both ceramics expand much less than the steel shaft** (about 1–3 against 7 µstrain/°F). Pressed into gray iron
  plates (about 6–7), the bore follows the iron partly; the running clearance at −20 °F and 150 °F has to be
  calculated (check, to add to `calcs/`).
- **Bronze expands more than the shaft** (9.78), so its clearance opens when warm, and it needs oil or a lubricating
  film more than carbon does. Granta's record lacks the data to place it on the chart.
- **Not in Granta:** PV ratings (the team's estimate is about 80,000–85,000 psi·ft/min) and wear rates in liquid
  R-134a; those come from the carbon supplier.

## Standard parts in Granta (reference only)

Project `X:\ME559\pump-standard-parts.ces`, built 2026-12-03 for the keys, screws and dowels before they were
confirmed as bought parts ([team's choices](#teams-choices-2026-11-30)). Stage 1 is the same −20 °F to 150 °F limit
(whole record, 2,866 pass); Stage 2 charts yield strength (ksi) against price per unit volume (USD/ft³), both
logarithmic. It isn't used for a choice; the readings are kept as a check on what the makers supply.

![Standard parts Stage 2, yield strength vs. price, with key and screw steels labelled](figures/granta/standard-parts-stage2-yield-vs-price.png)

| Granta record | Stands in for | Yield strength (ksi) | Hardness (HV) | Fresh water | Price per volume (USD/ft³) |
|---|---|---|---|---|---|
| Carbon steel, AISI 1020, normalized (lists "ASTM 1018" among its names) | Cold-drawn 1018 key stock | 45–50.8 | 125–150 | Acceptable | 225–348 * |
| Stainless steel, austenitic, AISI 316, annealed | Stainless key stock | 29.7–45 | 190–220 | Excellent | 1,120–1,370 * |
| Low alloy steel, AISI 4140, oil quenched & tempered at 425 °C | ASTM A574 socket head cap screws (alloy steel, quenched and tempered) (check) | 148–182 | 335–410 | not read | 241–368 * |

Level 3 has AISI 52100 only annealed, so it can't stand in for hardened dowel pins (ASME B18.8.2).

## Thermal expansion

Typical coefficients of thermal expansion, to confirm per grade (10⁻⁶/°F is the same as Granta's µstrain/°F):

| Material | CTE (×10⁻⁶ /°F) |
|---|---|
| Carbon-graphite | ~2–3 |
| Gray cast iron | ~6 |
| Carbon / alloy steel | ~6.5 |
| Bronze | ~10 |
| Aluminium casting alloys | ~12 |
| Unfilled PEEK | ~26 (filled grades are lower) |

Worked example: an aluminium ring around a steel rotor, 3.1 in diameter, over the 170 °F range. The diameters drift
apart by (12 − 6.5) × 10⁻⁶ × 3.1 × 170 ≈ **0.003 in**. That is larger than the clearances a thin-fluid pump needs to
hold leakage ([functional-design.md](functional-design.md#functional-risks)). This argues for matched materials in
the rotor, ring and side-plate stack.

## Fatigue

With about 10¹⁰ cycles, the question for each cyclically loaded part is whether its material has an endurance limit
at all. These are general rules; confirm values per grade (Shigley's is the standard reference):

| Material | Fatigue behaviour | Use here |
|---|---|---|
| Steels | Show an endurance limit. For wrought steel it is roughly 0.5 × ultimate strength (up to about 200 ksi ultimate) before correction factors. | Shaft, rotor, vanes if steel. The best fit for infinite-life parts. |
| Gray cast iron | Lower fatigue strength than steel, but its graphite flakes already act as notches, so it is less notch-sensitive. | Ring, housing, side plates: mostly compressive or low alternating stress. |
| Ductile iron, PM steel | Better fatigue strength than gray iron. PM fatigue strength falls with porosity, so density matters. | Rotor, ring. |
| Aluminium alloys | **No true endurance limit.** Fatigue strength is usually quoted at 5 × 10⁸ cycles and keeps falling beyond that. | Keep out of cyclically stressed parts. Acceptable for low-stress housings. |
| Polymers (PEEK) | Fatigue strength and modulus drop with temperature, and the material creeps. | Check vanes at 150 °F, not at room temperature. |
| Carbon-graphite | Brittle; fatigue cracks grow from flaws. | Keep vane bending low with short extension from the slot. |

## Consumables

The assembly BOM lists every consumable and where it's used
([final deliverables](requirements.md#final-deliverables)). Inside the housing, a consumable sits in liquid R-134a
for the life of the pump, so it needs the same compatibility check as a structural material
([Q21](open-questions.md)). The BOM's consumables and the screw grade are in [bom.md](bom.md#consumables).

| Consumable | Likely use | Concern |
|---|---|---|
| Assembly lubricant | Wetting O-rings, vanes and bearings at assembly | Refrigeration oil (POE) is the obvious choice, but it puts oil into a pump we may design oil-free ([Q3](open-questions.md)). |
| Thread locker | Fasteners inside the housing | Check compatibility with R-134a and POE, or use mechanical locking instead. |
| Grease | Outside the housing | Inside, it could wash out into the refrigerant. |
