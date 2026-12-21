# Decision log

One entry per decision. Never delete an entry; if a decision is reversed, add a new entry that supersedes it.

| ID | Date | Decision | Status |
|---|---|---|---|
| D1 | 2026-10-22 | The pump moves liquid R-134a; it is not a compressor | Decided |
| D2 | 2026-10-22 | The −20 °F to 150 °F range is the refrigerant temperature | Superseded by D9 |
| D3 | 2026-10-22 | Flow rate is ours to choose | Decided; method in D10 |
| D4 | 2026-10-22 | Hermetic construction, motor inside the shell | Shell closure refined by D13; motor moved outside by D33 |
| D5 | 2026-10-22 | Rotor diameter fixed at 3.1 in | Constraint |
| D6 | 2026-10-22 | Tooling: Python + CoolProp for calcs, Onshape for CAD, Markdown in this repo for documentation; aPriori for cost (2026-11-12), dropped 2026-12-10 for a rough hand estimate | Decided; analysis tools per step proposed ([below](#d6-tooling)) |
| D7 | — | Vane layout: single-lobe eccentric vs. balanced double-lobe | Decided in D36 (2026-12-03): single-lobe. Trade study in [functional-design.md](functional-design.md#vane-layout-trade-study) |
| D8 | — | Lubrication assumption: oil-free vs. oil present | Left open at the project's end ([D51](#d51-final-design-the-teams-hand-in)): the design takes oil-free wear, with POE oil only at assembly ([Q3](open-questions.md)) |
| D9 | 2026-10-22 | The fluid is liquid at all times over −20 °F to 150 °F | Decided (course guidance) |
| D10 | 2026-10-22 | Size the smallest practical pump; flow follows from the geometry | Decided; the size is locked at the team's CAD by D45 (2026-12-08), larger than the smallest ([Q2](open-questions.md)) |
| D11 | 2026-10-22 | MTBF is read literally, as a constant failure rate | Superseded by D12 |
| D12 | 2026-10-22 | MTBF is handled per industry practice: component failure-rate prediction, plus wear-out and fatigue parts sized to outlast 50,000 h | Decided |
| D13 | 2026-10-22 | Semi-hermetic: bolted housing with O-ring joints instead of a welded shell | Bolted housing decided; motor moved outside by D33 |
| D14 | 2026-10-22 | Field-maintainable where life-cycle cost justifies it, otherwise factory-refurbishable; recyclable at end of life. A refrigeration technician does field repair. | Decided; cost data open ([Q13](open-questions.md)) |
| D15 | 2026-10-22 | Inlet and outlet isolation valves built into the pump | Decided; not in the final design, whose ports are plain bosses for the customer's fittings (D51) |
| D16 | 2026-12-21 | Bearing type: product-lubricated sleeve vs. rolling-element | Settled by the final design (D51): product-lubricated carbon-graphite sleeve bushings, whose material D43 sets. Trade study in [functional-design.md](functional-design.md#bearing-trade-study); the PV check was not run |
| D17 | 2026-10-22 | The 50,000 h MTBF applies to the pump mechanism only | Decided |
| D18 | 2026-10-22 | Tooling is amortized over 5 years of production (35,000 units) | Decided |
| D19 | 2026-10-29 | Part numbers are assembly-coded | Superseded by D46 (2026-12-08): the team's R3-xx numbers |
| D20 | 2026-10-29 | Fasteners appear in the BOM with torque specs, but get no drawing | Decided; torques in [bom.md](bom.md#screw-torques) (2026-12-08); the hub nut and washer drawn anyway, at the user's request (update 2026-12-10) |
| D21 | 2026-10-29 | Materials are chosen with Ashby's method in Granta EduPack 2026 R1, Level 3 database | Decided |
| D22 | 2026-11-03 | Granta screens use only numeric requirements as Limit stages, passing on the whole record; no hand-picked families | Decided |
| D23 | 2026-11-03 | The metal stack is screened with a fracture toughness minimum of 10 ksi·in^0.5; the all-carbon stack is judged from supplier data | Decided |
| D24 | 2026-11-05 | The vane screen has no toughness or expansion limit and a price cap of 10,000 USD/ft³ | Decided |
| D25 | 2026-11-05 | Low-temperature ductile iron (EN GJS 350-22-LT) is re-admitted to the housing screen as a documented exception | Decided |
| D26 | 2026-11-05 | PEEK wear grades are re-admitted to the vane screen by hand | Decided |
| D27 | 2026-11-05 | The housing screen keeps the stack's temperature, price and toughness limits, adds a casting limit, and has no expansion limit | Decided |
| D28 | 2026-11-05 | The shaft gets a light Granta screen with the stack's limits and a fatigue strength vs. price chart | Decided |
| D29 | 2026-11-05 | The stack and shaft expansion cap is 7.6 µstrain/°F, not 7.5 | Decided |
| D30 | 2026-11-05 | The shaft's price cap is 2,000 USD/ft³ | Decided |
| D31 | 2026-11-05 | Cast lead and magnesium alloys are removed from the housing shortlist by hand | Decided |
| D32 | 2026-11-05 | The design pressure is 300 psig, set by a pump standing idle at 150 °F | Decided |
| D33 | 2026-11-05 | Magnetic drive: a standard motor outside the housing drives the pump through a magnetic coupling | Decided; containment can open ([Q28](open-questions.md)) |
| D34 | 2026-11-10 | The smallest practical pump must deliver at least 85% of its swept volume at 150 °F | Decided |
| D35 | 2026-12-01 | Motor: 2 hp, 2-pole, 3-phase induction, TEFC, NEMA 56C face, 208–230/460 V | Decided; the CAD size it was chosen for is locked (D45) |
| D36 | 2026-12-03 | Vane layout: single-lobe, with an eccentric round cam ring | Decided; settles D7 |
| D37 | 2026-12-03 | Housing and front cover: ductile iron ASTM A536 Grade 60-40-18 | Decided; replaces the team's EN-GJS-350-22-LT. Toughness at −20 °F open ([Q40](open-questions.md)) |
| D38 | 2026-12-03 | End plates: gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal) | Decided; confirms the team's choice |
| D39 | 2026-12-03 | Vanes: antimony-impregnated carbon-graphite | Decided; supplier grade and vane bending check open |
| D40 | 2026-12-03 | Cam ring: gray iron ASTM A48 Class 40, continuous-cast bar, as the end plates | Decided |
| D41 | 2026-12-03 | Rotor: AISI 4140, quenched and tempered, gas nitrided to AMS 2759/6 | Decided; rotor slot stress check open |
| D42 | 2026-12-03 | Shaft: 17-4PH stainless (UNS S17400), condition H1025, HVOF WC-Co coating on the journals | Decided; confirms the team's choice |
| D43 | 2026-12-03 | Bushings: antimony-impregnated carbon-graphite, the vanes' material | Decided for the sleeve bushings; bearing type ([D16](functional-design.md#bearing-trade-study)) stays open until the PV check |
| D44 | 2026-12-03 | Motor adapter: gray iron ASTM A48 Class 30, sand cast | Decided; magnetic drag on the coupling to check |
| D45 | 2026-12-08 | Physical design locked at the team's CAD of 2026-12-08, size included | Decided; the team's revisions of 2026-12-09 and 2026-12-10 keep the size (updates 2026-12-10); the anti-rotation pin holes reopened by D48; the final design of 2026-12-21 is the 2026-12-10 revision (D51) |
| D46 | 2026-12-08 | Part numbers: the team's R3-xx from the Onshape part names; bought parts, fasteners and consumables from R3-16 on | Decided; supersedes D19, answers [Q39](open-questions.md#answered); the machined castings carry -PC by D51 |
| D47 | 2026-12-08 | Socket head cap screws: alloy steel ASTM A574, black oxide | Decided |
| D48 | 2026-12-10 | Anti-rotation pin: press fit in the housing, clearance hole in the rear end plate | Decided; updates D45 for these two holes; not followed by the final CAD or drawing R3-05 (D51) |
| D49 | 2026-12-10 | Bought-part drawings: made in code on the team's B-size template; the coupling drawn as KTR's MINEX-S SA 60/8; dowel pins and keys drawn too, the keys bought with rounded ends; the hub nut and washer drawn too (update 2026-12-10) | Decided; an exception to D6's Onshape rule for these drawings only |
| D50 | 2026-12-10 | O-rings: HNBR, Parker compound N1239-70; the cover O-ring is Parker 2-243 N1239-70 | Decided; answers [Q37](open-questions.md#answered) |
| D51 | 2026-12-21 | Final design: the team's hand-in, dated 2026-12-10: the 2026-12-10 revision of the locked design | Final; settles D16, answers [Q14, Q19, Q21, Q29, Q34 and Q44](open-questions.md#answered) |

## D1: Liquid pump

The team reads the brief as describing a liquid refrigerant pump, so the fluid is treated as incompressible.
Compression ratio and discharge temperature do not apply.

## D2: Temperature range is the refrigerant temperature (superseded)

Read literally, this conflicted with D1 above 58 °F, where R-134a at 55 psig is vapor. D9 resolves the conflict.

## D3: Flow rate is a design choice

The brief gives no flow. D10 sets how we choose it.

## D4: Hermetic

There is no shaft seal, which removes a leak path and a wear item, and with them a common failure mode against the
50,000 h MTBF. This matches how commercial refrigeration machinery is built. It costs us in two ways: motor
insulation must be compatible with the refrigerant (and with oil, if present), and the unit can't be repaired in the
field. Liquid R-134a is a dielectric, so the motor can run flooded in it and be cooled by it.

Update: D13 makes the shell bolted (semi-hermetic), so the unit can be opened for repair. The motor still runs in
the refrigerant and there is still no shaft seal.

Update (2026-11-05): D33 moves the motor out of the refrigerant. It drives the pump through a magnetic coupling, so
the pump stays sealless.

## D5: Rotor diameter 3.1 in

Added to the brief on 2026-10-22. With the diameter fixed, the free sizing variables are eccentricity (or cam stroke),
rotor length, and vane count and thickness.

## D6: Tooling

Calculations are Python scripts in `calcs/`, using CoolProp for R-134a properties, so every number can be reproduced
and diffed. CAD is done in Onshape, with STEP and PDF snapshots stored in `cad/`. Documentation is Markdown in this
repo, which can be exported to PDF later.

Update (2026-11-10): NumPy and Matplotlib joined CoolProp for the
[vane-pocket model](functional-design.md#level-1-vane-pocket-model). Its graphs are PNG files in `docs/figures/`,
written by the script.

Update (2026-11-12): uv manages the Python environment (Python 3.12, `pyproject.toml` and `uv.lock`), in
place of a pip virtual environment and `calcs/requirements.txt`. Scripts run with `uv run calcs/<script>.py`.

Update (2026-11-12): software available through the university's Citrix, as listed on that date:

| Use | Software |
|---|---|
| Materials | Granta EduPack 2026 R1 (in use) |
| Stress (FEA) | Ansys Workbench 2026 R1, Ansys Mechanical 2026 R1, Abaqus |
| Flow (CFD) | Ansys Fluent 2026 R1, Ansys CFX 2026 R1, CFD-Post 2026 R1, Ansys Discovery 2026 R1 |
| Multiphysics | COMSOL Multiphysics (classkit licence) |
| Manufacturing cost | aPriori 26 |
| Math and plotting | MATLAB R2026a, Wolfram, Origin 2026b, MathType |
| CAD | SOLIDWORKS 2026 Education, Creo Parametric, Autodesk Fusion, AutoCAD 2027 |
| Not relevant to the pump | Zemax OpticStudio, FENSAP-ICE, GMAT, LTspice, Vivado, Virtual Tissue Sim, FileMaker Pro, GrabCAD Print, iNspect Express, Boa Emulator Config |

Tools for each step of the [order of work](functional-design.md#order-of-work), set 2026-11-12. The proposed tools
are not decided yet. They are ones that run from the command line in this repo, so the analysis can be rerun when a
size changes. The last column is the industry-standard tool available in Citrix, kept as an option.

| Step | Work | Proposed tool (command line) | Industry-standard option (Citrix) |
|---|---|---|---|
| 1 | Ideal flow | Python (done) | MATLAB |
| 2 | Vane-pocket model; add the balanced layout, then choose the layout ([D7](functional-design.md#vane-layout-trade-study)) | Python (single-lobe done) | MATLAB / Simulink (Simscape Fluids)\* |
| 3 | Vane forces and wear ([Q30](open-questions.md)) | Python (started) | MATLAB |
| 4 | Port pressure drop ([Q29](open-questions.md)) | Python, by hand | MATLAB |
| 5 | Bearing load and life ([D16](functional-design.md#bearing-trade-study)) | Python, by hand | MATLAB |
| 6 | Magnetic coupling: start-up and breakaway torque, can heat ([Q28](open-questions.md)) | Supplier catalogue and Python; no magnetic simulation | COMSOL, AC/DC module\* |
| 7 | Relief valve set point and size ([Q27](open-questions.md)) | Python, by hand | MATLAB / Simulink (Simscape Fluids)\* |
| 8 | Stress and fatigue (FEA) | CalculiX on the STEP files; fatigue checked in Python from its stresses | Ansys Mechanical (in Workbench), or Abaqus |
| 9 | 3D flow (CFD), only if needed | OpenFOAM | Ansys Fluent (in Workbench) |

\* Depends on the university licence. Check that the add-on is installed before relying on it.

These are set, not proposed:

| Work | Tool | Industry-standard option (Citrix) |
|---|---|---|
| CAD | Onshape, by teammates. Each part is exported as STEP into `cad/` for analysis and costing. | SOLIDWORKS or Creo |
| Materials | Granta EduPack 2026 R1 ([materials.md](materials.md#selection-in-granta)) | The same; industry uses Granta MI, the company version |
| Cost | aPriori 26, from the teammates' CAD. Bought parts use catalogue prices or quotes ([economics.md](economics.md#cost-model-structure)). | The same; aPriori is an industry tool |

Ansys Mechanical and Fluent are the options that matter most: industry uses them for steps 8 and 9, and they handle
contact, heat and vibration, which the CalculiX setup here (linear static only) doesn't.

Update (2026-11-19): build123d, a Python CAD library, joined the uv environment. It reads the team's STEP snapshots
in [calcs/cad_check.py](../calcs/cad_check.py) ([CAD check](functional-design.md#cad-check)).

Update (2026-11-19): [text-to-cad](https://github.com/earthtojake/text-to-cad) 0.11.11 is set up for four jobs. It is
installed on one team member's machine only, not for the whole team.

| Job | How | Where |
|---|---|---|
| Inspect the team's STEP snapshots | CAD Viewer, `cad step inspect` and `cad step interference`, beside `calcs/cad_check.py` | `cad/` |
| FEA (step 8) | CalculiX through `cad step solve`, run from a calcs script | `calcs/fea_<part>.py`; images in `docs/figures/fea/` |
| Design studies in code | build123d scripts run with `cad run`, for options the team hasn't drawn | `cad/models/` |
| Review drawings | PDF check prints only. The deliverable drawings come from Onshape. | `cad/drawings/` |

Onshape stays the master. A study chosen here goes back to the team for Onshape, and the next snapshot is checked.

Update (2026-12-08): OpenFOAM v2606 runs step 9 (CFD) from the command line, as proposed above. It is the macOS
build from [openfoam-app](https://github.com/gerlero/openfoam-app), installed with Homebrew
(`brew install --cask gerlero/openfoam/openfoam`) on one team member's machine only. A study is a script,
`calcs/cfd_<topic>.py`, that builds the case from the team's STEP, meshes it with snappyHexMesh, solves it and prints
Markdown tables. The case and raw results go in `tmp/` (ignored), and the pictures in `docs/figures/cfd/`. PyVista
joined the uv environment to draw them. The first study is the
[port passages](functional-design.md#cfd-port-passages).

Update (2026-12-10): aPriori is not working, and the professor cancelled the cost analysis
([requirements.md](requirements.md#course-guidance)). aPriori is no longer used. A rough hand estimate of the cost per
pump, from catalog prices for bought parts and simple estimates for made parts, takes its place
([economics.md](economics.md#cost-model-structure)).

Update (2026-12-10): the bought parts' drawings are made in code on the team's own Onshape template, by
[cad/drawings/bought_parts.py](../cad/drawings/bought_parts.py) with build123d and ezdxf, not in Onshape
([D49](#d49-bought-part-drawings-made-in-code-on-the-teams-template)). The drawings of the parts we make still come
from Onshape.

## D9: Liquid at all times

Per course guidance, the R-134a is treated as liquid over the whole −20 °F to 150 °F range, even though real R-134a
at 55 psig would be vapor above 58 °F. This removes cavitation and NPSH analysis and makes 150 psig the highest
pressure. Design properties are saturated-liquid values at each temperature. The bounding cases are 150 °F (lowest
viscosity, most leakage) and −20 °F (highest viscosity and density, most drag). See
[requirements.md](requirements.md#liquid-at-all-times).

Update (2026-11-05): D9 still sets the performance cases. A pump standing idle at 150 °F sets the design pressure
instead ([D32](#d32-design-pressure-300-psig-from-the-idle-case)), and real-fluid cavitation and vapor lock are
logged as risks outside the course basis ([requirements.md](requirements.md#real-fluid-check)).

## D10: Smallest practical pump

The pump is standalone, so no system demands a particular flow. We choose the smallest eccentricity and rotor length
that can be made reliably and still pump with reasonable volumetric efficiency, and report the resulting flow. This
minimizes material, motor size and power, which is the strongest economic argument available. The likely binding
limit is leakage: it doesn't shrink with displacement, so a very small pump in a very thin liquid loses most of its
flow to leakage. See [functional-design.md](functional-design.md#sizing).

Update (2026-12-08): the team has locked the physical design at its CAD size, 0.754 in³/rev and 11.75 GPM
([D45](#d45-physical-design-locked-at-the-2026-12-08-cad)). That is larger than the smallest practical pump, which
the vane-pocket model puts at 2.0–4.8 GPM. The sizing work stays as the record of how far the pump could shrink in a
later design ([Q2](open-questions.md)).

## D11: Literal MTBF (superseded)

"MTBF 50,000 hours" was taken only as a constant failure rate λ = 2.0 × 10⁻⁵ per hour. Reversed the same day in
favour of industry practice (D12).

## D12: MTBF per industry practice

Two parts, following how industry handles an MTBF requirement for mechanical equipment:

1. **Reliability prediction.** MTBF is the mean operating time between failures. It is shown by predicting each
   component's failure rate and summing them for the series system: MTBF = 1/Σλᵢ ≥ 50,000 h. NSWC-11 is the standard
   handbook for mechanical components (bearings, seals, springs, shafts, pumps); motor and terminal rates come from
   vendor data. This assumes a constant failure rate during useful life, so a population meeting the MTBF still sees
   about 16% failures a year.
2. **Wear-out kept beyond the life.** The constant-rate assumption only holds if nothing wears out within 50,000 h.
   So bearings are sized for L10h ≥ 50,000 h (ISO 281 rating life). That is double API 610's 25,000 h minimum for
   pump bearings and within the 40,000–60,000 h range that guideline tables give for continuous-duty pumps. Vanes
   and ring get a wear allowance for 50,000 h, and fatigue-loaded parts are designed for infinite life.

See [functional-design.md](functional-design.md#reliability).

## D13: Semi-hermetic, bolted housing

The goal in D14 rules out a welded shell, which can only be opened by cutting and in practice is scrapped rather
than rebuilt. A bolted housing with O-ring joints keeps the main benefit of D4 (no shaft seal, motor cooled by the
liquid) and can be opened both in the field and at the factory. Semi-hermetic commercial compressors are built this
way and are routinely field-repaired and remanufactured. Costs: heavier cast and machined housing sections, static
O-ring leak paths, and bolted joints that must hold preload under pressure cycles.

Update (2026-11-05): with the magnetic drive ([D33](#d33-magnetic-drive)) the bolted housing and O-ring joints stay,
but the motor is no longer inside the housing.

## D14: Serviceability goal

The pump should be field-maintainable where that is worth it. Otherwise it should be designed for refurbishment by
the manufacturer, and for recycling at end of life.

- **Who**: field work is done by a refrigeration technician, who is equipped to recover and recharge refrigerant.
- **How we decide**: "worth it" is settled per failure mode by life-cycle cost, comparing field repair against a
  swap plus factory remanufacture.

See [serviceability.md](serviceability.md).

## D15: Integral isolation valves

Valves on the pump's inlet and outlet let a technician isolate the pump and recover only its own small charge
instead of the system's. This makes field repair much cheaper, at the cost of the valves and two more potential leak
points.

Update (2026-12-21): the final design has no valves on the pump. Its ports are SAE J1926-1 straight-thread bosses
for the customer's fittings ([D51](#d51-final-design-the-teams-hand-in)), so isolating the pump for
service falls to valves in the customer's piping.

## D17: MTBF scope is the pump mechanism

The 50,000 h MTBF budget (Σλᵢ ≤ 2.0 × 10⁻⁵ per hour) covers the pump mechanism: the cartridge (ring, rotor, vanes,
side plates), the shaft and the bearings. The motor, terminal and isolation valves are purchased parts, judged
separately against their suppliers' ratings. The housing O-ring joints are also outside the budget.

Update (2026-11-05): with the magnetic drive ([D33](#d33-magnetic-drive)) there is no terminal, and the magnetic
coupling joins the purchased parts judged on their suppliers' ratings. The containment can is a pressure part, outside
the budget like the O-ring joints.

## D18: 5-year production horizon

Tooling is amortized over 5 years × 7,000 units/yr = 35,000 units. This is conservative: it favours processes with
low tooling cost, so any tooling-heavy process (powder metal, dies) has to justify itself over 35,000 units.

## D19: Assembly-coded part numbers

The [final deliverables](requirements.md#final-deliverables) need a unique part number of ours on every part,
off-the-shelf parts included. Each number shows which assembly group the part belongs to, which matches the split
between the housing and the pumping cartridge sold as the field repair kit ([serviceability.md](serviceability.md)).
Starting layout, to finalize once the part list exists:

| Range | Group |
|---|---|
| R3-100 | Housing |
| R3-200 | Pumping cartridge |
| R3-300 | Motor |
| R3-900 | Off-the-shelf parts |

Update (2026-12-03): the team's tracker and first drawings number parts R3-00 to R3-13, after the Onshape part names
(R3-00 assembly, R3-01 housing … R3-13 motor adapter), not in these ranges. Which scheme stands is to ask the team
([Q39](open-questions.md)).

Update (2026-12-08): superseded by [D46](#d46-part-numbers-the-teams-r3-xx). The team's R3-xx numbers stand.

## D20: Fasteners in the BOM

The handout exempts fasteners from drawings but says the BOM lists each part and asks for fastener torque specs. Each
fastener is listed in the BOM by its standard designation (size, length, type, grade), with quantity and torque. It
gets no drawing.

Update (2026-12-08): the BOM and every screw's torque are in [bom.md](bom.md), from
[calcs/bom.py](../calcs/bom.py). The screw grade is [D47](#d47-socket-head-cap-screws-astm-a574).

Update (2026-12-10): one exception. The hub nut R3-23 and washer R3-24 get drawings at the user's request
([D49](#d49-bought-part-drawings-made-in-code-on-the-teams-template)). The screws still get none.

## D21: Materials selection method

Granta EduPack is available through the university, and its Limit, Tree and Chart stages carry out Ashby's
screen-and-rank method directly. The Level 3 database is used because telling grades apart needs grade-level data
such as fatigue strength, fracture toughness and expansion. Granta doesn't cover compatibility with R-134a and POE, or
wear in a fluid this thin; those come from literature and supplier data. The method, the part groups and the running
record of the screen are in [materials.md](materials.md#selection-method).

## D22: Requirement-only screen, whole record

Each requirement that can be written as a number is a Limit stage, and every stage passes a material only if its whole
range meets the limit. This replaces the first screen (2026-10-29), which used Granta's default "any part of record"
rule and a Tree stage of hand-picked families.

- **Whole record**: Granta stores properties as ranges. The default passes a material that only might meet a limit;
  for example, ductile iron GJS 400-18-LT passed −20 °F although its rating runs up to 14 °F.
- **No hand-picked families**: a Tree stage is a judgment, not a requirement, so it's harder to defend. With numbers
  only, an unsuitable survivor shows a missing requirement, which is then added as a stage.

See [materials.md](materials.md#selection-in-granta).

## D23: Toughness minimum, carbon judged separately

On the fracture toughness vs. price chart, metals sit above about 10 ksi·in^0.5 and glasses, ceramics, concrete, foams
and carbon below about 5, with almost nothing between. A minimum of 10 ksi·in^0.5 (whole record) removes every
brittle material and keeps gray iron (14.6–18.2) and the steels.

The same minimum removes carbon-graphite, which real vane pumps use at low loads. Level 3 holds only generic carbon
records ("Resin impregnated carbon", "Carbon/resin", bulk graphites), so the all-carbon stack is judged from supplier
data on specific grades rather than in this screen. See [materials.md](materials.md#what-survives-stage-4).

## D24: Vane screen thresholds

The stack's limits would remove two of the three vane candidates, so the vane screen sets its own:

- **No toughness limit.** The stack's 10 ksi·in^0.5 removes carbon-graphite and filled PEEK. Vanes are ranked
  instead, and brittleness is judged by hand: short vane extension keeps bending low. Carbon is still judged from
  supplier data ([D23](#d23-toughness-minimum-carbon-judged-separately)).
- **No expansion limit.** Each 1 µstrain/°F of mismatch with the stack changes a 1 in vane by about 0.0002 in over
  170 °F. Carbon (about 2–3), steel (about 6.5) and filled PEEK (above 10) all stay in, and each one's axial
  clearance is sized by hand once the leakage model sets the budget ([Q2](open-questions.md)).
- **Price at most 10,000 USD/ft³.** Eight vanes 0.10 in thick come to under 1 in³ even at 1 × 1 in each, so
  material costs under about $5 per pump at this cap. The stack's 1,500 would likely remove filled PEEK.

Temperature stays at −20 °F to 150 °F on the whole record ([D22](#d22-requirement-only-screen-whole-record)), and the
ranking is fatigue strength against density ([materials.md](materials.md#spec-for-each-group)).

## D25: Low-temperature ductile iron in the housing

Every ordinary ductile iron fails Granta's −20 °F rating on the whole-record rule, yet low-temperature ductile iron is
the usual casing material in refrigerant pumps ([materials.md](materials.md#check-against-refrigerant-pumps)).
EN 1563 impact-tests GJS 350-22-LT at −40 °C (−40 °F), below our −20 °F. The housing screen runs whole-record as
before, and GJS 350-22-LT is then added by hand on its ranking chart, citing EN 1563. The rating is to be confirmed
against the standard. This answers [Q23](open-questions.md#answered).

Update (2026-12-03): [D37](#d37-housing-and-front-cover-in-astm-a536-60-40-18) chooses ASTM A536 60-40-18 for the
housing instead. GJS 350-22-LT stays on the housing charts as the point the two index lines are drawn through.

## D26: PEEK wear grades in the vane screen

Granta has no service-temperature data for the PEEK wear grades, so the whole-record temperature stage removes them
([materials.md](materials.md#vane-screen-in-granta)). They are the filled PEEK grades made for sliding wear, and the
25–35% carbon grade expands like the stack (5.5 µstrain/°F). As with ductile iron in the housing
([D25](#d25-low-temperature-ductile-iron-in-the-housing)), the screen stays whole-record and the wear grades are added
by hand on the vane chart, with the temperature rating taken from the supplier datasheet. This answers
[Q24](open-questions.md#answered).

## D27: Housing screen thresholds

- **Kept from the stack**: −20 °F to 150 °F, price at most 1,500 USD/ft³, fracture toughness at least 10 ksi·in^0.5,
  all on the whole record.
- **No expansion limit.** Cast aluminium (about 12 µstrain/°F) stays in the ranking. Around an iron cartridge it would
  loosen a 3.1 in bore fit by about 0.003 in over 170 °F, so if aluminium wins on cost the fit is designed for that
  by hand.
- **Castable**: a Limit on Granta's casting rating, so the requirement is a stage and not a hand pick.

Ranking follows the spec ([materials.md](materials.md#spec-for-each-group)): yield strength against price per unit
volume for wall cost, and fracture toughness against yield strength for leak-before-break.

## D28: Shaft screen

The shaft is a standard steel plus a fatigue check, so it gets a light screen: the stack's Stages 1, 2 and 4
(temperature, price with the expansion cap, toughness) and a fatigue strength vs. price chart. No new thresholds.

## D29: Expansion cap 7.6 µstrain/°F

The 7.5 cap was set from steel's typical 6.5 µstrain/°F, but AISI 4140, the usual shaft steel, is listed at
6.39–7.5. Its top value landed on the cap, so the whole-record rule removed it from both the stack and the shaft.
At 7.6 it passes. The stack gains 23 records (2,866 → 458 → 316 → 305), all steels, and loses none
([materials.md](materials.md#stages)). The vane and housing screens have no expansion cap, so they don't change.
This answers [Q25](open-questions.md#answered).

## D30: Shaft price cap 2,000 USD/ft³

17-4PH (1,460–1,660 USD/ft³) and 15-5PH ran just over the stack's 1,500. A shaft is a small volume, so a higher
price per volume adds only a few dollars per pump. At 2,000 both pass. The stack keeps 1,500. The shaft screen now
passes 370 ([materials.md](materials.md#shaft-screen-in-granta)). This answers [Q26](open-questions.md#answered).

## D31: Lead and magnesium out of the housing by hand

The housing screen passes 6 cast lead and 27 cast magnesium alloys. Neither belongs in a refrigerant pressure
housing, but what rules them out isn't held in Granta: lead is weak (about 5 ksi yield) and toxic, and magnesium
corrodes and is generally kept out of contact with halogenated refrigerants (to confirm against the code once
[Q7](open-questions.md) is settled). They are struck from the shortlist by hand, leaving 96. This is an exception to
[D22](#d22-requirement-only-screen-whole-record): the requirement that removes them is compatibility, which Granta
can't filter. See [materials.md](materials.md#housing-screen-in-granta).

## D32: Design pressure 300 psig, from the idle case

The teammates' temperature analysis ([references.md](references.md#team-notes)) points out that the housing sees its
highest pressure when the pump is idle, not while it runs. While it runs, the liquid is cold and the highest pressure
is the 150 psig outlet. A pump standing full of R-134a in a 150 °F space warms with it: some liquid boils, and the
pressure rises to the saturation pressure at 150 °F, 263 psig ([calcs/pressure_cases.py](../calcs/pressure_cases.py)).
Rounded up to 300 psig for hot spots, pressure spikes and the relief setting, this is the design pressure for the
housing, the containment can, the bolts and the O-ring joints.

D9 still sets the performance cases: 150 °F liquid properties for leakage and −20 °F for drag. The design takes the
worst case of each. Proof and burst test factors still depend on the codes ([Q7](open-questions.md)). This answers
[Q9](open-questions.md#answered).

The 263 psig assumes some vapor space in the pump or the connected piping. A pump that is completely full of liquid,
with both isolation valves closed, goes far higher as it warms; that case belongs to the relief question
([Q27](open-questions.md)).

## D33: Magnetic drive

The motor moves outside the housing. An outer magnet rotor on the motor shaft turns an inner magnet rotor on the pump
shaft, across a containment can that closes the pressure boundary. The team notes propose it as suitable for
low-viscosity liquids ([references.md](references.md#team-notes)). The pump stays sealless, as in
[D4](#d4-hermetic): no shaft seal and no dynamic leak path.

What changes:

- **Motor**: a standard catalog motor running in air. It no longer needs refrigerant-rated insulation, and no
  electrical terminal passes through the pressure boundary.
- **Service**: a technician can change the motor without opening the refrigerant circuit
  ([D14](#d14-serviceability-goal)).
- **New parts**: the coupling's two magnet rotors and the containment can. The can holds the 300 psig design pressure
  ([D32](#d32-design-pressure-300-psig-from-the-idle-case)); its material is [Q28](open-questions.md).
- **Overload**: the coupling slips if the torque passes its rating, for example against a blocked outlet. It doesn't
  re-engage until the motor stops, and slipping heats the magnets. It limits torque but doesn't relieve pressure
  ([Q27](open-questions.md)).
- **Heat**: a metal can turns part of the shaft power into eddy-current heat in the liquid
  ([Q22](open-questions.md)).

This supersedes the motor location in D4 and D13. The bolted housing with O-ring joints (D13), the isolation valves
([D15](#d15-integral-isolation-valves)) and the replaceable cartridge stay. See
[functional-design.md](functional-design.md#magnetic-drive).

## D34: Volumetric efficiency pass mark 85% at 150 °F

[D10](#d10-smallest-practical-pump) sizes the smallest practical pump but needed a pass mark. The pump must deliver
at least 85% of its swept volume at 150 °F, where the liquid is thinnest and leaks most. Oil vane pumps reach about
90%, and R-134a is about 100× thinner than oil, so 85% allows ordinary precision machining with a modest pump. Chosen
on 2026-11-10 from 80%, 85% and 90%: a higher mark needs tighter gaps or a bigger pump, and a lower one wastes more
power heating the liquid. The [vane-pocket model](functional-design.md#level-1-vane-pocket-model) applies it.

## D35: Motor

The standard motor of [D33](#d33-magnetic-drive) is:

| Item | Choice |
|---|---|
| Type | 3-phase induction motor, 2 hp, 2-pole, 60 Hz |
| Frame and enclosure | NEMA 56C face, TEFC (totally enclosed, fan cooled) |
| Voltage | 208–230/460 V |
| Service factor | 1.15 |
| Speed | 3,600 RPM synchronous; 3,490–3,520 RPM rated at full load |
| Example models | WEG 00236ET3E56C-S; Baldor VEM3555 |

Why:

- **2 hp.** At the team's CAD size the pump needs 0.81–1.30 hp at the shaft
  ([motor sizing](functional-design.md#motor)). A 2 hp motor carries the heaviest case at 65% load. That leaves room
  for what the model leaves out: bushing friction, eddy-current loss in a metal can ([Q28](open-questions.md)) and
  start-up. A 1.5 hp motor would run at 87%.
- **2-pole.** It gives the brief's 3600 RPM. Under load it runs at about 3,530–3,550 RPM, so flow is 1.4–2.0% below
  the 3600 RPM figures ([Q4](open-questions.md)).
- **3-phase, dual voltage.** It matches the supply assumption ([Q6](open-questions.md)) and also runs on 460 V. A
  3-phase motor has no start capacitor or centrifugal switch, the usual failure points of single-phase motors, which
  matters for a pump that runs all the time.
- **TEFC.** The pump sits in a basement that can be damp or flood
  ([requirements.md](requirements.md#installation-basement-of-a-commercial-building-in-arizona)). An open motor would
  take in moisture.
- **56C face.** It is the face the team drew: 4.500 in pilot, 5.875 in bolt circle, 0.625 in shaft
  ([CAD check](functional-design.md#shaft-bushings-coupling-and-motor)). The motor adapter stays as it is. A 143TC or
  145TC motor has the same face but a 0.875 in shaft, so the outer magnet hub would have to change.

The spec as first received named the Baldor EM3555. That is a 56 frame with a rigid base and no C-face, so it doesn't
bolt to the adapter. Baldor's C-face version is the VEM3555. Both example models were read from distributor listings
on 2026-12-01 because the makers' pages didn't load; check them against the makers' data sheets
([references.md](references.md#motor-catalogs)). At 208 V the WEG's service factor drops to 1.00 (check). The sizing
doesn't rely on the service factor.

If the pump shrinks to the smallest practical size ([Q33](open-questions.md)), it needs 0.20–0.82 hp. A 2 hp motor
would then run at 10–41% load, where its efficiency and power factor fall. A smaller motor in the same 56C frame
(about 1 hp) would do the job. Only the catalog number would change, not the adapter.

Update (2026-12-08): the size is locked at the team's CAD ([D45](#d45-physical-design-locked-at-the-2026-12-08-cad)),
so the pump won't shrink and the 2 hp motor stands.

## D36: Single-lobe vane layout

Settles [D7](#decision-log). The pump has one eccentric round cam ring, and each end plate has one inlet and one outlet
port. The team's CAD, process plans, tolerance stacks and first drawings are all single-lobe
([CAD check](functional-design.md#cad-check), [process routes](manufacturing.md#process-routes),
[tolerance analysis](manufacturing.md#tolerance-analysis)). Confirmed on 2026-12-03.

Why, from the [trade study](functional-design.md#vane-layout-trade-study):

- **A cheap ring.** A round bore is bored and honed, and the team locates it from the ring's two dowel holes. A
  balanced ring needs a non-circular profile: profile grinding, jig grinding or wire EDM, then finishing.
- **Simpler end plates and housing.** One inlet and one outlet port, with no passages cross-connecting two of each.
- **Fewer vane load cycles.** Each vane strokes once per revolution, half as often as in a balanced pump
  ([fatigue](functional-design.md#fatigue)).

What it costs, and where that is handled:

- **A steady side load on the bearings.** The trade study's estimate is about 300 lbf per inch of rotor length at
  95 psi. The bushings carry it in liquid R-134a, so the bearing type ([D16](#decision-log), still open) and its load and
  PV check (step 5 of the [order of work](functional-design.md#order-of-work)) matter more than they would in a
  balanced pump.
- **Rotating bending in the shaft.** The fixed-direction load bends the turning shaft, fully reversed, once per
  revolution. The team's Goodman check gives a factor of 4.7 (team's number, not reproduced;
  [fatigue](functional-design.md#fatigue)).

The balanced layout is no longer modelled (step 2 of the order of work).

## D37: Housing and front cover in ASTM A536 60-40-18

Chosen on 2026-12-03. The 01 Housing and 02 Front cover are cast in ductile iron to ASTM A536, Grade 60-40-18. This
replaces the team's working choice of EN-GJS-350-22-LT ([materials.md](materials.md#teams-choices-2026-11-30)).

Why ductile iron, from the two index lines drawn in Granta on 2026-12-03
([housing screen](materials.md#housing-screen-in-granta)):

- **Wall cost.** On yield strength vs. price, only three cast steels give more strength per dollar of wall than
  ductile iron. Steel costs more to pour and heat-treat, and if the wall is set by the thinnest section a foundry can
  pour rather than by pressure, the cheapest metal per volume wins: ductile or gray iron.
- **Leak before break.** Gray iron costs the same as ductile iron but falls below the leak-before-break line: a crack
  in it is more likely to burst the housing than to leak. Ductile iron sits on the line. What lies clearly above it
  is cast steel, which costs more, or metal too weak to use.

Why this grade:

- **It is the common US ductile iron grade**, and the ferritic one with the most elongation. The grade name gives
  its minimums: 60 ksi tensile, 40 ksi yield, 18% elongation. These are higher than the LT grade's, at the same price
  per volume.
- The closest Granta records are EN GJS 400-18 and its LT version (check).

What it gives up:

- **A536 has no impact test**, so toughness at −20 °F isn't certified. Ductile iron gets more brittle as it gets
  colder, and Granta's temperature data fails every ordinary ductile grade at −20 °F
  ([Stage 1](materials.md#stages)). Whether to add a Charpy test at −20 °F to the order is
  [Q40](open-questions.md).

What it changes:

- [D25](#d25-low-temperature-ductile-iron-in-the-housing) brought GJS 350-22-LT back into the housing screen. It
  stays there as the reference point on the charts, but it is no longer the housing material.
- The team rejected turning the front cover from continuous-cast ductile bar because the bar comes only in A536
  grades ([manufacturing.md](manufacturing.md#02-front-cover)). With A536 chosen, that reason no longer holds, so the
  bar route is open again (check with the team).

## D38: End plates in gray iron A48 Class 40 bar

Chosen on 2026-12-03, confirming the team's choice ([manufacturing.md](manufacturing.md#0305-end-plates)). The 03 and
05 End plates are machined from continuous-cast gray iron bar to ASTM A48 Class 40 (Dura-Bar G2 or equal; the grade
match to check against the maker's data).

Why:

- **It seals the main leak path.** The lapped inner faces run about 0.0006 in from the rotor
  ([Q31](open-questions.md)). Continuous-cast bar has no sand-casting porosity to open up on a lapped face.
- **Graphite at the face.** The flakes help the nitrided steel rotor and the vane ends slide under boundary
  lubrication, and gray iron doesn't gall against nitrided steel the way a steel plate could.
- **It grows with heat like the rest of the stack** (about 6–7 µstrain/°F,
  [materials.md](materials.md#thermal-expansion)), so the side gap holds over −20 °F to 150 °F. Bearing bronze would
  grow about half as much again.
- **Common and cheap.** Gray iron is the cheapest material that passes the stack screen
  ([Stage 6](materials.md#ranking-fatigue-strength-vs-price-stage-6)), and bar needs no pattern.
- **Granta's record for it is EN GJL 250**, UNS F12801, the UNS number of A48 Class 40 (check): 36.3–43.5 ksi
  tensile, 152–285 HV, galling resistance rated Excellent, 75–86.9 USD/ft³
  ([Stage 7](materials.md#ring-track-hardness-vs-price-stage-7)). Read on 2026-12-03.

Rejected: a sand-cast blank (porosity at the sealing face, a pattern), ductile iron bar (less graphite at the face),
bearing bronze (expansion, cost).

## D39: Vanes in antimony-impregnated carbon-graphite

Chosen on 2026-12-03, after reading the vane screen in Granta
([vane screen](materials.md#vane-screen-in-granta)). The 07 Vanes are carbon-graphite impregnated with antimony, in
a carbon supplier's standard grade for vanes in liquid service. The team had chosen carbon-graphite without a grade.

Why, from Granta:

- **Light, so a low tip force.** Granta's metal-impregnated carbon weighs 0.0723–0.108 lb/in³ against 0.29 for M2
  tool steel. The vane-pocket model shows the light vanes cut tip friction about threefold
  ([functional-design.md](functional-design.md#what-it-means)).
- **The strongest and hardest carbon.** Against the resin-impregnated and carbon/resin records it has the highest
  fatigue strength (2.44–2.85 ksi), flexural strength (10.2–14.5 ksi) and hardness (up to 90 HV). Vanes are brittle
  and take bending where they leave the slot, so strength is what to rank carbons on.
- **Better against oil.** Granta rates its organic-solvent resistance Excellent, the resin grades Acceptable. That
  matters if POE oil is added ([Q3](open-questions.md)) (check).

Why not the others: resin-impregnated carbon is weaker; the PEEK wear grade costs more per volume and has no
service-temperature rating in Granta ([D26](#d26-peek-wear-grades-in-the-vane-screen)); M2 steel is the heaviest and
relies on oil and a hardened ring.

Not from Granta, and still to check:

- **The grade.** Granta's record says only "metal impregnated". Antimony is the usual metal for carbon in liquid
  service; the grade name and its PV rating come from the carbon supplier, who also has to confirm the vanes can be
  made as drawn ([manufacturing.md](manufacturing.md#other-made-parts)).
- **Vane bending.** Carbon's fatigue strength is low (about 2–3 ksi), and the bending stress where the vane leaves
  the slot isn't calculated yet. It goes in a `calcs/` script before the drawing is released.
- **Wear in liquid R-134a** ([vane tip wear](functional-design.md#vane-tip-wear)) and the lift-off at the sealing
  positions ([Q30](open-questions.md)), which light vanes are more prone to.
- **End of life.** Granta marks carbon not recyclable. The vanes are a small, replaceable wear part
  ([serviceability.md](serviceability.md)).

## D40: Cam ring in gray iron A48 Class 40 bar

Chosen on 2026-12-03. The 04 Cam ring is machined from the same continuous-cast gray iron bar as the end plates
([D38](#d38-end-plates-in-gray-iron-a48-class-40-bar)): ASTM A48 Class 40 (Dura-Bar G2 or equal). Its bore is honed
to 8–16 µin Ra ([vane tip wear](functional-design.md#vane-tip-wear)). The team's notes gave no material.

Why, from Granta ([Stage 7](materials.md#ring-track-hardness-vs-price-stage-7), read on 2026-12-03):

- **Harder than the vanes, so the vanes wear and the ring doesn't.** Granta's GJL 250 record (UNS F12801, A48
  Class 40) gives 152–285 HV, against 30–90 HV for the metal-impregnated carbon vanes
  ([D39](#d39-vanes-in-antimony-impregnated-carbon-graphite)). The vanes are the cheap, replaceable part.
- **Galling resistance rated Excellent**, from the graphite flakes, which also help under boundary lubrication.
- **The cheapest material in the stack screen** (75–86.9 USD/ft³), with enough fatigue strength for a ring loaded
  mostly in compression ([Stage 6](materials.md#ranking-fatigue-strength-vs-price-stage-6)).
- **The same expansion as the end plates and the steel rotor** (6.11–7.22 µstrain/°F), so the running clearances
  hold over −20 °F to 150 °F. Rotary refrigerant compressors use cast iron cylinders
  ([check against refrigerant pumps](materials.md#check-against-refrigerant-pumps)).
- **One bar stock for three parts** (ring and both end plates), and bar has no casting porosity at the honed bore.

Rejected: Class 45 (Granta GJL 300), a little harder and stronger for about 40% more per volume, strength the ring
doesn't need; nitrided 4140, three times the price or more, needed only if the vanes were steel.

## D41: Rotor in nitrided 4140

Chosen on 2026-12-03. The 06 Rotor is AISI 4140 bar, quenched and tempered at a temperature above the nitriding
cycle, then gas nitrided to AMS 2759/6. This sets the grade the team's notes left open ("steel, gas nitrided";
[manufacturing.md](manufacturing.md#other-made-parts)).

Why, from Granta ([rotor steel](materials.md#rotor-steel), read on 2026-12-03):

- **Fatigue strength for the slots.** Each vane slot is bent once per revolution, about 10¹⁰ times in 50,000 h
  ([fatigue](functional-design.md#fatigue)). Granta's 4140 (650 °C temper) gives 47.3–55 ksi at 10⁷ cycles, about
  three times gray iron's 10.4–19.6.
- **It expands like the iron ring and end plates** (6.39–7.5 µstrain/°F, 6.51 at 73 °F, against 6.11–7.22), so the
  0.0006 in side gap holds over −20 °F to 150 °F. The expansion cap of [D29](#decision-log) was set
  so 4140 passes.
- **The most common nitriding steel in the US**, at 241–368 USD/ft³. Granta's European nitriding steel 40CrMoV13-9
  is stronger (76.9 ksi) but costs about 20% more, machines about 30% slower and isn't stocked like 4140.
- **Nitriding gives the hard, galling-resistant surface** that 4140 lacks on its own (Granta rates its galling
  resistance Acceptable against gray iron's Excellent), where the rotor faces run 0.0006 in from the iron plates and
  the carbon vanes slide in the slots.

Not from Granta, to check: the nitrided case hardness and depth (AMS 2759/6 and the heat treater); that the temper
is above the nitriding temperature (about 500–550 °C); and the slot-root bending stress, which sets the margin on
Granta's fatigue strength.

## D42: Shaft in 17-4PH H1025 with HVOF WC-Co journals

Chosen on 2026-12-03, confirming the team's choice ([manufacturing.md](manufacturing.md#other-made-parts)). The 08
Shaft is 17-4PH precipitation-hardening stainless (UNS S17400) in condition H1025, with an HVOF tungsten
carbide-cobalt coating on the bushing journals.

Why, from Granta ([shaft screen](materials.md#shaft-screen-in-granta), Stage 4 read on 2026-12-03):

- **Strength and toughness.** 145–160 ksi yield, 52.8–78.6 ksi fatigue strength at 10⁷ cycles and 106–129
  ksi·in^0.5 toughness: the highest of the three shaft steels read. The shaft is bent once per revolution by the
  single-lobe side load ([D36](#d36-single-lobe-vane-layout)); the team's Goodman check gives a factor of 4.7.
- **Corrosion.** Granta rates it Excellent in fresh water and lists it for corrosive liquids. If moisture gets into
  the refrigerant, a stainless shaft doesn't rust under the bushings or the magnet hub.
- **Expansion close to the stack** (6.94–7.3 µstrain/°F), within the [D29](#decision-log) cap.
- **A common pump-shaft material.** It passes the shaft screen once the price cap is 2,000 USD/ft³
  ([D30](#decision-log)).

What it costs: about four times 4140 per volume (1,460–1,650 against 241–368 USD/ft³) and the slowest machining of
the three (44 sfm). The shaft is small, so the cost per pump is still to confirm in aPriori.

Not from Granta: the HVOF WC-Co coating, which gives the hard running surface the carbon bushings need; its
thickness, finish and grind allowance go on the drawing ([manufacturing.md](manufacturing.md#other-made-parts)).

Rejected: 4140 (close in fatigue strength at a quarter of the price, but rusts if moisture gets in); 416 (cheapest,
fastest to machine, but weakest in Granta's annealed record).

## D43: Bushings in antimony-impregnated carbon

Chosen on 2026-12-03 for the 09 Bushings, the two flanged sleeves pressed into the end plates. They are the same
antimony-impregnated carbon-graphite as the vanes ([D39](#d39-vanes-in-antimony-impregnated-carbon-graphite)), in the
carbon supplier's bearing grade. This is the material for the team's sleeve bushings; whether sleeves or rolling
bearings are used ([D16](functional-design.md#bearing-trade-study)) stays open until the PV check against the
supplier's rating.

Why, from Granta ([bushing screen](materials.md#bushing-screen-in-granta), project `pump-bushings`, built 2026-12-03):

- **Self-lubricating and forgiving.** Carbon runs in boundary lubrication and tolerates brief dry running, which a
  liquid thinner than water often gives.
- **Tougher than silicon carbide.** Granta gives metal-impregnated carbon 10.9–13.7 ksi·in^0.5 against 1.91–2.28 for
  sintered SiC. SiC is about 30 times harder and the usual mag-drive bushing, but it cracks if knocked or unevenly
  pressed, and needs a hard sleeve on the shaft and liquid always present.
- **One material and one supplier with the vanes.**

To check, not in Granta: the supplier's PV rating against the team's estimate of about 80,000–85,000 psi·ft/min;
the running clearance at −20 °F and 150 °F, since carbon expands about 1–3 µstrain/°F inside gray iron plates
(about 6–7) around a 17-4PH shaft (6.94–7.3), to calculate in `calcs/`; wear in liquid R-134a.

Rejected: sintered silicon carbide (brittle, needs a hard shaft sleeve); bronze C93200 (expands more than the shaft,
wants oil, and Granta's record lacks the hardness and temperature data to rank it).

## D44: Motor adapter in gray iron A48 Class 30

Chosen on 2026-12-03. The 13 Motor adapter is sand cast in gray iron to ASTM A48 Class 30. The team's notes give it as
a casting with no material ([manufacturing.md](manufacturing.md#other-made-parts)).

Why, from Granta ([motor adapter](materials.md#motor-adapter-stage-7), housing project Stage 7, read on 2026-12-03):

- **It is a stiffness part, not a pressure part.** It holds the motor's pilot in line with the pump (position
  Ø0.004 in, faces parallel within 0.002 in). Granta's GJL 200 record (UNS F12101, A48 Class 30) gives a Young's
  modulus of 14.9–17.4 × 10⁶ psi, about 1.5 times A356-T6 aluminium's 10.4–10.8.
- **The cheapest castable metal per volume** (75.9–88.3 USD/ft³, about a third of A356-T6).
- **It expands like the housing it bolts to** (6.11–7.22 µstrain/°F), so the pilot fit holds with temperature;
  aluminium (11.5–12.4) would not.
- **The common material for cast motor brackets**, and easy to machine (120 sfm in Granta).

What it gives up: gray iron is brittle (no impact test), which doesn't matter for a part with no pressure and low
stress; it is about three times heavier than aluminium; and it is magnetic, so a possible drag on the outer magnet
hub spinning inside it is to check with the coupling maker.

Rejected: ductile iron A536 (one material with the housing, but its toughness isn't needed here); cast aluminium
A356-T6 (less stiff, about three times the price per volume, and expands about twice as much as the housing).

## D45: Physical design locked at the 2026-12-08 CAD

Decided by the team on 2026-12-08. The physical design is locked for now: the parts, their geometry and the pump's
size are those of the team's Onshape model as exported on 2026-12-08
([cad/2026-12-08__Mag_pump_assembly.step](../cad/2026-12-08__Mag_pump_assembly.step),
[CAD check](functional-design.md#cad-check)). The model isn't being changed to fix what the CAD check found.

What is locked:

- **The size.** Single-lobe, e = 0.070 in, L = 0.579 in, 7 vanes: 0.754 in³/rev, 11.75 GPM ideal at 3600 RPM. This
  answers [Q33](open-questions.md): the CAD's size is the chosen size, not a placeholder. It is larger than the
  smallest practical pump that [D10](#d10-smallest-practical-pump) asks for, which the vane-pocket model puts at
  2.0–4.8 GPM ([smallest practical pump](functional-design.md#smallest-practical-pump-from-the-model)).
- **The parts and layout** of the 2026-12-08 snapshot, with the castings drafted as drawn.

The analysis, tolerances, cost and docs carry on, on this geometry.

What it means:

- The CAD check's findings stay in the model as
  [known issues](functional-design.md#known-issues-in-the-locked-design): casting rounds of R0.1 in against the
  tracker's R0.12 in, no lead-in chamfer at the cover O-ring's bore, no can O-ring groove, the flat 0.040 in can end
  (a stand-in for the bought can), bottom bolt ears 1.013 in below the motor feet, and ring dowels loose in every
  part. The cover O-ring and the vanes are only drawn out of place, which changes no part.
- The 2 hp motor of [D35](#d35-motor) stands. It runs at up to 65% load at this size
  ([motor](functional-design.md#motor)).
- The 85% pass mark of [D34](#d34-volumetric-efficiency-pass-mark-85-at-150-f) now applies to this pump. Checking it
  at the CAD's 0.0006 in side gap is still to do ([Q31](open-questions.md)).

Locked for now: reopening the physical design takes a new entry that supersedes this one.

Update (2026-12-10): the team exported a revised model on 2026-12-09
([cad/2026-12-09__Mag_pump_assembly.step](../cad/2026-12-09__Mag_pump_assembly.step),
[changes](functional-design.md#changes-since-the-2026-12-08-snapshot)). The size and the pumping element are
unchanged, so what this entry locks about the size stands. The parts changed in detail: the inner hub's bore now fits
the shaft, the hub nut, washer and motor screws are drawn, the cover screws sit in counterbores, the housing's last
undrafted gallery walls are drafted, and the adapter's core is reshaped. Two changes add problems: the adapter's motor
pilot is drafted under the motor's spigot, and the anti-rotation pin is loose in both its holes. The docs, the BOM
and the text-to-cad models now use the 2026-12-09 file, and the
[known issues](functional-design.md#known-issues-in-the-locked-design) are those it still has. The 2026-12-08 files
stay in `cad/`. Whether the team counts this as reopening the lock, or as part of it, is to check with the team.

Update (2026-12-10): [D48](#d48-anti-rotation-pin-press-fit-in-the-housing-clearance-hole-in-the-rear-plate) settles
the anti-rotation pin holes: a Ø0.1873 in press fit in the housing and the Ø0.1950 in clearance hole of the team's
tolerance workbook in the rear end plate. The 2026-12-08 file had the press fit in both; the 2026-12-09 revision has
the clearance hole in both.

Update (2026-12-10): the team exported a second revision on 2026-12-10
([cad/2026-12-10__Mag_pump_assembly.step](../cad/2026-12-10__Mag_pump_assembly.step),
[changes](functional-design.md#changes-since-the-2026-12-09-snapshot)), with the parts of its parts file of the same
day. The size and the pumping element are unchanged again. The motor adapter's core draws one way again, and its side
windows now run out through the face that bolts to the housing, leaving four legs off the motor ring. The
anti-rotation pin is pressed into both its holes, as on 2026-12-08, against D48's clearance hole in the plate. The
docs, the BOM and the text-to-cad models now use the 2026-12-10 file; the 2026-12-09 file stays in `cad/`.

Update (2026-12-21): the course ended. The design the team handed in is the 2026-12-10 revision, so the lock held to
the end and [D51](#d51-final-design-the-teams-hand-in) records it as the final design.

Update (2026-12-21): the size's figures were low. Counted pocket by pocket and vane by vane from the CAD
([calcs/swept_volume.py](../calcs/swept_volume.py), [swept volume](functional-design.md#swept-volume-of-the-cad)), the
locked size sweeps 0.794–0.801 in³/rev, 12.38–12.48 GPM ideal at 3600 RPM, not 0.754 in³/rev and 11.75 GPM. The CAD's
under-vane grooves feed each vane from the inlet as it slides out and empty it into the outlet as it slides in, so the
vanes pump back nearly what [calcs/displacement.py](../calcs/displacement.py)'s formula takes off for them. The size
itself (e, L, the vanes) is unchanged; only its figures are.

## D46: Part numbers: the team's R3-xx

Decided on 2026-12-08, while building the BOM ([bom.md](bom.md)). It supersedes [D19](#d19-assembly-coded-part-numbers)
and answers [Q39](open-questions.md#answered).

- The parts in the Onshape model keep the team's numbers, after their part names: R3-00 the assembly, R3-01 housing to
  R3-14 motor, R3-15a rotor key and R3-15b hub key.
- Bought parts, fasteners and consumables that have no Onshape number carry on from R3-16, in BOM order: dowels,
  O-rings, screws, then the parts not in the CAD (can O-ring, hub nut, washer) and the assembly oil.

Update (2026-12-10): the team's CAD of 2026-12-09 draws the hub nut (R3-23) and washer (R3-24), and the four motor
screws (R3-21). Their numbers stay; only the can O-ring (R3-22) and the oil (R3-25) are still outside the model
([bom.md](bom.md#rows-not-in-the-cad)).

Why:

- The numbers are already on the team's first drawings (R3-04 cam ring, R3-06 rotor), and they match the Onshape
  names, so a part is found in the model by its number.
- D19's ranges would have shown at a glance which parts make up the field repair cartridge. That grouping is kept in
  [serviceability.md](serviceability.md) instead.

## D47: Socket head cap screws: ASTM A574

Decided on 2026-12-08, while building the BOM. Every socket head cap screw (cover, can, housing to adapter, adapter to
motor) is alloy steel to ASTM A574, black oxide. The low-head cover screws are the same alloy steel, black oxide.

Why:

- It is the most common socket head cap screw and the strongest of the usual choices (proof stress 140,000 psi up to
  1/2 in, check), which gives the most preload margin for the cover at 300 psig. Standard torque values apply
  ([screw torques](bom.md#screw-torques)).
- All the screws are outside the refrigerant, so they need no R-134a compatibility check.
- Granta isn't used to choose bought fasteners. Its AISI 4140 quenched and tempered record stands in for A574 in the
  [standard parts chart](materials.md#standard-parts-in-granta-reference-only), at 148–182 ksi yield.

Against: black oxide gives little protection if the basement floods ([requirements.md](requirements.md)). 18-8
stainless doesn't rust but has about half the strength. Zinc-plated alloy screws need baking against hydrogen
embrittlement. Both were weighed and not chosen.

## D48: Anti-rotation pin: press fit in the housing, clearance hole in the rear plate

Chosen on 2026-12-10, after the check of the team's drawings
([drawing check](manufacturing.md#drawing-check-2026-12-10)). It updates
[D45](#d45-physical-design-locked-at-the-2026-12-08-cad) for these two holes.

The 3/16 × 1/2 dowel pin (R3-17) that stops the pumping cartridge turning in the housing:

- **Housing (R3-01):** a press fit. Hole Ø0.1873 +0.0002/−0 in, 0.300 ±0.005 in deep to full diameter, at R1.300 in
  basic at the top, position Ø0.003 in to A and B. The pin stays in the housing.
- **Rear end plate (R3-05):** a clearance hole. Ø0.1950 +0.0010/−0 in, 0.250 ±0.005 in deep, at R1.300 in basic at
  the top, position Ø0.002 in to A and B. Datum B is the plate's two ring-dowel holes, which already fix its rotation,
  so the workbook's third datum, C, isn't needed.

Why:

- **Stack S6 needs it.** With the pin pressed into both parts, as in the CAD of 2026-12-08, the plate's hole has to
  line up with the pin within the cartridge's float in the housing bore, and S6 fails all three ways: about 24% of
  assemblies would need the pin or the cartridge forced. With the clearance hole it passes all three ways, with
  0.00035 in to spare in the worst case ([tolerance analysis](manufacturing.md#tolerance-analysis)).
- **It is the team's own design.** The tolerance workbook's Changes sheet has the press fit in the housing and the
  clearance hole in the plate, the tracker has the clearance hole in the plate, and the team's drawings R3-05 and
  R3-01-PC of 2026-12-10 draw them that way. The CAD has had neither pair: the 2026-12-08 export pressed the pin into
  both parts, and the 2026-12-09 revision leaves it loose in both, so it can drop out when the cartridge comes out
  ([CAD check](functional-design.md#cad-check), point 5).
- **Service:** the cartridge lifts off the pin, which stays in the housing, so a field repair never has to pull a
  pressed pin.

To do: the next Onshape export should have the housing's hole back at Ø0.1873 (check it with `calcs/cad_check.py`),
and the housing drawing R3-01, which draws its hole Ø0.195, goes back to Ø0.1873.

Update (2026-12-10): the team's CAD of 2026-12-10, both the parts file and the assembly, has the housing's hole back
at Ø0.1873, but the rear plate's hole is Ø0.1873 too, so the pin is pressed into both, as on 2026-12-08, and stack S6
fails ([CAD check](functional-design.md#cad-check), point 5). The plate's hole still has to go back to Ø0.1950, as
drawing R3-05 already has it.

## D49: Bought-part drawings, made in code on the team's template

Chosen on 2026-12-10. The handout wants a drawing of every part, bought ones included, with fasteners the only
exception ([requirements.md](requirements.md#drawings-and-cad)). No bought part had one.

- **Made in code, not in Onshape.** [cad/drawings/bought_parts.py](../cad/drawings/bought_parts.py) draws each sheet
  on the team's own B-size template (the Onshape DXF received 2026-12-10, kept as received in
  `cad/drawings/2026-12-10/template/`), so the sheets match the team's set. The views are hidden-line projections of a
  3D model, in third angle; the title block is filled in and a revision table is added at Initial Release, which the
  template lacks. The PDFs and DXFs are in [cad/drawings/bought/](../cad/drawings/bought/). This is an exception to
  [D6](#d6-tooling)'s rule that the drawings we hand in come from Onshape. The parts we make are still drawn there.
- **Nine drawings:** R3-10, R3-11 and R3-12 (the coupling), R3-14 (the motor), R3-15a and R3-15b (the keys), R3-16
  and R3-17 (the dowel pins) and R3-18 (the cover O-ring). Not drawn: the screws, nut and washer, which are fasteners
  ([D20](#d20-fasteners-in-the-bom)); the oil, a consumable; and the can O-ring R3-22, whose size comes from KTR.
- **The coupling is drawn as KTR's MINEX-S SA 60/8**, the first candidate ([bom.md](bom.md#magnetic-coupling)), with
  KTR's catalog sizes rather than the hubs and can in the team's CAD. Its notes require the can to be rated 300 psig
  at 150 °F, confirmed by KTR in writing, and the rotors to be bored 0.500 and 0.625 in H7 with ANSI B17.1 keyways,
  which KTR doesn't make as standard (its keyways are metric, DIN 6885).
- **The dowel pins and keys get drawings too**, as the safer reading of "every part but fasteners". The keys are
  bought already cut and rounded (McMaster-Carr 98870A696 and 98870A664, 1008–1045 carbon steel, undersized to ASME
  B17.1 Class 1) instead of being cut from key stock. McMaster lists no 316 rounded keys in these sizes, and the maker
  sets a bought part's material. Plain carbon steel in dry R-134a and POE oil is usual inside refrigeration
  compressors (check).

Why:

- **A bought part's drawing names the part and shows its envelope and interfaces.** Taking those from the makers'
  own data (WEG's STEP, KTR's tables, the catalog pages) traces every size to a script, and it is quicker than
  redrawing nine parts in Onshape while the team fixes its own drawings.
- **One template keeps the set uniform**: the same border, title block, tolerance block and notes style as the team's
  drawings.

What the drawings turned up is recorded as known issues of the locked design
([D45](#d45-physical-design-locked-at-the-2026-12-08-cad)), not changed: KTR's can and rotors don't match the team's
CAD ([known issues](functional-design.md#known-issues-in-the-locked-design)).

Still to do: the DRAWN name in the title blocks is blank; the vendor part numbers marked (check) in
[references.md](references.md#bought-part-drawings) are to confirm before an order.

Update (2026-12-10): the hub nut R3-23 and washer R3-24 are now drawn too, at the user's request, by the same script.
This entry had left them out as fasteners, and [D20](#d20-fasteners-in-the-bom) gives fasteners no drawing. The screws
still get none. Both are drawn at the sizes of their standards, which are the sizes the team's CAD of 2026-12-09
draws:

- **R3-23, hex jam nut 3/8-24 UNF-2B**, ASME B18.2.2 (2010, Table 4): 0.551–0.562 in across flats, 0.628–0.650 in
  across the corners, 0.210–0.227 in thick, double chamfered. The CAD draws 0.5625, 0.650 and 0.227 in.
- **R3-24, Type A plain washer 3/8 N** (narrow, the SAE series), ASME B18.21.1, which replaced B18.22.1: bore 0.406
  +0.015/−0.005 in, outside 0.812 +0.015/−0.007 in, 0.051–0.080 in thick (0.065 in basic). The CAD draws 0.406,
  0.812 and 0.065 in.

Their material, finish, maker's part number and locking aren't chosen yet ([Q21](open-questions.md),
[Q35](open-questions.md)), so the title blocks say "not yet chosen" and a note says so. The washer's sheet also notes
that its bore sits on the root fillet of the shaft's thread in the CAD
([CAD check](functional-design.md#what-it-means-1), point 3). The sheets are to be reissued once those are chosen.

## D50: O-rings: HNBR, Parker compound N1239-70

Chosen on 2026-12-10, answering [Q37](open-questions.md#answered). The front cover O-ring (R3-18) is Parker 2-243
N1239-70: size AS568-243 in compound N1239-70. The can O-ring (R3-22) takes the same compound once KTR gives its
size.

Why:

- **HNBR suits both fluids.** Marco Rubber's chart rates HNBR excellent with R-134a and with POE oil, and EPDM only
  good ([references.md](references.md#supplier-sources)).
- **N1239-70 is a Parker HNBR made for refrigerant.** A distributor's datasheet for it says "well suited for
  refrigerant service, including R134a", at 70 Shore A, rated −26 °F to 300 °F. That covers −20 °F to 150 °F, with
  6 °F to spare at the cold end.

The choice rests on the makers' charts, not on Granta. To check: Parker's own data for N1239-70 (Parker's site
refused automated reading), and its rating with POE oil, which the datasheet doesn't mention.

## D51: Final design: the team's hand-in

The course is over. The design the team handed in is the final design: the files dated 2026-12-10 in
[submission/](../submission/), which the user downloaded on 2026-12-21
([references.md](references.md#received-2026-12-21-the-hand-in)): the assembly and its parts as STEP, the 14 main
drawings and the bought-part drawings as PDF, the presentation and the supporting documents. On 2026-12-21 the user also
exported the team's Onshape document again ([references.md](references.md#received-2026-12-21-a-later-export)): the same
design, plus the raw castings and their molds, which the hand-in has only as drawings.

What it is:

- **The 2026-12-10 revision of the locked design ([D45](#d45-physical-design-locked-at-the-2026-12-08-cad)).** The
  hand-in's assembly measures exactly as the snapshot of 2026-12-10
  ([CAD check](functional-design.md#the-hand-in-and-the-later-export)): single-lobe, e = 0.070 in, L = 0.579 in,
  7 vanes. Counted exactly, it sweeps 0.794–0.801 in³/rev, 12.38–12.48 GPM ideal at 3600 RPM
  ([swept volume](functional-design.md#swept-volume-of-the-cad)), as the team's own 0.795 in³/rev in the presentation
  has it; the 0.754 in³/rev and 11.75 GPM of D45 came from a first-order formula. The
  [known issues](functional-design.md#known-issues-in-the-locked-design) of the locked design are the final design's.
- **Part numbers** ([Q44](open-questions.md#answered)): the machined castings are R3-01-PC, R3-02-PC and R3-13-PC,
  made from the raw castings R3-01-CAST, R3-02-CAST and R3-13-CAST, with cores R3-01-CORE and R3-13-CORE, as on the
  drawings handed in and in R3-00's BOM. This replaces [D46](#d46-part-numbers-the-teams-r3-xx)'s R3-01, R3-02 and
  R3-13 for these three parts; the [BOM](bom.md) uses them. R3-00 numbers the fasteners and the can O-ring, R3-19 to
  R3-24, in another order than the BOM and the bought-part drawings; the BOM keeps its own.
- **Bearings** ([D16](functional-design.md#bearing-trade-study)): product-lubricated sleeve bushings of
  antimony-impregnated carbon-graphite (R3-09, material by [D43](#d43-bushings-in-antimony-impregnated-carbon)),
  the team's working choice since 2026-12-03. Drawing R3-09 asks for a grade rated to at least 85,000 psi·ft/min in
  R-134a with POE. The PV check that D16 waited on was never run (check).
- **Ports** ([Q14](open-questions.md#answered), [Q29](open-questions.md#answered)): SAE J1926-1 straight-thread
  O-ring bosses, −20 (1 5/8-12 UN-2B) suction and −16 (1 5/16-12 UN-2B) discharge, for the customer's fittings, which
  carry the port O-rings (R3-00, note 7). The larger port is the inlet, as the CAD check assumed
  ([Q34](open-questions.md#answered)).
- **Consumables** ([Q21](open-questions.md#answered)): POE oil ISO VG 32 on the hub nut's threads at assembly, and no
  thread locker (R3-00, note 2).
- **Lubrication** ([D8](#decision-log), [Q3](open-questions.md)): left open. The design takes the worse case,
  oil-free wear, with POE oil only at assembly.

What the final design leaves undone:

- **[D15](#d15-integral-isolation-valves)'s isolation valves** are not on the pump: its ports are plain bosses.
- **[D48](#d48-anti-rotation-pin-press-fit-in-the-housing-clearance-hole-in-the-rear-plate)'s clearance hole** in the
  rear end plate: the CAD has pressed the pin into both parts since 2026-12-10, and the drawing R3-05 handed in draws
  the plate's hole as a press fit too, so stack S6 fails
  ([drawing check](manufacturing.md#drawing-check-2026-12-21)).
- **The drawings:** none is ready to release; of the 14 handed in, 9 need minor fixes and 5 major. R3-00 gives no
  torques ([drawing check](manufacturing.md#drawing-check-2026-12-21)).
- **The cost per pump:** the presentation gives none, though the handout asked for it
  ([economics.md](economics.md#rough-cost-per-pump)).
- **The adapter's raw casting**, as the Onshape document models it, has its motor flange at the finished thickness, so
  it machines 0.142 in thinner than drawn ([raw castings](manufacturing.md#raw-castings-2026-12-21)).

Kept as they were before the hand-in: the cost estimate of $1,060–3,160 per pump
([economics.md](economics.md#rough-cost-per-pump)), which the raw castings don't change by more than 1%; the PDFs of
2026-12-10 (design calculations, cost and economic choices, material comparison); and the text-to-cad models, which
read the 2026-12-10 file. What was still open at the end is in
[open-questions.md](open-questions.md#left-open-at-the-projects-end).

Update (2026-12-21): first written the same day on the Onshape export of 2026-12-21, taken then for the hand-in. The
hand-in itself came to the repo a few hours later: it is the 2026-12-10 design, and that export a later copy of it. This
entry now says so. The surface classing is no longer counted as settled: the classed copy reached the Onshape document,
but the hand-in has no classing file ([Q45](open-questions.md)). Later the same day the size's swept volume was counted
exactly from the CAD ([calcs/swept_volume.py](../calcs/swept_volume.py)): 0.80 in³/rev, not 0.754.
