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
- **In the CAD of 2026-12-10:** the pin hole is Ø0.1873 again, the press fit [D48](decisions.md) wants
  ([CAD check](functional-design.md#cad-check), point 5).
- **In the hand-in:** the same housing ([D51](decisions.md)). The team's Onshape model, exported again on 2026-12-21,
  also models the raw casting R3-01-CAST and its mold split. As planned: parting at the rear face, every pattern wall
  drafted the right way, 0.142 in of stock on the end faces. Not as planned: the bore core leaves 0.224 to 0.527 in a
  side ([raw castings](#raw-castings-2026-12-21)).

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
- **In the hand-in:** the same cover ([D51](decisions.md)). The export of 2026-12-21 also models the raw casting
  R3-02-CAST and its two-part mold: parting at the flange's rear face, and 0.142 in of stock or more on every machined
  face ([raw castings](#raw-castings-2026-12-21)).

### 03/05 End plates

Close both sides of the pumping chamber. Their lapped inner faces seal against the rotor and vane sides, the main
leak path ([Q31](open-questions.md)). Kidney ports and outer-face pockets connect the chamber to the galleries, and
under-vane grooves feed the vane roots. Each plate holds a carbon bushing that sets the shaft axis; the rear plate's
bushing flange also takes the shaft's axial thrust ([Q35](open-questions.md)). 05 is the mirror of 03, plus the
anti-rotation pin hole.

- **Route (chosen):** continuous-cast bar → saw → CNC turn → mill ports and grooves and precision-bore, in one
  clamping → mill outer-face pockets → double-disc grind → press in bushing → finish-bore bushing ID → lap inner
  face with the bushing in place → clean → inspect. The bushing goes in before lapping, as the team's drawings R3-03 and
  R3-05 have it (2026-12-10), so its end is lapped flush with the face, 0 to +0.0001 in, as stack S1 needs. The
  order of the finish-bore and the lap is to confirm (check).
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
- **In the CAD of 2026-12-10** (the parts file and the assembly): the pin hole in 05 is Ø0.1873 again, a press fit
  like the housing's, against [D48](decisions.md)'s Ø0.1950 clearance hole, so stack S6 fails
  ([CAD check](functional-design.md#cad-check), point 5).

### Other made parts

From the tracker; routes not yet written up by the team.

| Part | Route and checks in the tracker |
|---|---|
| 04 Cam ring | Bore honed; dowel holes jig-bored; the bore is located from the dowel holes in the process plan. Material not stated in the tracker; set on 2026-12-03 to gray iron A48 Class 40 continuous-cast bar, the end plates' stock ([D40](decisions.md)). |
| 06 Rotor | Steel (AISI 4140, [D41](decisions.md)), slots cut by wire EDM from the slot-root holes, which give the start points; keyway broached; gas nitrided to AMS 2759/6; grind stock ≤ 0.002 in per side after nitriding. Keyway depth 0.719/0.729 in to the far side of the bore, as on the team's drawing R3-06 (2026-12-10). The tracker's 0.719 ±0.005 in would let the keyway come out shallower than the key stands above the shaft, so the rotor would bind on the key. |
| 07 Vanes, 09 Bushings | Antimony-impregnated carbon-graphite from a supplier ([D39](decisions.md), [D43](decisions.md)), to confirm it can make them as drawn: vane tip R0.25 in, vane length 0.5786 ±0.0001 in; the rear bushing's flange is the shaft thrust face. Bushings are finish-bored after pressing into the end plates. |
| 08 Shaft | 17-4PH, H1025, with HVOF WC-Co coating ([D42](decisions.md)); shoulder fillets r ≥ 0.03 in; thread relief on the 3/8-24 end; grind stock on the journals. |
| 11 Containment can | 316L, bought with the magnetic coupling: rated at least 300 psig at 150 °F, and to UL 207 ([Q28](open-questions.md)). |
| 13 Motor adapter | Cast in gray iron A48 Class 30 ([D44](decisions.md)): draft, parting line, cored side windows. Pilot 4.505/4.503 in, position Ø0.004 in to A and B; motor face parallel within 0.002 in to A. An optional pump-end pilot register would cut the stack S8 offset from 0.029 to about 0.015 in (to decide). In the CAD of 2026-12-08 ([CAD check](functional-design.md#cad-check)): drafted, with the outside at 6° and the ears at 3°, parting at the face that bolts to the housing. The bore and the four side windows draw the other way, so they come from a core. The housing screws thread 0.500 in through its four new bolt ears. Rounds R0.1, under the tracker's R0.12. In the CAD of 2026-12-09: the core is reshaped, widest at Y 3.14 in and drafted both ways from there, so its core box splits there (check), and the pilot bore is drafted 6°, Ø4.481 to Ø4.395 in, under the motor's Ø4.500 in spigot. The pilot must be a straight machined bore to the 4.505/4.503 in above ([CAD check](functional-design.md#cad-check), points 1 and 7). In the CAD of 2026-12-10 (the parts file and the assembly), the inside and the windows draw one way again, to the rear from the housing joint, so the core box needn't split. The windows also run forward out through the face that bolts to the housing, so that face is four pads and the adapter is four legs off the motor ring until it is bolted on: check that the legs stay true while the joint face and pilot are machined, and whether the outer magnet hub, open through the slots, needs a guard. The pilot is still drafted ([CAD check](functional-design.md#cad-check), point 7). |

## Raw castings (2026-12-21)

The team's Onshape model also holds each sand-cast part as cast, with its mold split into halves and cores. They came
out in the export of 2026-12-21, after the course ([cad/2026-12-21__castings/](../cad/2026-12-21__castings/),
[references.md](references.md#team-cad)); the hand-in has the castings as drawings only (R3-01-CAST, R3-02-CAST,
R3-13-CAST). [calcs/casting_stock.py](../calcs/casting_stock.py) measures each casting against its machined part in the
assembly as handed in. Stock is how far the casting reaches past a machined face, along the face's normal, read 0.05 in
or more inside the face's edges. Every number here is from `uv run calcs/casting_stock.py`.

| Casting | Casting, in³ | Machined, in³ | Machined away | Casting, lb | Cost estimate's casting, lb |
|---|---|---|---|---|---|
| R3-01-CAST housing, ductile iron | 114.91 | 87.03 | 27.88 in³ (24%) | 29.4 | 25.6 |
| R3-02-CAST front cover, ductile iron | 40.25 | 33.51 | 6.75 in³ (17%) | 10.3 | 9.9 |
| R3-13-CAST motor adapter, gray iron | 43.69 | 40.64 | 3.05 in³ (7%) | 11.4 | 12.2 |

The cost estimate took each casting as 1.15 times its machined weight ([economics.md](economics.md)). The team's
castings come to 1.320, 1.201 and 1.075 times, which adds $3.44 to $10.33 to the cost per pump, under 1% of the
estimate. The estimate is left as presented.

**Mold split.** The parting planes are where the CAD check put them ([process routes](#process-routes)):

| Casting | Parting plane | Pattern | Cores |
|---|---|---|---|
| Housing | Its rear face, Y 2.182 | All in the lower half, drawn out to the rear | One, 51.1 in³: the bore and galleries, running out past the front face (Y −2.307) to Y −3.06 as a print |
| Front cover | The flange's rear face, Y −2.033 | Flange in the front half, spigot in the rear half | None |
| Motor adapter | Its front face, the joint to the housing, Y 1.898 | All in one half, drawn out to the front | One, 173.4 in³: the whole inside and the four windows, as long as the casting |

**Draft.** Every wall the pattern forms is drafted at least the planned 2° and draws the right way, on the housing (39
walls: 2° on the flange and bolt ears, 3° on the port bosses, 6° on the body) and on the cover (2), with one fault on
the adapter: the 0.142 in of stock added to its joint face, Y 1.898 to 2.04, is drafted the wrong way on all 28 walls
of the four bolt ears. That is 3° of back draft, so the pattern would drag the sand there; the ears' rims behind it
lie up to 0.007 in outside the casting. The ears' own walls draw the right way.

**Machining stock** (plan 0.12 in):

| Casting | Surface | Stock, in | Means |
|---|---|---|---|
| Housing | Front and rear faces | 0.142 | As planned |
| Housing | Rear-wall face in the bore (datum A, stack S5) | 0.142, down to 0.012 at its outer edge | As planned, but for its edge next to the bore wall, where the cast corner is rounded (check) |
| Housing | Bore Ø4.375 | 0.224 to 0.527 | Two to four times the plan: the core is undersize, as the 2026-12-10 drawing check found from the DXF. A core sized to the plan would save iron and boring time |
| Housing | Port boss faces | 0.040 to 0.167 | Under the plan at one end: the cast face is drafted 3° and the machined face isn't |
| Housing | Port bores, −20 (Ø1.547) and −16 (Ø1.234) | More than the plan | Both are bored mostly from solid: the cast holes are much smaller |
| Front cover | Flange rear face, spigot end | 0.142 | As planned |
| Front cover | Spigot Ø4.373 | 0.149 to 0.150 at its end, 0.162 and more near the flange | As planned |
| Motor adapter | Joint pads and motor face | 0.142 | As planned |
| Motor adapter | Front face of the motor flange | None: 0.142 outside the casting | See below |

What it means:

1. **The adapter's motor flange is too thin as cast.** The casting has the flange at its finished 0.500 in, moved
   0.142 in to the rear to give the motor face its stock. So the flange's front face, the R0.5 rounds at the ends of
   the four windows and part of the four motor bolt holes lie up to 0.142 in outside the casting, and the pilot bore
   up to 0.052 in. Faced to length, the flange comes out 0.142 in thinner than its 0.500 in. The casting drawing
   R3-13-CAST shows the same ([drawing check](#drawing-check-2026-12-21)). The flange needs its 0.142 in added, not
   moved.
2. **The adapter's joint-face stock is back-drafted** (draft, above).
3. **The housing's bore core leaves two to four times the planned stock.** About a quarter of the casting, 27.88 in³,
   is machined away.
4. **The models disagree slightly on some as-cast faces.** The housing's R0.1 rounds and blends where the galleries
   meet the bore lie up to 0.033 in outside the casting, and the adapter's window walls up to 0.007 in. These faces
   should be the same in both models; nothing is machined there, so the casting's shape governs (check).

Everything else has at least the planned stock.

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

The team's workbook, *R3 Vane Pump · Tolerance analysis*, first pass of 2026-11-30, received 2026-12-10
([notes/tolerance-analysis-2026-11-30.xlsx](../notes/tolerance-analysis-2026-11-30.xlsx),
[references.md](references.md#received-2026-12-10)). It has one sheet per stack, S1 to S8, plus a summary, the method
and the design changes the stacks led to. [calcs/tolerance_stacks.py](../calcs/tolerance_stacks.py) reads it and works
every stack out again; every number in this section comes from that script (`uv run calcs/tolerance_stacks.py`).
Inches throughout; a gap is positive when there is clearance. The write-up of 2026-12-01 still isn't in the repo.
For the report and slides, [docs/tolerance-stacks.xlsx](tolerance-stacks.xlsx) is a short version of the team's
stacks: a summary row per stack and one small block of contributors each, as values, written by
[calcs/tolerance_sheet.py](../calcs/tolerance_sheet.py).

**Method:** a vector loop per stack, in the class method: one gap per loop, radii not diameters (a diameter enters at
half), and position and runout zones as ± zero-length vectors. Limits that aren't equal are first turned into a
mid-limit ± half-range, so a slot of 0.1252 +0.0003/−0 counts as 0.12535 ± 0.00015. The Monte Carlo builds 200,000
assemblies (seed 559). Each size is normal about its mid-limit, with σ a third of its half-range, cut off at its
limits. Each position or runout error is a vector in a random direction inside its zone, and each dowel or screw float
lies anywhere inside its clearance circle. S3, S6 and S8 add these as vectors in 2-D, so errors sideways to the gap
barely change it and the spread comes out narrower than RSS. A stack passes worst case or RSS when both limits sit
inside the requirement, and passes Monte Carlo with none of the 200,000 out of spec.

**The class method** is the ME559 *Tolerance Analysis* lecture ([references.md](references.md#course-material)).
Worst case puts every part at its limit at once. It all but guarantees that every pump assembles and works, but it
often forces tight, costly tolerances. RSS treats part sizes as spread statistically, so the tolerances in a loop add
as the square root of the sum of their squares. Monte Carlo builds many random assemblies within the tolerances and
reports how many fail. The lecture also shows SolidWorks TolAnalyst, which needs the tolerances in a SolidWorks
model; our CAD is in Onshape ([D6](decisions.md#d6-tooling)).

### Results: all eight stacks pass

With the team's tolerances, every stack passes all three ways at the 68 °F build. The GD&T evaluation workbook of the
same date (not in the repo) has 23 of 23 fits passing, 44 of 44 GD&T zones OK and 2 fastener checks open.

| Stack | What must hold | Required | Mean | Worst case | RSS | Monte Carlo mean, σ | Out of spec (ppm) | Worst case / RSS / Monte Carlo | Largest share of the RSS variance |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Rotor side clearance (rotor floats between the end plates) | 0.00060 to 0.00160 | 0.00110 | 0.00080 to 0.00140 | 0.00094 to 0.00126 | 0.00110, 0.00005 | 0 | PASS / PASS / PASS | Cam ring thickness, 40% |
| S2 | Vane side clearance (vanes slide freely between the end plates) | 0.00060 to 0.00160 | 0.00140 | 0.00120 to 0.00160 | 0.00126 to 0.00154 | 0.00140, 0.00005 | 0 | PASS / PASS / PASS | Cam ring thickness, 50% |
| S3 | Rotor-to-cam radial gap at TDC (sealing gap, no rotor–ring contact) | 0.00050 to 0.00600 | 0.00312 | 0.00115 to 0.00510 | 0.00244 to 0.00381 | 0.00312, 0.00026 | 0 | PASS / PASS / PASS | Dowel float in ring holes (radial), 19% |
| S4 | Vane-to-slot clearance (vane slides freely, does not rock or leak) | 0.00030 to 0.00080 | 0.00055 | 0.00030 to 0.00080 | 0.00037 to 0.00073 | 0.00055, 0.00006 | 0 | PASS / PASS / PASS | Vane slot width (PROPOSED limits), 69% |
| S5 | Cover flange gap (the cover clamps the cartridge before its flange lands) | 0.00200 to 0.0200 | 0.01000 | 0.00390 to 0.0161 | 0.00632 to 0.0137 | 0.01000, 0.00122 | 0 | PASS / PASS / PASS | Cover spigot length, flange face to spigot face, 67% |
| S6 | Anti-rotation pin always enters the rear-plate hole (assembly) | ≥ 0 | 0.00472 | 0.00035 to 0.00910 | 0.00261 to 0.00684 | 0.00418, 0.00044 | 0 | PASS / PASS / PASS | Pin hole position in housing, 50% |
| S7 | Pin can never hold the cartridge off the housing rear wall (axial) | ≥ 0.0100 | 0.0500 | 0.0300 to 0.0700 | 0.0378 to 0.0622 | 0.0500, 0.00407 | 0 | PASS / PASS / PASS | Pin length, 3/16 × 1/2, 67% |
| S8 | Outer magnet hub to containment can, smallest running gap | ≥ 0.0500 | 0.1400 | 0.1115 to 0.1685 | 0.1230 to 0.1570 | 0.1292, 0.00428 | 0 | PASS / PASS / PASS | Adapter float: screws in housing clearance holes (no register), 83% |

What each stack means for the design:

- **S1, S2: side clearances.** The ring (0.5800), rotor (0.5788) and vanes (0.5786) are each held to ±0.0001 in, as
  matched pairs, and the bushing ends are lapped flush to +0.0001 in. The rotor then has 0.0008–0.0014 in in all,
  0.0004–0.0007 in a face if centred. The lower limit keeps a liquid film over 0.0002 in of plate flatness; the upper
  one, 0.0008 in a face, is the team's limit on face leakage, which grows with the gap cubed. The ring's thickness is
  the largest share in both.
- **S3: the rotor never touches the ring.** It passes 0.003 in from the bore at the top; the worst case leaves
  0.00115 in. The largest share is the ring dowels' float in their Ø0.1880–0.1882 holes. The workbook leaves out the
  bushing and rotor-bore running clearances, because the hydraulic load (about 115° from the top) and gravity both
  push the rotor away from the top (team's reasoning; the load's direction isn't checked against the vane-pocket
  model).
- **S4: the vane slides but doesn't rock.** 0.0003–0.0008 in. The lower limit lets the carbon vane swell slightly in
  refrigerant; the upper one stops it rocking, wearing the slot edge and leaking under-vane liquid. It passes only
  with the slot change below. Rule #1 (the envelope rule) keeps form error inside the size limits, so it isn't added.
- **S5: the cover clamps the cartridge.** The cover's flange stands 0.004–0.016 in off the housing, so its spigot
  always lands on the front plate first. The cover's radial O-ring seals whatever that gap is.
- **S6, S7: the anti-rotation pin.** The rear plate always goes over the pin, with 0.00035 in to spare in the worst
  case; the housing's pin-hole position is half the variance. The cartridge can then turn at most 0.40° on the pin,
  against 2° allowed (the housing ribs overlap the plate port ends by 5°, team's figure). The pin always clears the
  bottom of the plate's hole by at least 0.030 in, so it can't hold the cartridge off the housing's rear wall, and at
  least 0.185 in of it reaches into the plate.
- **S8: the outer magnet hub clears the can.** At least 0.112 in of the 0.140 in gap is left. The adapter's float on
  its screws in the housing's Ø0.406 holes is 83% of the variance. A pilot register at the pump end would cut the
  offset from 0.029 to about 0.015 in (team's figure); the team made it optional, as the stack passes without it.

The pin's load: 25 in·lbf of reaction torque at the 1.30 in radius is 19 lbf, 696 psi of shear on the 3/16 in pin.
The workbook's 25 in·lbf is close to the model's highest running peak at the CAD size, 23.9 in·lbf
([motor](functional-design.md#motor)). At the team's 90 in·lbf slip torque for the coupling it is 69 lbf and
2,507 psi, still small for a hardened pin (check against ASME B18.8.2).

### The team's changes from the stacks

The workbook's Changes sheet, and where each stands in the locked CAD of 2026-12-08 ([D45](decisions.md)):

| # | Part | Change | Stack | In the CAD of 2026-12-08 |
|---|---|---|---|---|
| 1 | 06 Rotor | Vane slot 0.1252/0.1255 in, was 0.1252/0.1256, with the vane at 0.1248 | S4 | Slot 0.1252 nominal; the limits go on the drawing |
| 2 | 01 Housing | New anti-rotation pin hole: Ø0.1873 +0.0002/−0, 0.300 ±0.005 deep, at R1.30 at the top; position Ø0.003 to A and B. A 0.0001–0.0005 in press fit on the pin | S6, S7 | As drawn |
| 3 | 05 Rear plate | New pin hole: Ø0.1950 +0.0010/−0, a clearance hole, 0.250 ±0.005 deep, at R1.30 at the top; position Ø0.002 to A, B and C (A and B are enough: B, the two ring-dowel holes, already fixes rotation, as the team's drawing R3-05 has it) | S6, S7 | 0.250 deep at R1.30, but Ø0.1873, a press fit ([below](#checked-against-the-locked-cad)). The clearance hole is chosen in [D48](decisions.md) (2026-12-10) |
| 4 | Assembly | One dowel pin, 3/16 × 1/2, ASME B18.8.2 hardened ground, standard series | S6, S7 | As drawn |
| 5 | 06 Rotor | Raised hub ring (Ø0.84 × 0.0003 in a side) dropped for now: Onshape couldn't add a 0.0003 in step. A rotor pushed to one side runs on a liquid film against that plate | S1, S2 | Plain rotor |
| 6 | 13 Adapter | Optional pilot register at the pump end | S8 | Not drawn: screws only |

With the slot as it was (0.1252/0.1256), S4 would fail all three ways:

| Case | Required | Mean | Worst case | RSS | Monte Carlo mean, σ | Out of spec (ppm) | Worst case / RSS / Monte Carlo |
|---|---|---|---|---|---|---|---|
| S4 with the slot limits before the workbook's change, 0.1252/0.1256 | 0.00030 to 0.00080 | 0.00060 | 0.00030 to 0.00090 | 0.00038 to 0.00082 | 0.00060, 0.00007 | 3,415 | FAIL / FAIL / FAIL |

### Checked against the locked CAD

The physical design is locked at the CAD of 2026-12-08 ([D45](decisions.md)), so what follows is recorded as known
issues, not changes ([CAD check](functional-design.md#known-issues-in-the-locked-design)). The workbook's sizes match
the CAD's wherever both give one: ring 0.5800, rotor 0.5788 and Ø3.100, vane 0.5786 and 0.1248, slot 0.1252, cam bore
Ø3.246 at e = 0.070, ring dowel holes Ø0.1881, cover spigot 0.885, housing depth 3.455, end plates 1.000, housing bore
Ø4.375, pin holes 0.300 and 0.250 deep at R1.30, outer hub Ø2.80 over a Ø2.52 can. Three things differ:

| Case | Required | Mean | Worst case | RSS | Monte Carlo mean, σ | Out of spec (ppm) | Worst case / RSS / Monte Carlo |
|---|---|---|---|---|---|---|---|
| S3 with the rear plate's dowel float, as in the CAD | 0.00050 to 0.00600 | 0.00312 | 0.00100 to 0.00525 | 0.00243 to 0.00382 | 0.00312, 0.00027 | 0 | PASS / PASS / PASS |
| S6 with the rear plate's pin hole a press fit, as in the CAD: the hole must line up with the pin within the cartridge's float | ≥ 0 | 0.00082 | -0.00325 to 0.00490 | -0.00128 to 0.00293 | 0.00028, 0.00043 | 238,320 | FAIL / FAIL / FAIL |
| S8 with the can's float on its screws (no register), as in the CAD | ≥ 0.0500 | 0.1400 | 0.0960 to 0.1840 | 0.1170 to 0.1630 | 0.1256, 0.00684 | 0 | PASS / PASS / PASS |

1. **S3 leaves out the rear plate's dowel float.** S3 has the ring dowels loose in the ring and the front plate, but
   in the CAD they are loose in the rear plate too (Ø0.1881 holes, [dowels](functional-design.md#dowels)). Counted
   like the front plate's, at half, the worst case falls from 0.00115 to 0.00100 in: still a pass.
2. **S6 fails with the rear plate's pin hole as drawn.** The CAD has it at Ø0.1873, the housing's press-fit size,
   where the workbook and the tracker have a Ø0.1950 clearance hole. With the pin pressed into both parts, the plate's
   hole has to line up with the pin within the cartridge's float in the housing bore, 0.00082 in on average, against
   up to 0.0035 in of position error in the three zones. About 24% of assemblies would need the pin or the cartridge
   forced. The workbook's clearance hole passes. In the team's CAD of 2026-12-09 the plate's hole is Ø0.1950 (change
   3), so this failure is gone as drawn. But the housing's hole is Ø0.1950 too, where change 2 has a Ø0.1873 press
   fit, so the pin is loose in both parts. Settled on 2026-12-10: [D48](decisions.md) keeps the plate's clearance
   hole and puts the housing's back to the Ø0.1873 press fit, the workbook's design, so S6 stands as in the results
   table. The model has to follow ([CAD check](functional-design.md#cad-check), point 5). The team's CAD of
   2026-12-10, both the parts file and the assembly, does half of it: the housing's hole is back at Ø0.1873, but so
   is the plate's, a press fit against D48, so the failure above applies again until the plate's hole goes back to
   Ø0.1950.
3. **S8 leaves out the can's own float.** The drawn can has no register: its six 1/4-20 screws in Ø0.281 holes are all
   that centre it, so it can sit up to 0.0155 in off the shaft axis. Added, the worst-case gap falls from 0.1115 to
   0.0960 in, still over 0.050. The same float takes 22% of the 0.0700 in gap between the inner magnet hub and the
   can, which no stack checks. The can is bought with the coupling ([Q28](open-questions.md)), so the maker's drawing
   settles both; the drawn can stands in until then.

### Temperature

The stacks are at the 68 °F build. The workbook's only thermal note is on S1, the gray iron ring against the 4140
rotor: −0.00005 in per 100 °F. The carbon parts move more, since carbon-graphite expands about 2–3 µstrain/°F against
6.0 for the gray iron ring and plates (a class value from [materials.md](materials.md), not the supplier's grade:
check).

| Stack | Required | At 68 °F | At −20 °F | At 150 °F | Result at −20 °F / 150 °F |
|---|---|---|---|---|---|
| S1, ring against rotor (the workbook's note) | 0.00060 to 0.00160 | 0.00080 to 0.00140 | 0.00084 to 0.00144 | 0.00076 to 0.00136 | PASS / PASS |
| S1, with the carbon bushings free to slide in their bores (a bound) | 0.00060 to 0.00160 | 0.00080 to 0.00140 | 0.00022 to 0.00098 | 0.00096 to 0.00136 | FAIL / PASS |
| S2, ring against carbon vanes | 0.00060 to 0.00160 | 0.00120 to 0.00160 | 0.00100 to 0.00145 | 0.00134 to 0.00179 | PASS / FAIL |
| S3, cam bore against rotor at the top | 0.00050 to 0.00600 | 0.00115 to 0.00510 | 0.00126 to 0.00521 | 0.00105 to 0.00500 | PASS / PASS |
| S4, rotor slot against carbon vane | 0.00030 to 0.00080 | 0.00030 to 0.00080 | 0.00025 to 0.00076 | 0.00034 to 0.00085 | FAIL / FAIL |

- **S2 opens past its leakage limit when hot.** At 150 °F the vane ends gain up to 0.00019 in, and the worst case
  reaches 0.00179 in against 0.0016. 150 °F is the case that sets volumetric efficiency ([D34](decisions.md)).
- **S1 may close when cold, through the bushings.** Each bushing's sleeve runs 0.875 in from its flange seat to the
  plate face. If it could slide in its bore, at −20 °F its end would stand 0.00023–0.00031 in further proud, and the
  rotor's worst-case clearance would fall to 0.00022 in: under the 0.0006 in film limit, though not touching. The
  press fit should hold the sleeve with the plate (check). At 150 °F the ends sink below the plate face, and the face
  sets the gap.
- **S4 misses each limit by about 0.00005 in**: the slot in the 4140 rotor closes on the carbon vane when cold and
  opens when hot.
- **S3 moves by about 0.0001 in** and passes at both ends.

### Side gap and leakage

The workbook's upper limit on the rotor's side clearance, 0.0008 in a face, was set "for 10 gpm"; the locked size sweeps
12.38–12.48 GPM ([D45](decisions.md), [swept volume](functional-design.md#swept-volume-of-the-cad)). The vane-pocket
model hasn't been run at the CAD's size, so whether S1's worst case, 0.0007 in a face with the rotor centred, still
gives 85% at 150 °F ([D34](decisions.md)) is open ([Q31](open-questions.md)). The rotor floats on its key, and with
nothing to centre it, it can run against one plate. With the worst-case 0.0014 in all on one face, face leakage is 4
times that of the rotor centred.

### How it was checked

- **Against the workbook:** the script stops unless its worst-case and RSS limits match the workbook's formulas; they
  agree to within 1e-15 in. Its Monte Carlo means and σ agree with the team's pasted values to within 0.00001 in,
  with no assembly out of spec in either. The draws differ, since the random sequences do.
- **By hand:** S3's Monte Carlo σ is the root sum of the vertical spreads: five zones at (0.00025/3)² each, the
  ring's dowel float 0.0003²/4 and the front plate's (0.00015)²/4 (uniform in a circle), the bore 0.00005² and the
  rotor (0.000125/3)², which give 0.000259 in, as in the workbook. S6's Monte Carlo mean is the linear 0.004725 in less
  the mean size of the radial misalignment, 0.000687 × √(2/π) = 0.000548 in, so 0.00418 in. S2 at 150 °F:
  0.0016 + (0.580 × 6.0 − 0.5786 × 2.0) × 10⁻⁶ × 82 = 0.00179 in.
- **Validation:** none. The tolerances are the team's, not yet checked against what the processes hold.

### Still to do

From the tracker: list which manufacturability changes touch which stack, redraw those loops, rerun all three
methods, add stacks for new critical gaps (for example O-ring squeeze and extrusion gap if the cover or housing bore
changes), and recheck each GD&T zone: no larger than its functional limit, no smaller than the process can hold. Each
Onshape variable change goes into a change log with old and new values, which the reruns read from.

From the checks above: the cover O-ring's squeeze and extrusion gap, and the inner magnet hub to the can, have no
stack yet; the stacks don't carry temperature; and the side-gap limit needs the vane-pocket model at the CAD's size.
When the team sends a new workbook, `uv run calcs/tolerance_stacks.py <workbook.xlsx>` checks it the same way.

## Surface classing

The team coloured every face of the 12 parts it makes by class, in an Onshape parts export of 2026-12-10
([references.md](references.md#team-cad)). The classes say which faces are machined, which of those are critical, and
which stay as cast. The drawings and process plans need that. The team never wrote down what each colour means. The
key below follows how the team used the colours. "Critical" is tied to the [tolerance stacks](#tolerance-analysis), the
seals and the [drawing datums](#teams-drawing-plan). The classed copy this section ends with was imported into the
team's Onshape document by 2026-12-21, but the hand-in has no classing file, so whether the team took up the key isn't
shown ([Q45](open-questions.md), [references.md](references.md#team-cad)).

[calcs/surface_classing.py](../calcs/surface_classing.py) checks the team's colours, applies the fixes below, and
writes the result to [cad/2026-12-10__Mag_pump_parts_classed.step](../cad/2026-12-10__Mag_pump_parts_classed.step).
Every number in this section comes from that script (`uv run calcs/surface_classing.py`). The team's assembly export
of later that day has the same parts, but one colour per part and none of the class colours
([CAD check](functional-design.md#cad-check)), so the classing is only in the parts file so far.

| Colour | Class | Which faces |
|---|---|---|
| Orange | Critical | A face that seals, runs against another part, or locates a part (a datum, pilot, press or dowel fit), or whose size or position is in a stack S1–S8 |
| Yellow | Machined | Every other machined face, to general tolerance |
| Blue | As-cast | Formed by the pattern, not machined |
| Amber | As-cast, cored | Formed by a core, not machined |

Chamfers and small rounds keep the team's colour. So do bolt holes that are in no stack. The team made the housing's
and the adapter's orange and the cover's yellow, and either reading holds.

### What the team's export had

The script checks three things: every face has one of the four colours, faces repeated round the shaft axis share a
class, and faces of two parts that touch or run together (within 0.002 in) share a class.

- **2 grey faces:** the notch in the cam ring's outside diameter. Grey isn't one of the four colours.
- **5 sets of repeated faces in two classes.** In the housing's galleries, one of each 4 corner rounds is blue where
  the other 3 are yellow. In the adapter's side windows, 2 of each 8 blends are amber and the rest blue: the team had
  started on the window faces and not finished.
- **23 of the 38 touching pairs in two classes.** For example:
  - The housing bore is orange, but the cam ring's and end plates' outside diameters in it are yellow.
  - The end plates' sealing faces are orange, but the cam ring's end faces against them are yellow.
  - The housing's rear face is orange, but the adapter's four faces that bolt to it are blue.
  - The housing's rear wall is orange, but the rear plate's and the bushing flange's faces on it are yellow.
  - The shaft is orange, but the rotor's bore on it is yellow.
  - The shaft's keyseats are orange, but the keys in them are yellow.

The checks can't see two more gaps, as the mating part isn't in the file. The adapter's motor face and pilot bore are
blue, as if left as cast, though both are machined datums ([motor adapter](#other-made-parts)). The cover's O-ring
groove and flange face are yellow, though the groove seals and the flange face is in stack S5.

### Fixes

The fixes change 119 faces. Each must find the number of faces in its row, or the script stops, so a part that changes
in a later export is caught.

| Part | Faces | Found | Changed from | To | Why |
|---|---|---|---|---|---|
| 04 Cam Ring | End faces | 2 | 2 yellow | orange | Its thickness is the largest share of both side clearances (S1, S2) and is in the cover clamp (S5); the end plates seal on them |
| 04 Cam Ring | Outside diameter, Ø4.375 | 1 | 1 yellow | orange | The cartridge's outside diameter in stack S6, a fit in the housing bore |
| 04 Cam Ring | Dowel holes, Ø0.1881 | 2 | 2 yellow | orange | Datum B; the dowels' float in them is the largest share of stack S3 |
| 04 Cam Ring | Notch in the outside diameter | 2 | 2 grey | yellow | A machined mark; grey isn't one of the four classes |
| 03 Front End Plate | Outer face | 1 | 1 yellow | orange | Plate thickness is in stack S5. The rear plate seats on the housing's rear wall (its datum A, stack S7); the cover's spigot clamps the front plate and seals its outer-face pockets |
| 05 Rear End Plate | Outer face | 1 | 1 yellow | orange | Plate thickness is in stack S5. The rear plate seats on the housing's rear wall (its datum A, stack S7); the cover's spigot clamps the front plate and seals its outer-face pockets |
| 03 Front End Plate | Outside diameter, Ø4.375 | 1 | 1 yellow | orange | The cartridge's outside diameter in stack S6 |
| 05 Rear End Plate | Outside diameter, Ø4.375 | 1 | 1 yellow | orange | The cartridge's outside diameter in stack S6 |
| 03 Front End Plate | Bushing bore, Ø0.875 | 1 | 1 yellow | orange | The bushing's press fit; its position to the dowel holes is in stack S3 |
| 05 Rear End Plate | Bushing bore, Ø0.875 | 1 | 1 yellow | orange | The bushing's press fit; its position to the dowel holes is in stack S3 |
| 03 Front End Plate | Dowel holes, Ø0.1881 | 2 | 2 yellow | orange | The dowels' float in them is in stack S3 |
| 05 Rear End Plate | Dowel holes, Ø0.1881 | 2 | 2 yellow | orange | The dowels' float in them is in stack S3 |
| 03 Front End Plate | Seat for the bushing's flange | 1 | 1 yellow | orange | The bushing's flange seats on it (the bushing's datum A); in the rear plate, the shaft's thrust goes through it (Q35) |
| 05 Rear End Plate | Seat for the bushing's flange | 1 | 1 yellow | orange | The bushing's flange seats on it (the bushing's datum A); in the rear plate, the shaft's thrust goes through it (Q35) |
| 05 Rear End Plate | Anti-rotation pin hole and its floor | 2 | 2 yellow | orange | The hole's size, position and depth are in stacks S6 and S7 |
| 09 Bushing | Outside diameter, Ø0.875 | 1 | 1 yellow | orange | Its press fit in the end plate, and its datum B; its wall variation is in stack S3 |
| 09 Bushing | Flange's outer face | 1 | 1 yellow | orange | The thrust face for the shaft's collar (Q35); it also bears on the housing's rear wall |
| 09 Bushing | Flange's underside | 1 | 1 yellow | orange | It seats on the end plate: the bushing's datum A |
| 06 Rotor | Bore, Ø0.6255 | 1 | 1 yellow | orange | Datum B: the outside diameter's runout to it is in stack S3, and it fits the shaft's rotor seat |
| 08 Shaft | Shoulder at Y 2.20 | 1 | 1 yellow | orange | The inner magnet hub seats against it, and the hub nut clamps the hub to it (Q35) |
| 08 Shaft | Keyseats for the rotor key and the hub key | 10 | 10 orange | yellow | To match the rotor's keyway and the keys, which the team made yellow: a standard key fit, in no stack |
| 08 Shaft | Free diameters, thread and ends | 5 | 5 orange | yellow | No fit, seal or running face: the Ø0.625 between the collar and the hub seat, the collar's outside, the 3/8-24 thread and the two ends |
| 02 Front Cover | O-ring groove | 3 | 3 yellow | orange | The gland of the O-ring that seals the front joint |
| 02 Front Cover | Flange face | 1 | 1 yellow | orange | Its distance from the spigot's end face is the largest share of stack S5 |
| 01 Housing | Galleries | 28 | 4 blue, 24 yellow | amber | As-cast from the core: the galleries draw the other way from the outside, so the core forms them (CAD check, cast parts). The drilled Ø0.125 holes to the can space stay yellow |
| 13 Motor Adapter | Motor face | 1 | 1 blue | orange | The motor's C-face seats on it: parallel within 0.002 to A |
| 13 Motor Adapter | Pilot bore | 1 | 1 blue | orange | It centres the motor: position Ø0.004 to A and B, stack S8. It must become a straight machined bore (CAD check, point 1) |
| 13 Motor Adapter | Faces that bolt to the housing | 4 | 4 blue | orange | Datum A: they seat on the housing's rear face, which is orange |
| 13 Motor Adapter | Window walls, corners and blends, and the rounds inside | 44 | 40 blue | amber | As-cast from the core: the inside and the four side windows draw to the rear, the other way from the outside (CAD check, cast parts). The team had begun this: 2 of each set of 8 window blends were amber |

### Result

Area of each class, in in², after the fixes:

| Part | Faces | Orange, in² | Yellow, in² | Blue, in² | Amber, in² |
|---|---|---|---|---|---|
| 01 Housing | 210 | 137.17 | 1.15 | 99.03 | 22.66 |
| 02 Front Cover | 28 | 42.67 | 5.99 | 39.79 | — |
| 03 Front End Plate | 36 | 35.76 | 21.06 | — | — |
| 04 Cam Ring | 8 | 27.93 | 0.08 | — | — |
| 05 Rear End Plate | 38 | 35.91 | 21.06 | — | — |
| 06 Rotor | 62 | 22.38 | 2.07 | — | — |
| 07 Vane | 10 | 0.69 | — | — | — |
| 08 Shaft | 30 | 7.16 | 3.41 | — | — |
| 09 Bushing | 7 | 5.56 | 0.56 | — | — |
| 13 Motor Adapter | 161 | 44.87 | — | 78.89 | 75.56 |
| 15a Rotor Key | 6 | — | 0.40 | — | — |
| 15b Hub Key | 6 | — | 0.51 | — | — |

All 602 faces now have one of the four classes. No set of repeated faces has two classes, and none of the 38 touching
pairs does. The classed file is the team's file with only its face colours changed. 47 faces that had their own
colour point at a new one, and 72 faces that took their part's colour get one of their own. No other entity in the file
changes. Read back, every part has the same volume and every face has the class it was given.

![The 12 parts the team makes, moved apart along the shaft and coloured by class](figures/classing/classed_exploded.png)

*The 12 parts in the classed file, moved apart along the shaft. Orange: critical. Yellow: machined. Blue: as-cast.
Amber: as-cast from a core (the housing's galleries and the adapter's inside). Drawn with text-to-cad
(`cad step snapshot`).*

What to know about the result:

- **Onshape stays the master** ([D6](decisions.md#d6-tooling)). The fixes table is the list for the team to make in
  Onshape. Until they do, the next export will have the same gaps.
- **Amber and yellow look alike** in shaded views, as the picture shows. A colour further from yellow for cored faces,
  such as grey, would read better on slides (to agree with the team).
- **The adapter's pilot bore is orange** for the straight machined bore it has to become. The CAD still draws it
  drafted 6° under the motor's spigot ([CAD check](functional-design.md#cad-check), point 1).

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
professor whether he wants SLOF labels on the drawings, as they aren't standard ASME; the answer isn't recorded, and
the final drawings carry none ([Q38](open-questions.md)). The status is from the
[drawing check](#drawing-check-2026-12-21) of the drawings as handed in; the drawing numbers are the team's final ones
([D51](decisions.md)).

| Drawing | Status (as handed in) | Main callouts planned |
|---|---|---|
| R3-04 Cam ring | Drawn; minor fixes | Datums A = rear face, B = 2X dowel holes |
| R3-06 Rotor | Drawn; minor fixes | Datums A = face, B = bore; keyway depth 0.719/0.729 in |
| R3-03 Front end plate | Drawn; minor fixes | Ports (profile 0.005 in), under-vane grooves, bushing bore, dowel holes, lapped face |
| R3-05 Rear end plate | Drawn; major fixes | As R3-03, plus the anti-rotation pin hole ([D48](decisions.md)) |
| R3-07 Vane | Drawn; minor fixes | Thickness and length ±0.0001 in; tip R0.25 in with profile 0.001 in |
| R3-08 Shaft | Drawn; minor fixes | Journals; rotor seat runout 0.0005 in to A-B; keyseats by position; 3/8-24 thread; H1025 and HVOF notes |
| R3-09 Bushing | Drawn; minor fixes | A = flange face, B = OD; ID finish-bored after pressing |
| R3-01 Housing | Only the surface-class sheet now; not handed in | Parting line, draft, gates and risers; SAE J1926-1 ports; pin hole; impregnation and leak-test notes. All moved to R3-01-PC |
| R3-01-PC Housing | The machined housing's only dimensioned drawing ([Q44](open-questions.md#answered)); minor fixes | As R3-01 |
| R3-01-CAST Housing casting (was R3-01-R) | Drawn, with its mold and core sheets; major fixes | Not in the plan: the raw casting, with machining stock |
| R3-02-PC Front cover (file *R3-02 Front Cap*, its sheet 2 the R3-02 surface classes) | Drawn; minor fixes | Spigot, O-ring groove, flange holes |
| R3-02-CAST Front cover casting (was R3-02-R) | Drawn; minor fixes | Not in the plan: the raw casting, with machining stock |
| R3-13-PC Motor adapter | Drawn; major fixes | Pilot 4.505/4.503 in, position Ø0.004 in to A, B; motor face parallel 0.002 in to A |
| R3-13-CAST Motor adapter casting (was R3-13-R) | Drawn, with its core; major fixes | Not in the plan: the raw casting and core, with machining stock |
| R3-00 Assembly | Drawn; major fixes | Exploded view with balloons, section view, BOM in the upper-left corner |

Heat-treat and coating specs go on the drawings: rotor gas nitrided to AMS 2759/6; shaft 17-4PH H1025 with HVOF
WC-Co. Every drawing is exported to PDF and every part to STEP.

The bought parts' drawings, R3-10 to R3-12, R3-14, R3-15a, R3-15b, R3-16 to R3-18, R3-23 and R3-24, aren't in this
plan: they are made in code on the team's template ([D49](decisions.md)), in
[cad/drawings/bought/](../cad/drawings/bought/), with the maker and the maker's part number in a note. The hub nut
R3-23 and washer R3-24 are fasteners, drawn at the user's request; their material and part numbers aren't chosen yet.
The can O-ring, R3-22, waits for its size from KTR.

### Drawing check (2026-12-21)

The 14 drawings the team handed in, as PDFs made on 2026-12-10 after the DXFs we checked that day
([submission/Drawings (PDF)/](../submission/), [references.md](references.md#received-2026-12-21-the-hand-in)),
checked on 2026-12-21 against our redlines of 2026-12-10 ([below](#drawing-check-2026-12-10)), the
[tolerance stacks](#tolerance-analysis), the decisions, the [BOM](bom.md) and the CAD as handed in
([D51](decisions.md)). The check was first made on the DXFs that Onshape exported again on 2026-12-21
([cad/drawings/2026-12-21/](../cad/drawings/2026-12-21/)), then each PDF was compared with them. Twelve are the same
sheets. R3-01-CAST and R3-02-CAST were handed in with the 2026-12-10 general tolerance of ±0.005 in, and R3-00 differs
as its row says. R3-01, the housing's surface-class sheet, wasn't handed in. Sizes marked (check) were measured off a
drawing, not read from it.

What the team fixed before handing in:

- **Materials are on every sheet** and match [D37–D44](decisions.md). R3-07 and R3-09 spell antimony "ANITIMONY".
- **The housing's machining moved to R3-01-PC,** now its only dimensioned drawing: datums A (rear-wall face), B (bore)
  and C (pin hole); the bore Ø4.3764/4.3750 in and its depth 3.455 ±0.002 in, as stacks S5 and S6 have them; the pin
  hole Ø0.1875/0.1873 in at position Ø0.003 in, as [D48](decisions.md) has it; the SAE J1926-1 ports; the ferritizing
  anneal, vacuum impregnation, 450 psig proof test and helium leak test. R3-01 became the surface-class sheet, and
  wasn't handed in.
- **R3-02-PC** has the spigot at Ø4.373 ±0.001 in, always under the bore, and its six holes located. **R3-13-PC** has
  datums and its grade of iron. R3-04's position frames have Ø, and R3-07's chamfers are 4X.
- **The part numbers are settled:** -PC for the machined castings, -CAST for the raw castings, -CORE for the cores
  ([Q44](open-questions.md#answered), [D51](decisions.md)).

What didn't change: the checked, finish and weight boxes are empty on every sheet, and there is no revision table on
any drawing or on the template. R3-08 is the 2026-12-10 sheet with one note removed.

| Drawing | 2026-12-10 | Handed in | Worst left |
|---|---|---|---|
| R3-00 Assembly | Major fixes | Major fixes | Note 1 stops at "TORQUE, AS-RECEIVED THREADS: ITEM", so the sheet gives no torque (the 2026-12-10 sheet had them, under the BOM's); R3-19 to R3-24 name other parts than in the BOM and the bought-part drawings handed in with it; row 19's O-ring is nitrile where note 4 says HNBR; the keys are 316 stainless where the BOM has carbon steel; no section view; the hub nut only snug, with no locking ([Q35](open-questions.md)) |
| R3-01 Housing | Major fixes | Not handed in | Now only the surface-class sheet. In the export of 2026-12-21 its blank sheet 1 also claims DWG NO. R3-01-PC, in "CAST IRON" |
| R3-01-PC Housing | Major fixes | Minor fixes | Pin hole has no depth (S7); the rear 6X 1/4-20 aren't called out; the 5/16-18 tap drill is Ø0.275 in, above the thread's largest minor diameter, about 0.263 in (check), and 0.55 in of thread where the cover screw reaches 0.590 in (our 2026-12-10 redline's 0.50 in was short too); a position tolerance on a plane |
| R3-01-CAST Housing casting | Major fixes | Major fixes | The bore core is undersize: 0.224 to 0.527 in a side to machine ([raw castings](#raw-castings-2026-12-21)); no gates or risers; as-cast sizes on the title block's ±0.005 in, with no casting tolerance standard (the export of 2026-12-21 has ±0.021 in); the core sheet's note names the adapter's parts; notes give 6° draft and R0.1 fillets where the views have 2°/3° and R0.12 |
| R3-02-PC Front cover | Major fixes | Minor fixes | O-ring groove root not dimensioned; spigot length 0.885 in with a tolerance of zero, where S5 takes ±0.003 in; the spigot dimensioned twice, once on the title block's ±0.005 in |
| R3-02-CAST Front cover casting | Minor fixes | Minor fixes | No gates or risers; as-cast sizes on ±0.005 in, with no casting tolerance standard; core notes on a part with no core; machined faces not marked |
| R3-03 Front end plate | Minor fixes | Minor fixes | Bushing counterbore 0.125 in at ±0.005 in (S5); the note holding the bushing end flush to 0.0001 in is gone (S1) |
| R3-04 Cam ring | Minor fixes | Minor fixes | Bore edges broken 0.005–0.010 in, a leak path past the vane tips; a blank sheet 2 |
| R3-05 Rear end plate | Major fixes | Major fixes | The pin hole is now Ø0.1883/0.1873 in, following the CAD, where on 2026-12-10 it was D48's Ø0.1950 in clearance hole, so S6 fails; the ring dowel holes are still a press fit; the counterbore and flush note as R3-03 |
| R3-06 Rotor | Minor fixes | Minor fixes | No sizes before nitriding for the slots and bore; three (P) marks with no note to explain them |
| R3-07 Vane | Minor fixes | Minor fixes | Only the misspelt material and the empty title-block boxes |
| R3-08 Shaft | Minor fixes | Minor fixes | Front journal and rotor seat not sized; no HVOF thickness or zones; keyseat depths from the axis; fillets R0.03 at every shoulder, where the CAD's hub seat is sharp ([Q43](open-questions.md)) |
| R3-09 Bushing | Minor fixes | Minor fixes | Finished ID Ø0.6264–0.6269 in against the plates' Ø0.6265–0.6270 in |
| R3-13-PC Motor adapter | Major fixes | Major fixes | Still no Ø4.505/4.503 in pilot: the bore is the CAD's Ø4.395 in, drafted 6°, so the motor's Ø4.500 in spigot can't enter; the pilot's position Ø0.004 in frame sits on the 4.680 in step |
| R3-13-CAST Motor adapter casting | Major fixes | Major fixes | The motor flange is drawn at its finished 0.500 in, so it machines down to 0.358 in (measured from the DXF, check; [raw castings](#raw-castings-2026-12-21)); 0.011–0.054 in a side to bore the pilot (check); no parting line, gates, risers or tolerance standard; a Ø0.004 in position on a raw casting |
| Template (in the export of 2026-12-21; not handed in) | — | — | No revision table; still carries note 3 on (P) tolerances, so every new sheet starts with it |

R3-00's BOM against [bom.md](bom.md): the quantities all match, and items 1, 2 and 13 carry the -PC numbers the BOM
now uses. Within the drawing, the rows, balloons and notes agree. Against the BOM, items 20 and 21 and items 23 to 25
come in another order, so R3-19 to R3-24 name other parts: R3-00 has R3-19 as the cover screw, R3-22 as the hub nut,
R3-23 as the washer and R3-24 as the can O-ring, where the BOM and the bought-part drawings R3-23 and R3-24 have the
nut and the washer. Items 10 to 12 name no maker, model or magnet material, and item 11 says 316L where KTR's can is
1.4571 ([Q28](open-questions.md)). In the DXFs of 2026-12-21, rows 17 to 24 lost their descriptions, an export fault;
the PDF has them. The BOM in [bom.md](bom.md) is the reference.

None of the drawings is ready to release: of the 14 handed in, 9 need minor fixes and 5 major. The cartridge drawings
are close, as on 2026-12-10. The motor adapter, the rear end plate, the housing casting and the assembly drawing carry
the faults that would stop production: the motor can't go on, the pin can't be assembled without force, and the torques
are missing.

### Drawing check (2026-12-10)

The team's drawings came as Onshape DXF exports on 2026-12-10, in two batches the same day
([references.md](references.md#received-2026-12-10)). Each was checked against the team's CAD, the locked snapshot of
2026-12-08 ([D45](decisions.md)) and its revision of 2026-12-09 ([CAD check](functional-design.md#cad-check)), the
[tolerance stacks](#tolerance-analysis), the routes above and the decisions. The second
batch changed only R3-01-PC (pin hole located, the six tapped holes put on a Ø5.250 in bolt circle), R3-01-R (a mold
sheet and a core sheet added) and R3-02-R (one wrong note line removed, and a mold section added that shows the
parting line at the flange's rear face). Two sets went back to the team the same day,
as PDFs: redlines, cut down to the worst mistakes on each drawing, and corrected drawings with those fixes made, as a
guide for the changes in Onshape. Their DXFs are in [cad/drawings/2026-12-10/](../cad/drawings/2026-12-10/). On a
corrected drawing, an underlined size is not to scale: the shape behind it still has to change in Onshape (the R3-01
pin hole, the R3-01-R core, the R3-13 pilot, the R3-13-R motor flange and core), and the section views of R3-00 and
R3-13 still have to be drawn there. Some values on the corrected drawings are suggestions to confirm, not decisions:
the casting tolerance grade (ISO 8062-3 DCTG 10), the gate and riser positions, the rotor's sizes before nitriding,
the shaft's coating thickness and the split lock washer under the hub nut, which isn't in [bom.md](bom.md).

None of the drawings is ready to release. The cartridge, rotor, vane and shaft drawings are close: their datums and
tolerances mostly match the stacks. The housing, the motor adapter and the casting drawings need the most work.

| Drawing | Verdict | Worst mistakes |
|---|---|---|
| R3-00 Assembly | Major fixes | Note 1 torques well under the [BOM](bom.md#screw-torques)'s; item and part numbers differ from the BOM; no section view; hub nut not locked ([Q21](open-questions.md)); O-ring nitrile in the BOM row, HNBR in note 4 ([Q37](open-questions.md)) |
| R3-01 Housing | Major fixes | No dimensions at all, so none of the housing's stack callouts (S5–S8); pin hole drawn Ø0.195 in, not the Ø0.1873 in press fit ([D48](decisions.md)); no thread or port callouts; no material or pressure-test notes |
| R3-01-PC Housing | Major fixes | A second drawing of the machined housing ([Q44](open-questions.md)); pin hole and tapped holes located, but with no depth, thread or position tolerance; no material |
| R3-01-R Housing casting | Major fixes | Bore cored far undersize, with several times the planned 0.12 in of stock (measured from the DXF, check); no parting line, gates or risers; no casting tolerance standard; no grade of iron; the core sheet's note names the motor adapter's parts |
| R3-02 Front cover | Major fixes | Spigot Ø4.373 in on the title block's ±0.005 in, so it can be larger than the Ø4.375 in bore; O-ring groove root given as a radius at ±0.005 in; spigot length 0.885 in at ±0.005 in where stack S5 assumes ±0.003 in; holes not located; no grade of iron |
| R3-02-R Front cover casting | Minor fixes | No grade of iron; no casting tolerance standard; no gates or risers (the parting line, added in the second batch, is right); core notes on a part with no core; machined faces not marked |
| R3-03 Front end plate | Minor fixes | Bushing counterbore 0.125 in deep at ±0.005 in, so the carbon flange can stand above the face the cover clamps (stack S5) |
| R3-04 Cam ring | Minor fixes | Position frames without Ø; bore edge break 0.005–0.010 in, a leak path past the vane tips |
| R3-05 Rear end plate | Major fixes | Ring dowel holes called as a press fit, Ø0.1873–0.1875 in, unlike the ring and front plate (Ø0.1880–0.1882 in); the counterbore as R3-03. The pin hole is right ([D48](decisions.md)) |
| R3-06 Rotor | Minor fixes | Material and nitriding not in the title block; slots and bore toleranced after nitriding with no finishing pass after it |
| R3-07 Vane | Minor fixes | Material not named; root chamfers 2X where the part has four |
| R3-08 Shaft | Minor fixes | Front journal (datum A) and rotor seat not sized; HVOF coating with no thickness or zones; keyseat depths given from the axis |
| R3-09 Bushing | Minor fixes | No material; finished ID Ø0.6264–0.6269 in against the plates' Ø0.6265–0.6270 in |
| R3-13 Motor adapter | Major fixes | No motor pilot: the only bore is the raw Ø4.395 in cored hole; no axial sizes; no datums; no grade of iron |
| R3-13-R Motor adapter casting | Major fixes | No machining stock on the motor face and too little in the pilot bore (measured from the DXF, check); no parting line or casting tolerance standard; no grade of iron |

On almost every sheet the material is blank or just "cast iron", note 3 explains tolerances marked (P) when almost
none are marked, the checked, finish and weight boxes are empty, and there is no revision table (best added to the
team's template). The exploded-view draft of 2026-11-15 is replaced by R3-00, and the template isn't a drawing.

The drawings follow the 2026-12-09 revision where it changed the parts: the cover's Ø0.531 × 0.100 in deep
counterbores, the bushing's Ø1.120 in flange, and the hub nut and washer on R3-00 are all in it
([Q41](open-questions.md#answered), [Q42](open-questions.md#answered)). Where the drawings still differ from the CAD
(recorded, not changed, under [D45](decisions.md)):

- The anti-rotation pin holes: R3-05 has the plate's Ø0.1950 in clearance hole, as the 2026-12-09 CAD does, and
  R3-01-PC has the housing's Ø0.1873 in press fit, which [D48](decisions.md) chooses. R3-01 and the 2026-12-09 CAD
  have Ø0.1950 in the housing too.
- R3-05's ring dowel holes are a press fit, where the CAD has the dowels loose in every part (probably a slip).
- R3-08's note 7 puts R0.03 in fillets at every shoulder, but the hub-seat shoulder is sharp in the CAD
  ([Q43](open-questions.md)).
- R3-00 numbers the machined castings R3-01-PC, R3-02-PC and R3-13-PC ([Q44](open-questions.md)).

Three places where the drawings were right and these docs were wrong, corrected on 2026-12-10: the rotor keyway depth,
0.719/0.729 in ([other made parts](#other-made-parts)); pressing the bushing in before lapping the plate
([end plates](#0305-end-plates)); and the rear plate's pin-hole position, to A and B only
([the team's changes](#the-teams-changes-from-the-stacks)).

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
