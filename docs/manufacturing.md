# Manufacturing

Rubric: *understanding of manufacturing processes* (17.5%).

## Volume

At 7,000 units/yr, the line builds about 28 units per working day, or 3.5 per hour on one shift. That is medium
volume:

- High enough to justify dedicated tooling with real up-front cost: die-casting dies, PM compaction tooling,
  casting patterns and core boxes for the housing, dedicated fixtures.
- Low enough that a fully automated transfer line is hard to justify. Cells of CNC machines with dedicated fixtures
  are the likely pattern.
- Each tooling choice is a fixed cost spread over 35,000 units (5 years, [D18](decisions.md)). See
  [economics.md](economics.md).

## Process candidates by component

| Component | Candidate processes | Notes |
|---|---|---|
| Cam ring (single-lobe) | Bore, then hone or grind, from casting, tube or PM blank | A round bore is cheap to hold tight. The team proposes a honed finish of 8–16 µin Ra ([vane tip wear](functional-design.md#vane-tip-wear)). |
| Cam ring (balanced) | PM blank, then profile grinding, jig grinding, or wire EDM and finish | The non-circular profile is the main cost of the balanced layout. |
| Rotor | PM steel with formed slots, then size and grind faces; or bar stock with slots ground | Slot width and squareness to the faces are critical. PM shifts cost into tooling. |
| Vanes | Carbon-graphite: mould then grind. PEEK: injection-mould then grind. Steel: precision-ground strip, cut to length | Vane thickness against the slot sets leakage and friction. |
| Side / port plates | Cast or PM blank, face-ground or lapped flat | Flatness and parallelism set the axial clearance, the main leak path. |
| Pump body | Sand-cast gray iron and CNC; or die-cast aluminium and CNC | The material choice drives the process ([materials.md](materials.md)). |
| Shaft | Turn, harden, grind journals | Standard. |
| Housing sections | Sand-cast iron, then CNC: O-ring grooves, sealing faces, bolt holes, bearing and cartridge bores, can seat, motor adapter pilot | Replaces a welded shell ([D13](decisions.md)). Sealing-face flatness and finish set static leak tightness. |
| Pumping cartridge | Ring, rotor, vanes and side plates assembled and doweled, clearances set and checked at the factory | Sold as the field repair kit ([serviceability.md](serviceability.md)). |
| Motor | Purchased 2 hp, 2-pole, 3-phase TEFC motor with a NEMA 56C face ([D35](decisions.md)), for example WEG 00236ET3E56C-S | It runs in air ([D33](decisions.md)), so a catalog motor works. It bolts to an adapter that centres the outer magnet rotor around the can. |
| Magnetic coupling | Purchased inner and outer magnet rotors | The inner rotor is encapsulated against refrigerant and oil. |
| Containment can | Metal: deep-drawn or machined. Non-metallic: molded or machined | Material open ([Q28](open-questions.md)). Part of the pressure boundary, so it is leak-tested with the housing. |
| Relief valves | Purchased | Type and set points open ([Q27](open-questions.md)). |
| Isolation valves | Purchased | — |
| Bearings, O-rings | Purchased | — |

This table is the early survey. The routes the team has chosen are under [Process routes](#process-routes).

## Process routes

From the team's notes of 2026-12-03 ([references.md](references.md#received-2026-12-03)): the manufacturing notes
for the housing, front cover and end plates, and the task tracker for the other parts. Part numbers are the team's
Onshape names (numbering open, [Q39](open-questions.md)). Materials are the team's working choices
([materials.md](materials.md#teams-choices-2026-11-30)).

### 01 Housing

Holds the pumping cartridge in bore B, contains the suction and discharge galleries and carries both SAE ports. It
is the main pressure boundary: 300 psig design ([D32](decisions.md)), 450 psig proof. The front cover closes it at the
front; the containment can and motor adapter bolt to its rear.

- **Route:** green-sand casting with one core → ferritizing anneal → clean and inspect → CNC in one clamping → deburr
  and wash → vacuum impregnation → hydrostatic proof test at 450 psig and helium leak test → paint. One clamping has
  to reach the front bore, the rear face and both side ports, which suggests a horizontal machining centre with a
  rotary table (check).
- **Rejected:** investment casting gives a better surface at a much higher price per part, and every critical surface
  is machined anyway. Iron can't be die cast, a die can't form the galleries behind the front lip, and die-cast
  aluminium is ruled out on material grounds ([materials.md](materials.md#current-choices)).
- **Material:** ductile iron ASTM A536 Grade 60-40-18 ([D37](decisions.md), 2026-12-03). The team's notes give
  EN-GJS-350-22-LT (EN 1563). Whether to add a −20 °F impact test to the order is [Q40](open-questions.md).
- **CAD changes still open (tracker):** draft of 2° on external as-cast faces and 3° in pockets, only on faces
  parallel to the pull; 0.12 in machining stock on machined faces instead of draft; choose the parting line; casting
  fillets R0.12 min; even walls around the cored galleries; gates and risers on the drawing; a 15–20° lead-in chamfer
  at the front edge of the Ø4.375 in bore, so the cover O-ring isn't cut at assembly; the can O-ring face groove on
  the rear face (placeholder AS568-232, 2.734 in ID × 0.139 in, between the can at Ø2.52 in and the screw heads at
  about Ø3.25 in, face finish Ra 32 µin or better, to confirm against the coupling maker's flange).
- **The tracker disagrees with itself on the can O-ring groove.** The task above cuts it in the housing's rear face.
  The tracker's general note assumes it is cut in the purchased can's flange, and adds it to the housing only if not.
- **In the CAD of 2026-12-08** ([CAD check](functional-design.md#cad-check)): drafted, with the parting line at the
  rear face that the adapter bolts to. Every external as-cast wall draws to the rear: the body at 6°, the port bosses
  at 3°, the flange and its new bolt ears at 2°. The galleries draw the other way at 6°, from the core, but two
  gallery end walls at the bottom have none. Left as they are by the design lock ([D45](decisions.md)): the casting
  rounds are R0.1, not R0.12; no lead-in chamfer on the Ø4.375 in bore; no can O-ring groove. The port spot faces
  are gone, and the boss faces are wider than they were.
- **In the CAD of 2026-12-09:** the two bottom gallery end walls now have 6° draft, so every as-cast wall is drafted,
  and nine more R0.1 rounds are on the bolt ears' front edges. The anti-rotation pin hole is now Ø0.1950, a clearance
  fit on the pin, where the housing should hold it ([CAD check](functional-design.md#cad-check), points 5 and 8).

### 02 Front cover

Closes the front of the housing and clamps the pumping cartridge against face A. Its spigot fits into the housing's
front lip and carries the O-ring that seals the front joint. The spigot's end face closes the front end plate's
outer-face pockets, keeping suction and discharge apart. Part of the pressure boundary: 300 psig design, 450 psig
proof.

- **Route:** green-sand casting, no core → ferritizing anneal → clean and inspect → CNC turning in two operations →
  deburr and wash → vacuum impregnation → paint → proof and helium leak test as part of the assembled pump.
- **Rejected:** turning from continuous-cast ductile iron bar (no pattern and no porosity, but the bar is sold only
  in ASTM A536 grades with no low-temperature impact guarantee); turning from steel bar (sound and tough, but more
  material and machining per part than a near-net casting; the fallback if the foundry can't cast the thick centre
  sound); die-cast aluminium (the spigot would bind in the iron housing bore at 150 °F, and die-cast porosity is a
  risk in a pressure part); investment casting (dearer, for a finish that isn't needed).
- **Material:** ductile iron ASTM A536 Grade 60-40-18, the same as the housing ([D37](decisions.md)). The team's
  notes give EN-GJS-350-22-LT.
- **Bar route reopened (check with the team):** the first rejected option above was turned down because ductile bar
  comes only in A536 grades. With A536 chosen ([D37](decisions.md)), that reason no longer holds.
- **CAD changes still open (tracker):** draft and parting line; the spigot O-ring groove for AS568-243 (4.109 in ID ×
  0.139 in), groove root Ø4.155 ±0.001 in, width about 0.187–0.192 in (check against the Parker O-Ring Handbook,
  ORD 5700); measure the flange-to-spigot length, expected 0.885 in, which stack S5 assumes.
- **In the CAD of 2026-12-08** ([CAD check](functional-design.md#cad-check)): the flange rim has 2° draft, parting at
  the flange's rear face, and the spigot is machined all over. The O-ring groove is in, root Ø4.155 in and
  0.188 in wide, and the flange-to-spigot length is 0.885 in. The O-ring is drawn half out of its groove. The front
  edge's round is R0.1, under the tracker's R0.12. On 2026-12-09 the six screw holes gained Ø0.531 in counterbores,
  0.100 in deep, machined like the holes.

### 03/05 End plates

Close both sides of the pumping chamber. Their lapped inner faces seal against the rotor and vane sides, the main
leak path ([Q31](open-questions.md)). Kidney ports and outer-face pockets connect the chamber to the galleries, and
under-vane grooves feed the vane roots. Each plate holds a carbon bushing that sets the shaft axis; the rear plate's
bushing flange also takes the shaft's axial thrust ([Q35](open-questions.md)). 05 is the mirror of 03, plus the
anti-rotation pin hole.

- **Route (chosen):** continuous-cast bar → saw → CNC turn → mill ports and grooves and precision-bore, in one
  clamping → mill outer-face pockets → double-disc grind → lap inner face → clean → press in bushing → finish-bore
  bushing ID → inspect.
- **Alternate route (casting):** green-sand casting, several plates per mould → shake out, cut off gates, shot blast
  → stress-relief anneal → inspect castings → then as the bar route from CNC turning on.
- **Why the bar route:** the notes leave this line blank. Their rejected-alternatives list gives the reason: a
  sand-cast blank brings porosity and inclusions to the lapped sealing faces, and the ports need machining anyway.
  Bar also needs no pattern and no draft.
- **Rejected:** sand casting (above); powder metallurgy (needs a press of several hundred tons and two-sided
  tooling, and the porosity leaks across a sealing plate); steel plate (no graphite, so it risks galling against
  the nitrided rotor, and costs more).
- **Material:** gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal), confirmed in
  [D38](decisions.md).
- **CAD changes still open:** every milled inside corner (ports, pockets, grooves, notches, slots) at least the
  cutter radius, e.g. R0.0625 in; port and groove edges on the inner face broken 0.005 in max; OD edges chamfered
  about 0.015 in × 45° for entry into bore B; a lead-in chamfer on the press-in side of the bushing bore; on 05, a
  lead-in chamfer on the anti-rotation pin hole; on 03, confirm the bushing flange sits below the outer face, so the
  cover clamps on iron and not on carbon; no draft or parting line (bar stock); material set to A48 Class 40. The
  tracker adds: check that the ports, under-vane grooves and groove-to-port slots (0.060 in wide × 0.030 in deep,
  pockets 0.25 in deep) can be milled with the smallest cutter radius.
- **Done 2026-11-30 (tracker):** relief notches removed and the land changed from 60° to 50°
  ([Q36](open-questions.md)).
- **Done in the CAD of 2026-12-08:** the draft is out of the end plates, as the bar route wants
  ([CAD check](functional-design.md#cad-check)).
- **In the CAD of 2026-12-09:** the anti-rotation pin hole in 05 is now a clearance hole, Ø0.1950 on the 0.1877 pin,
  as the tracker has it, but so is the housing's, so nothing holds the pin
  ([CAD check](functional-design.md#cad-check), point 5).

### Other made parts

From the tracker; routes not yet written up by the team.

| Part | Route and checks in the tracker |
|---|---|
| 04 Cam ring | Bore honed; dowel holes jig-bored; the bore is located from the dowel holes in the process plan. Material not stated in the tracker; set on 2026-12-03 to gray iron A48 Class 40 continuous-cast bar, the end plates' stock ([D40](decisions.md)). |
| 06 Rotor | Steel (AISI 4140, [D41](decisions.md)), slots cut by wire EDM from the slot-root holes, which give the start points; keyway broached; gas nitrided to AMS 2759/6; grind stock ≤ 0.002 in per side after nitriding. Keyway depth 0.719 ±0.005 in to the far side of the bore. |
| 07 Vanes, 09 Bushings | Antimony-impregnated carbon-graphite from a supplier ([D39](decisions.md), [D43](decisions.md)), to confirm it can make them as drawn: vane tip R0.25 in, vane length 0.5786 ±0.0001 in; the rear bushing's flange is the shaft thrust face. Bushings are finish-bored after pressing into the end plates. |
| 08 Shaft | 17-4PH, H1025, with HVOF WC-Co coating ([D42](decisions.md)); shoulder fillets r ≥ 0.03 in; thread relief on the 3/8-24 end; grind stock on the journals. |
| 11 Containment can | 316L, bought with the magnetic coupling: rated at least 300 psig at 150 °F, and to UL 207 ([Q28](open-questions.md)). |
| 13 Motor adapter | Cast in gray iron A48 Class 30 ([D44](decisions.md)): draft, parting line, cored side windows. Pilot 4.505/4.503 in, position Ø0.004 in to A and B; motor face parallel within 0.002 in to A. An optional pump-end pilot register would cut the stack S8 offset from 0.029 to about 0.015 in (to decide). In the CAD of 2026-12-08 ([CAD check](functional-design.md#cad-check)): drafted, with the outside at 6° and the ears at 3°, parting at the face that bolts to the housing. The bore and the four side windows draw the other way, so they come from a core. The housing screws thread 0.500 in through its four new bolt ears. Rounds R0.1, under the tracker's R0.12. In the CAD of 2026-12-09: the core is reshaped, widest at Y 3.14 in and drafted both ways from there, so its core box splits there (check), and the pilot bore is drafted 6°, Ø4.481 to Ø4.395 in, under the motor's Ø4.500 in spigot. The pilot must be a straight machined bore to the 4.505/4.503 in above ([CAD check](functional-design.md#cad-check), points 1 and 7). |

## Critical-to-function features

These are the features where tolerance drives performance, and so drives process choice:

- **Axial (side) clearance** between rotor/vanes and side plates: the largest leak path in a thin liquid.
- **Vane-to-slot clearance**: leakage and vane tilt.
- **Ring bore form and finish**: vane tip sealing and wear.
- **Bearing bore alignment** along the pump shaft: the bores sit in separate bolted sections, so the joints need
  doweled location.
- **Coupling concentricity**: the inner rotor, can and outer rotor share a small magnetic gap, so the motor adapter
  has to centre the motor on the pump shaft axis ([D33](decisions.md)).
- **Ring bore finish**: honed to 8–16 µin Ra (team proposal, [functional-design.md](functional-design.md#vane-tip-wear)).
- **O-ring sealing faces**: flatness and finish at each housing joint.

## Tolerance analysis

The team's work, from the tracker of 2026-12-03. The workbook and write-up aren't in the repo
([references.md](references.md#team-files-not-in-the-repo)), so these are the team's results, not reproduced.

**Method:** a vector loop per stack, in the class method: one gap per loop, radii not diameters, and geometric
tolerances as ± zero-length vectors. Each stack is run worst case, RSS and Monte Carlo (200,000 assemblies, seed 559;
2-D for S3, S6 and S8).

**The class method** is the ME559 *Tolerance Analysis* lecture ([references.md](references.md#course-material)).
Worst case puts every part at its limit at once. It all but guarantees that every pump assembles and works, but it
often forces tight, costly tolerances. RSS treats part sizes as spread statistically, so the tolerances in a loop add
as the square root of the sum of their squares. Monte Carlo builds many random assemblies within the tolerances and
reports how many fail. The lecture also shows SolidWorks TolAnalyst, which needs the tolerances in a SolidWorks
model; our CAD is in Onshape ([D6](decisions.md#d6-tooling)).

**First pass, 2026-11-30: all eight stacks pass.** The GD&T evaluation workbook of the same date has 23 of 23 fits
passing, 44 of 44 GD&T zones OK and 2 fastener checks open.

| Stack | Parts in the loop | Notes in the tracker |
|---|---|---|
| S1, S2 | Cam ring, rotor, vane, bushings | — |
| S3 | Cam bore, dowels, bushings, shaft, rotor | 2-D Monte Carlo |
| S4 | Vane slot, vane | Set the vane at 0.1248 in, so the slot became 0.1252 in |
| S5 | Front cover, housing depth, end plates, cam ring | Assumes a cover flange-to-spigot length of 0.885 in (to measure) |
| S6, S7 | Anti-rotation pin holes | S6 2-D |
| S8 | Motor adapter, motor | 2-D. Offset 0.029 in; about 0.015 in with a pump-end pilot register on the adapter |

**Still to do (tracker):** list which manufacturability changes touch which stack, redraw those loops, rerun all
three methods, add stacks for new critical gaps (for example O-ring squeeze and extrusion gap if the cover or housing
bore changes), and recheck each GD&T zone: no larger than its functional limit, no smaller than the process can hold.
Each Onshape variable change goes into a change log with old and new values, which the reruns read from.

## Drawing requirements

The [final deliverables](requirements.md#final-deliverables) require each made part's drawing to show its material
and process, with GD&T for size, location, orientation and form. Any part made in a reusable mold or pattern also
shows the parting line, draft angle, and gate and ejector locations, where they apply.

### Mold and pattern callouts by process

| Process | Callouts | Notes |
|---|---|---|
| Sand casting (housing sections, iron pump body, ring or plate blanks) | Parting line, draft, gates and risers, cores, machining allowance on machined faces | The pattern is reusable; the sand mold isn't. Sand casting has no ejectors. |
| Die casting (aluminium pump body) | Parting line, draft, gates, ejector pin locations, overflows | Every callout in the handout applies. |
| Injection molding (PEEK vanes) | Parting line, draft, gate, ejector locations | The vanes are ground after molding, so the drawing should show which faces are as-molded and which are ground. |
| PM compaction (rotor, ring) | Pressing direction | The die is reusable, but there is no gate, and walls parallel to the press direction normally need no draft. Whether the handout expects these callouts on PM parts is to confirm. |
| Machined from bar, tube or strip (shaft, steel vanes) | None | Material, stock form, heat treatment and finish only. |

### GD&T for the critical features

| Feature | Likely controls |
|---|---|
| Axial clearance | Flatness and parallelism of the side-plate faces; ring width against rotor and vane length |
| Vane slots | Slot width; parallelism of the slot walls and perpendicularity to the rotor faces |
| Ring bore | Size, cylindricity (profile for a balanced cam ring), surface finish (8–16 µin Ra, honed) |
| Motor adapter pilot | Concentricity or position to the pump shaft axis, so the outer rotor clears the can |
| Bearing bores across bolted sections | Position or runout of each bore to a common datum axis set by the doweled joints |
| O-ring sealing faces and grooves | Flatness, surface finish, groove dimensions per the O-ring maker's guide |

### Team's drawing plan

From the tracker of 2026-12-03. ANSI B sheets, ASME Y14.5-2018, with the university's title block. Datums for each
part: A is the face it seats on, B the feature that locates it, and C only where rotation matters. The team asked the
professor whether he wants SLOF labels on the drawings, as they aren't standard ASME; the answer isn't recorded
([Q38](open-questions.md)).

| Drawing | Status (2026-12-03) | Main callouts planned |
|---|---|---|
| R3-04 Cam ring | Rev A reference PDF, 2026-12-01; to rebuild in Onshape after the changes | Datums A = rear face, B = 2X dowel holes |
| R3-06 Rotor | Rev A reference PDF, 2026-12-01; to rebuild in Onshape after the changes | Datums A = face, B = bore; keyway depth 0.719 ±0.005 in |
| R3-03 Front end plate | Not started | Ports (profile 0.005 in), under-vane grooves, bushing bore, dowel holes, lapped face |
| R3-05 Rear end plate | Not started | As R3-03, plus the anti-rotation pin hole |
| R3-07 Vane | Not started | Thickness and length ±0.0001 in; tip R0.25 in with profile 0.001 in |
| R3-08 Shaft | Not started | Journals; rotor seat runout 0.0005 in to A-B; keyseats by position; 3/8-24 thread; H1025 and HVOF notes |
| R3-09 Bushing | Not started | A = flange face, B = OD; ID finish-bored after pressing |
| R3-01 Housing | Not started | Parting line, draft, gates and risers; SAE J1926-1 ports; pin hole; impregnation and leak-test notes |
| R3-02 Front cover | Not started | Spigot, O-ring groove, flange holes |
| R3-13 Motor adapter | Not started | Pilot 4.505/4.503 in, position Ø0.004 in to A, B; motor face parallel 0.002 in to A |
| R3-00 Assembly | Not started; BOM content ready in [bom.md](bom.md) (2026-12-08) | Exploded view with balloons, section view, BOM in the upper-left corner |

Heat-treat and coating specs go on the drawings: rotor gas nitrided to AMS 2759/6; shaft 17-4PH H1025 with HVOF
WC-Co. Every drawing is exported to PDF and every part to STEP.

### Drawing practice (team notes)

From the teammates' notes of 2026-12-03 ([references.md](references.md#received-2026-12-03)):

- **Tolerances are where the effort goes.** Concentrate on a full stack of drawings with GD&T, tolerance analysis and
  manufacturability, and use a spreadsheet to check from the drawings whether parts collide. The team's stacks are
  above ([Tolerance analysis](#tolerance-analysis)).
- **Cast parts:** use the casting tolerance charts when drawing them. Investment-cast parts, like injection-molded
  ones, get a full set of sheets (the notes say 8 for a molded part) that shows the vendor what the part should look
  like.
- **Datums matter.** True position needs basic dimensions (exact, no tolerance of their own), and basic dimensions
  must be tied to a datum.
- **No ambiguity:** continuous features, no double dimensioning (the notes put a question mark on this), the envelope
  rule and flatness.
- **No sharp corners:** radius every corner. The end-plate CAD changes above follow this.
- **Dowel pins get a tight tolerance.** They locate the end plates and cam ring to one another.
- **The rotor must never touch the ring,** or it grinds itself down; tolerance its outside diameter for that. The CAD
  of 2026-12-08 has 0.003 in between them at the top ([CAD check](functional-design.md#cad-check)).
- **The two bearing bores must line up.** They sit close together (1.580 in apart in the CAD), so the allowed
  misalignment of the bearing type sets how tightly they are aligned
  ([bearing trade](functional-design.md#bearing-trade-study)).
- **Thermal expansion matters less here.** The notes say the rotor and shaft grow and shrink, but that thermal
  analysis is less important for this assignment than tolerances.

### GD&T from the lectures

From the course GD&T lecture and the GE rotary-pump deck ([references.md](references.md#course-material)):

- **SLOF on every feature.** Each feature needs its size, location, orientation and form defined, and every
  dimension needs a tolerance. A title-block default covers dimensions that have none; the lecture's example is
  X.X ±0.1, X.XX ±0.02 and X.XXX ±0.005 in. A drawing in ± dimensions alone still leaves form and orientation
  ambiguous, which is what GD&T fixes.
- **The largest tolerance that keeps form, fit and function.** Cost climbs steeply as tolerances tighten
  ([economics.md](economics.md#economic-levers)). Put the tight ones on flat and round features, which are the
  easiest to hold.
- **Datums.** The primary datum removes 3 degrees of freedom, the secondary 2 and the tertiary 1, so changing their
  order in a frame changes what is measured. Qualify each datum feature with a form control (flatness, cylindricity).
  The datum symbol goes on a physical feature, or in line with the size dimension for a feature-of-size datum, never
  on a centre line.
- **Rule #1, the envelope rule.** The size limits of a feature also limit its form: at MMC its form must be perfect.
  It doesn't control orientation or location between features. A flatness tolerance on a face of a feature of size
  must be smaller than its size tolerance, or it adds nothing.
- **Rule #2, regardless of feature size (RFS) by default.** A tolerance applies at any size unless Ⓜ or Ⓛ is shown.
  With Ⓜ, a hole gets bonus position tolerance as it grows from its MMC size. That suits bolt clearance holes and
  makes them cheaper to pass.
- **Which controls take datums.** Form controls (straightness, flatness, circularity, cylindricity) never do.
  Orientation controls (parallelism, perpendicularity, angularity) always do. Position usually does, and the true
  position comes from basic dimensions, which always carry a geometric tolerance.
- **ASME Y14.5-2018** is the current standard (reaffirmed 2024), the one in the team's drawing plan.
- **SLOF tags.** The lecture's fully toleranced example drawing tags each callout as Size, Location, Orientation or
  Form. That is the best evidence so far for [Q38](open-questions.md).

### The GE deck's rotary pump example

The GE deck works through the GD&T of a four-vane rotary pump with a 3.10 in rotor, the same diameter as ours
([D5](decisions.md)): a housing ring, a back plate, the vanes and the rotor. Its datums for the two housing parts:

| Datum | Housing | Back plate |
|---|---|---|
| A | The two mating faces, as a width feature of size | The plate thickness, as a feature of size |
| B | The axis of the main bore | The axis of the outside diameter |
| C | The mounting foot face | The axis of one hole, to fix rotation |

The controls: bolt clearance holes at position Ø0.014 in to A, B and C; precision bores and insert holes at position
Ø0.005 in; the main bore perpendicular to A within 0.003 in; the foot face perpendicular to A and B within
0.005 in and flat within 0.003 in; other faces parallel to A within 0.005 in. For the vanes and rotor the deck only
asks the questions: vane taper, rotor coaxiality with the pump axis, parallelism and flatness of the rotor faces, and
how precise each size has to be.

What it means for us:

- **The datum pattern matches the team's plan** (A the seating face, B the locator, C only where rotation matters).
  On the cam ring the team made the two dowel holes datum B (R3-04); the end plates share those dowels, so they
  could follow the same pattern (to decide with the team).
- **Its numbers don't carry over.** Its face parallelism of 0.005 in compares with the 0.0005 in side gap the
  leakage model needs ([Q31](open-questions.md)). Our end-plate faces, ring width and rotor length need controls
  set by the stacks ([Tolerance analysis](#tolerance-analysis)), not copied from the example.

## Assembly and test

- The assembly drawing gives a torque for every threaded fastener and lists each consumable with where it's used
  ([final deliverables](requirements.md#final-deliverables)).
- Clean, dry assembly: parts free of chips, oil residue and moisture before sealing.
- Dehydrate and evacuate the housing before charging or shipping.
- Helium leak test of the assembled housing joints.
- Run-in and performance test (flow at Δp, current draw, noise).

The team's plan (tracker and manufacturing notes, 2026-12-03), with an assembly and test plan still to write:

- The housing and front cover castings are vacuum-impregnated after machining, to seal casting porosity.
- The housing gets a hydrostatic proof test at 450 psig (1.5 × the 300 psig design pressure) and a helium leak test
  before painting. The cover is proof- and leak-tested as part of the assembled pump.
- A 1,500 psig strength test if UL 207 applies (5 × 300 psig; [Q7](open-questions.md)). The cover screw torque is set
  for it: at 17.4 ft·lbf the separation factor drops to 0.95 if the torque is 20% low; 25 ft·lbf with hardened
  washers fixes it (team's fastener calculation, not reproduced; to decide).
- Washers or a clamp ring under the 1/4-20 can screws, because their heads would dent the thin 316L can flange (to
  decide).

## Remanufacturing

Returned cores come back to the factory ([serviceability.md](serviceability.md)). The steps: recover any
refrigerant, strip, clean, inspect against reuse limits, replace all wear parts and seals, rework or replace the
motor, then run the same leak and performance tests as a new unit. This needs its own floor space, inspection gauges
and reuse criteria for each part.

## To research

- Typical achievable tolerances and costs for PM rotors and rings at this size.
- How semi-hermetic compressor manufacturers build and remanufacture their housings.
- How magnetic-drive pump makers build containment cans and size couplings.
- Fixturing and in-process gauging for side clearance.
- Whether the handout's mold callouts (draft, gates, ejectors) are expected on PM parts.
