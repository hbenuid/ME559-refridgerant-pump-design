# Bill of materials

The BOM for the assembly drawing R3-00, in the drawing's format: item number, part number, description and quantity.
It goes in the upper-left corner of the sheet, with the item numbers as balloons on the exploded view
([final deliverables](requirements.md#final-deliverables)).

[calcs/bom.py](../calcs/bom.py) builds it from the assembly the team handed in ([D51](decisions.md)). The script
counts each part in the STEP and stops if a part in the file has no row, so the BOM can't miss a part. First written
2026-12-08; rerun on the 2026-12-09 file on 2026-12-10, which draws the hub nut, washer and motor screws that were
added by hand before, and on the 2026-12-10 file the same day, which changes no row. Rerun on the hand-in's file on
2026-12-21: the parts and counts are the same, and the machined castings take the team's -PC numbers.

The assembly drawing R3-00 as handed in doesn't match this BOM: its notes give no torques, and it numbers the
fasteners and the can O-ring, R3-19 to R3-24, in another order, so R3-23 and R3-24 there aren't the hub nut and
washer of the bought-part drawings. It also calls the keys 316 stainless and the cover O-ring nitrile
([drawing check](manufacturing.md#drawing-check-2026-12-21)). This BOM is the reference.

- **Part numbers** are the team's R3-xx, after the Onshape part names. Bought parts, fasteners and consumables carry
  on from R3-16 ([D46](decisions.md)). The machined castings carry -PC and are made from the raw castings -CAST, as on
  the drawings the team handed in ([D51](decisions.md), [Q44](open-questions.md#answered)).
- **Descriptions** give the material and process chosen in [D37–D44](decisions.md) for the parts we make. Bought parts
  get the maker's part number where one is chosen. Fasteners get their standard designation and torque
  ([D20](decisions.md)).
- **Screws** are alloy steel ASTM A574, black oxide ([D47](decisions.md)).
- **Onshape is the master.** The drawing's BOM table fills itself from each part's *Part number* and *Description*
  properties. The team enters the values below in Onshape. The two rows not in the model (items 23 and 26) are added
  to the table by hand.

## BOM

From `uv run calcs/bom.py`. The CAD has 24 distinct parts, 49 in all, and every one has a row.

| ITEM NO. | PART NUMBER | DESCRIPTION | QTY. |
|---|---|---|---|
| 1 | R3-01-PC | Housing. Ductile iron ASTM A536 60-40-18, green-sand cast (R3-01-CAST), machined | 1 |
| 2 | R3-02-PC | Front cover. Ductile iron ASTM A536 60-40-18, green-sand cast (R3-02-CAST), machined | 1 |
| 3 | R3-03 | Front end plate. Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal), machined, sealing face lapped | 1 |
| 4 | R3-04 | Cam ring. Gray iron ASTM A48 Class 40, continuous-cast bar, bored and honed | 1 |
| 5 | R3-05 | Rear end plate. Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal), machined, sealing face lapped | 1 |
| 6 | R3-06 | Rotor. AISI 4140 quenched and tempered, slots wire EDM, gas nitrided to AMS 2759/6, ground | 1 |
| 7 | R3-07 | Vane. Antimony-impregnated carbon-graphite, molded and ground | 7 |
| 8 | R3-08 | Shaft. 17-4PH stainless (UNS S17400) H1025, turned and ground, HVOF WC-Co on the journals | 1 |
| 9 | R3-09 | Bushing. Antimony-impregnated carbon-graphite, pressed in and finish-bored | 2 |
| 10 | R3-10 | Inner magnet rotor. KTR MINEX-S SA 60/8 internal rotor, Sm2Co17, bored 0.500 H7 with a 1/8 keyway | 1 |
| 11 | R3-11 | Containment can. KTR MINEX-S SA 60/8 containment shroud, stainless 1.4571, to be rated 300 psig at 150 °F | 1 |
| 12 | R3-12 | Outer magnet rotor. KTR MINEX-S SA 60/8 external rotor, Sm2Co17, bored 0.625 H7 with a 3/16 keyway and set screw for the motor shaft | 1 |
| 13 | R3-13-PC | Motor adapter. Gray iron ASTM A48 Class 30, green-sand cast (R3-13-CAST), machined | 1 |
| 14 | R3-14 | Motor. WEG 00236ET3E56C-S: 2 hp, 2-pole, 3-phase, TEFC, NEMA 56C face | 1 |
| 15 | R3-15a | Rotor key. Square key 3/16 x 3/16 x 1/2, round ends, carbon steel. McMaster-Carr 98870A696 | 1 |
| 16 | R3-15b | Hub key. Square key 1/8 x 1/8 x 1, round ends, carbon steel. McMaster-Carr 98870A664 | 1 |
| 17 | R3-16 | Dowel pin 3/16 x 1-1/2, hardened and ground, alloy steel, ASME B18.8.2. Zoro 18R150DPSO | 2 |
| 18 | R3-17 | Dowel pin 3/16 x 1/2, hardened and ground, alloy steel, ASME B18.8.2. McMaster-Carr 98381A505 | 1 |
| 19 | R3-18 | O-ring AS568-243 (4.109 ID x 0.139 CS), HNBR, front cover. Parker 2-243 N1239-70 | 1 |
| 20 | R3-19 | Socket head cap screw 1/4-20 UNC-3A x 1/2, ASTM A574, black oxide. Torque 165 in·lbf (14 ft·lbf) | 6 |
| 21 | R3-20 | Low-head socket head cap screw 5/16-18 UNC-3A x 1-1/4, alloy steel, black oxide. Torque 345 in·lbf (29 ft·lbf) | 6 |
| 22 | R3-21 | Socket head cap screw 3/8-16 UNC-3A x 1, ASTM A574, black oxide. Torque 610 in·lbf (51 ft·lbf) | 8 |
| 23 | R3-22 | O-ring, containment can seal. Size and compound per the can maker | 1 |
| 24 | R3-23 | Hex jam nut 3/8-24 UNF, inner magnet hub | 1 |
| 25 | R3-24 | Flat washer 3/8 SAE (ASME B18.22.1 Type A narrow), inner magnet hub | 1 |
| 26 | R3-25 | Assembly oil, POE refrigeration oil ISO VG 32. Thin coat on O-rings, vanes, rotor slots, bushings and journals at assembly | A/R |

A/R: as required.

### Rows not in the CAD

The CAD leaves these out. They are listed because the pump can't be assembled without them. The can O-ring gets a
balloon only if the team draws it; until then it stays on the
[known issues](functional-design.md#known-issues-in-the-locked-design). The hub nut, washer and motor screws were on
this list until the CAD of 2026-12-09 drew them.

| Item | Part number | What |
|---|---|---|
| 23 | R3-22 | Not drawn, and no groove for it in the housing or the can |
| 26 | R3-25 | Consumable |

## Screw torques

Every screw is torqued to a preload of 75% of its proof load, the usual target for a joint that is taken apart and
reused (Shigley Eq. 8-31). The pump is opened for service, so that applies. Torque is T = K × F × d with K = 0.20 for
as-received oiled threads (Shigley Eq. 8-27). For A574 the proof stress is 140,000 psi and the minimum tensile
strength 180,000 psi, up to 1/2 in (Fastenal's table, check against A574).

Two checks follow, because every screw threads into cast iron:

- **Stripping.** The iron's threads must hold more than the screw can carry, so a screw tightened too hard breaks
  instead of stripping a casting. The shear area of the tapped thread follows FED-STD-H28 (as in Machinery's
  Handbook), with the thread limits of a class 3A screw in a class 2B hole. The iron's shear strength is taken as
  0.9 × tensile for ductile iron (Ductile Iron Society) and 40/31 × tensile for gray iron (Shigley Table A-24). Both
  ratios are typical values, not spec minimums (check).
- **Joint separation at 300 psig** ([D32](decisions.md)). The pressure on the sealed area, shared by the screws, is
  set against the preload. All of the pressure load is put on the screws, which overstates it.

From `uv run calcs/bom.py`:

| Screw | Through | Threads into | Iron's shear strength, psi | Thread engaged, in | Stress area, in² | Preload, lbf | Torque | Strip load / screw breaking load | Preload / pressure load per screw |
|---|---|---|---|---|---|---|---|---|---|
| Socket head cap screw 1/4-20 x 0.5 | 11 Containment CAN | 01 Housing (Ductile iron A536 60-40-18) | 54,000 | 0.400 | 0.0318 | 3,341 | 165 in·lbf (14 ft·lbf) | 11,904 / 5,728 = 2.08 | 6.5 (516 lbf each) |
| Socket head cap screw 3/8-16 x 1 | 01 Housing | 13 Motor Adapter (Gray iron A48 Class 30) | 38,710 | 0.500 | 0.0775 | 8,136 | 610 in·lbf (51 ft·lbf) | 16,352 / 13,948 = 1.17 | No pressure load |
| Socket head cap screw with low head 5/16-18 x 1.25 | 02 Front Cover | 01 Housing (Ductile iron A536 60-40-18) | 54,000 | 0.590 | 0.0524 | 5,505 | 345 in·lbf (29 ft·lbf) | 22,188 / 9,437 = 2.35 | 7.3 (752 lbf each) |
| Socket head cap screw 3/8-16 x 1 | 13 Motor Adapter | 14 Motor (Gray iron A48 Class 30) | 38,710 | 0.500 | 0.0775 | 8,136 | 610 in·lbf (51 ft·lbf) | 16,352 / 13,948 = 1.17 | No pressure load |

The front cover is sealed at the housing bore, Ø4.375 in (15.03 in²). The can's seal isn't drawn, so the area inside
its bolt circle, Ø3.626 in (10.32 in²), is used as an upper bound.

What it means:

- **The screw sizes suit their loads.** At 300 psig each cover screw carries 752 lbf and each can screw 516 lbf, about
  a seventh and a sixth of their preload. The joints stay closed with a wide margin.
- **No casting strips before its screw breaks.** The margin is smallest for the 3/8-16 screws in gray iron (the
  adapter, and probably the motor's end shield), at 1.17. Both have only 0.500 in of thread. That is still above 1,
  but it rests on a typical shear strength, so it is the first number to confirm.
- **The 5/16-18 screws have low heads.** A low head may be rated below a full A574 head. If the maker's rating is
  lower, cut the 345 in·lbf in proportion (check).
- **Not checked:** the pressure under the screw heads on the iron (no washers are used), and the motor's end-shield
  material, taken as gray iron like the adapter (check).
- **Validation:** none yet. Compare with a maker's torque chart for A574 screws, and with the team's own fastener
  calculations when they reach the repo ([references.md](references.md#team-files-not-in-the-repo)).

### Motor screw length

The team drew the motor screws on 2026-12-09, as 3/8-16 × 1. The script checks that length: it takes the shortest
standard screw whose thread in the motor passes the strip check and stays clear of the last 5 threads of the motor's
0.866 in drilled hole, and stops if that isn't the length drawn. Those last threads are incomplete because of the
tap's chamfer. The hole's depth was measured on WEG's STEP
([motor fit](functional-design.md#fit-on-the-teams-adapter)).

| Screw length, in | Thread in the motor, in | Strip load / screw breaking load | Within the full thread |
|---|---|---|---|
| 3/4 | 0.250 | 0.59 | yes |
| 7/8 | 0.375 | 0.88 | yes |
| 1 | 0.500 | 1.17 | yes |

The adapter's motor flange is 0.500 in thick, which leaves 0.553 in of full thread. 1 in is the shortest length that
passes, and the length drawn. 3/8-16 × 1 is the same screw as the housing-to-adapter joint, so both share item 22.

## Hub nut and washer

The CAD of 2026-12-09 draws a 3/8-24 hex jam nut on a 3/8 Type A narrow washer behind the inner magnet hub, the stack
chosen here on 2026-12-08 ([Q35](open-questions.md)). The shaft ends in 0.350 in of 3/8-24 thread, from Y 3.480 to
3.830 in, just behind the hub's end face at Y 3.450 in.

| Stack on the hub face | Height, in | Fits the thread | Thread left beyond the nut, in |
|---|---|---|---|
| As drawn: washer 0.065 + jam nut 0.227 | 0.292 | yes | +0.088 |
| SAE washer + jam nut, largest | 0.307 | yes | +0.073 |
| SAE washer + full hex nut, largest | 0.417 | no | -0.037 |

The last two rows use the largest heights allowed (ASME B18.2.2 and B18.22.1, check). A full nut would hang off the
end of the thread, so the BOM takes a jam nut, as drawn. The shaft end is 0.180 in from the inside of the can's end,
so the nut clears the can. The [CAD check](functional-design.md#cad-check) (point 3) notes two details of the
drawn stack: the hub is flush with the end of its shaft step, so the nut may clamp the step instead of the hub, and the
washer's bore rests on the thread's root fillet.

The nut sits in liquid R-134a inside the can. How it is locked, and so its torque, are still open
([Q21](open-questions.md), [Q35](open-questions.md)). Mechanical locking is preferred to thread locker inside the
housing. Until that's settled, item 24 has no torque.

Both have drawings, though fasteners need none ([D49](decisions.md), update of 2026-12-10): R3-23 and R3-24 in
[cad/drawings/bought/](../cad/drawings/bought/). They show the sizes of the standards, ASME B18.2.2 for the nut and
ASME B18.21.1 (which replaced B18.22.1) for the washer, and the CAD draws the same sizes. Their material, finish and
part numbers are still to choose, so the sheets say so.

## Consumables

| Item | Consumable | Where | Why |
|---|---|---|---|
| 26 | POE refrigeration oil, ISO VG 32 | A thin coat on the O-rings, vanes, rotor slots, bushings and shaft journals at assembly | Wets the parts that would otherwise run dry on the first turn. POE is the oil used with R-134a, and the team expects to add a lubricant ([Q3](open-questions.md)). Grade to confirm (check). |

No thread locker and no grease. The screws outside the housing are held by their preload. Inside, the hub nut is to
be locked mechanically ([Q21](open-questions.md)). Grease could wash out into the refrigerant.

## Vendors

Candidate suppliers for the bought parts, found on 2026-12-08 and checked against the sources the same day
([references.md](references.md#supplier-sources)). None is chosen yet. A prototype can be bought from a catalog
distributor; at 7,000 pumps a year ([D18](decisions.md)) each part should be quoted by its maker or a production
distributor.

| Items | Part | First candidate | Backup | Notes |
|---|---|---|---|---|
| 10, 11, 12 | Magnetic coupling and can | KTR, MINEX-S size SA 60/8 with a stainless can. Drawn as this coupling on 2026-12-10 ([D49](decisions.md)) | jbj Techniques (UK) | KTR's two documents disagree on the can's pressure rating. See [below](#magnetic-coupling). |
| 14 | Motor, WEG 00236ET3E56C-S | AutomationDirect: $469.00, 5 in stock (2026-12-08) | MRO Supply: $511.69 | Ask WEG for an OEM price at volume. |
| 7, 9 | Vanes and bushings, antimony-impregnated carbon-graphite | Metallized Carbon Corp. (Metcar): makes carbon-graphite vanes, rotors and end plates for rotary pumps to customers' prints, grade picked for the duty | Helwig Carbon (Milwaukee): makes carbon-graphite vanes, rotors, bearings and bushings for pumps. Morgan Advanced Materials, Schunk and Mersen not checked. | Made to our drawing, not catalog parts. One supplier makes both ([D39](decisions.md), [D43](decisions.md)). Neither maker names an antimony grade in what was read: ask for one, with its data sheet, PV rating and wear in liquid R-134a. |
| 19, 23 | O-rings | Parker O-Ring & Engineered Seals, through a distributor. Item 19: 2-243 N1239-70, HNBR ([D50](decisions.md)) | Marco Rubber, Apple Rubber | Marco Rubber's chart rates HNBR excellent and EPDM good with both R-134a and POE oil (check against Parker's handbook). Item 23's size comes from the can maker. |
| 17, 18, 20–22, 24, 25 | Dowel pins, screws, hub nut, washer | McMaster-Carr, for the prototype. Item 18: 98381A505. Item 17: McMaster's 3/16 in dowel page lists lengths only to 7/8 in (2026-12-10), so Zoro 18R150DPSO (Zoro Select) | Fastenal, for production | Holo-Krome makes A574 screws, low-head screws and dowel pins. Its low-head screws are A574 steel but take their strength from ASTM F835, not A574 (Holo-Krome standard of 2011, check). That is the low-head rating to check for item 21. Screw, nut and washer part numbers not yet found. |
| 15, 16 | Keys, rounded ends | McMaster-Carr 98870A696 (3/16 × 3/16 × 1/2) and 98870A664 (1/8 × 1/8 × 1): 1008–1045 carbon steel, undersized, ASME B17.1 Class 1 | Fastenal | Bought cut and rounded, so not cut from key stock. McMaster has no 316 rounded keys in these sizes ([D49](decisions.md)). |
| 26 | POE oil, ISO VG 32 | Emkarate RL32-3MAF, sold by HVAC suppliers as Nu-Calgon 4314-66 (1 gallon) or Copeland 2311777 (1 gallon) | Nu-Calgon 4314-64 (1 quart) | Nu-Calgon's bulletin lists Emkarate RL oils for HFC refrigerants, which includes R-134a, and RL32-3MAF as Copeland's approved oil. |

### Magnetic coupling

KTR's MINEX-S with a containment shroud (can) is a catalog coupling for pumps. Two KTR documents were read on
2026-12-08: the catalog's magnetic-coupling section (undated) and the operating instructions KTR-N 46510 EN (edition
10, 2020).

- **Torque.** Size SA 60/8 carries 7 N·m (62.0 in·lbf) at about 68 °F. The motor gives about 36 in·lbf at full load,
  and the pump's highest running peak is 23.9 in·lbf ([motor](functional-design.md#motor)). The next size down, SA
  46/6, carries 3 N·m (26.6 in·lbf), too close to that peak. The start-up torque is still to be checked against 62
  in·lbf, and the magnets carry a little less when warm (check).
- **Materials.** Inner rotor 1.4571 stainless with Sm2Co17 magnets; can 1.4571; outer rotor S355J2G3 steel with
  Sm2Co17 magnets, or NdFeB as an option (to 302 °F). 1.4571 is a titanium-stabilized 316, not the 316L of the
  team's tracker ([Q28](open-questions.md)).
- **Bores.** The inner rotor is finish-bored from 12 to 22 mm (0.472–0.866 in), so it takes the 0.500 in shaft. The
  outer rotor goes from 9 to 32 mm (0.354–1.26 in), so it takes the motor's 0.625 in shaft. KTR bores to H7 with a
  metric keyway (DIN 6885) and a set screw. Inch bores and keyways are to ask.
- **Speed.** KTR's limit with its standard metal cans is 3600 RPM. The motor turns 3520 RPM at full load, so the
  coupling is inside the limit, but at its edge.
- **Pressure: the documents disagree.** The catalog's table gives each size its own rating. For the SA 60/8's
  stainless can it is 40 bar (580 psi) nominal and 60 bar (870 psi) maximum. The operating instructions give one
  figure for every stainless can, 16 bar (232 psi), and 25 bar (363 psi) for Hastelloy. Our design pressure is 300 psig
  ([D32](decisions.md)). If the catalog holds, the SA 60/8 passes with margin; if the instructions hold, it fails.
  Ask KTR to confirm the rating in writing. Hastelloy isn't an option at this size: it starts at size 75/10 (10 N·m,
  88.5 in·lbf), a bigger coupling.
- **Fit.** KTR's can, rotors and bolt pattern are its own, not the can drawn in the team's CAD. Any differences go on
  the [known issues](functional-design.md#known-issues-in-the-locked-design), since the design is locked
  ([D45](decisions.md)).
- **UL 207.** Neither KTR document mentions UL 207. Ask the maker (check).

jbj Techniques (UK) is the backup. Its catalog gives couplings from 3 to 600 N·m (26.6–5,310 in·lbf), stainless cans
below 30 bar (435 psi), polymer cans below 10 bar, and 3600 RPM at most. Its size table hasn't been read yet.

## Still open in the BOM

| Item | What's missing | Where it's tracked |
|---|---|---|
| 10, 11, 12 | KTR SA 60/8 is drawn ([D49](decisions.md)), but not yet confirmed: the can's rating at 300 psig, inch bores and keyways, UL 207. Its sizes don't match the team's CAD ([known issues](functional-design.md#known-issues-in-the-locked-design)). | [Q28](open-questions.md) |
| 23 | Can O-ring size, from KTR; compound HNBR as item 19 ([D50](decisions.md)) | [Q28](open-questions.md) |
| 24, 25 | Hub nut locking, material and torque | [Q21](open-questions.md), [Q35](open-questions.md) |
| 26 | Whether oil goes in, and its grade | [Q3](open-questions.md), [Q21](open-questions.md) |
| 20, 21, 22 | A574 values, iron shear strengths and the low-head rating | Marked (check) above |

## How it was checked

- **By hand**, for the 1/4-20 can screw: stress area π/4 × (0.250 − 0.9743/20)² = 0.0318 in²; preload 0.75 × 0.0318
  × 140,000 = 3,341 lbf; torque 0.20 × 3,341 × 0.250 = 167 in·lbf, rounded to 165. Strip area π × 20 × 0.400 ×
  0.2419 × (1/40 + 0.57735 × (0.2419 − 0.2224)) = 0.2204 in², × 54,000 psi = 11,904 lbf. Cover load 300 × 15.03 / 6 =
  752 lbf. All match the script.
- **Built into the script:** it stops if a part in the CAD has no BOM row, if a row names a part that isn't in the
  CAD, or if no standard motor screw length passes.
- **Measured from the CAD:** keys 0.1874 × 0.1874 × 0.500 in and 0.1250 × 0.1250 × 1.000 in. Those are standard
  3/16 in and 1/8 in keys, the sizes for the 0.625 in and 0.500 in shaft steps they sit on (ANSI B17.1, check).
