# Functional design

Rubric: *ability to make functionally sound design choices* (17.5%).

## Operating principle

A slotted rotor turns inside a cam ring. Vanes slide in the rotor slots and are held against the ring by centrifugal
force, plus under-vane pressure or springs. The ring is shaped (offset, or non-circular) so the space between two
adjacent vanes grows over the inlet port and shrinks over the outlet port. Each pocket fills with liquid and then
pushes it out. A standard motor outside the bolted housing drives the pump shaft through a magnetic coupling, across
a containment can that keeps the refrigerant in ([D33](decisions.md), [below](#magnetic-drive)).

## Sizing

The rotor diameter is fixed at 3.1 in. The free variables are eccentricity e (or cam stroke s), rotor length L, vane
count z and vane thickness t.

### Displacement

Treat the liquid between vanes as rotating rigidly with the rotor. Where the ring sits at radius ρ from the rotor
centre, the flow crossing a radial line is q = ωL(ρ² − R_r²)/2. Net delivery is the difference in q between the
widest and narrowest points.

- **Single-lobe** (round ring of diameter D_c, offset e): ρ runs from R_c − e to R_c + e, so per revolution
  V = πL(ρ_max² − ρ_min²) = 2πeLD_c. The vanes stroke 2e once per revolution and take up z·t·2e·L, giving
  **V = 2eL(πD_c − zt)**, with D_c = D_r + 2e when the rotor is tangent to the ring at the seal arc.
- **Balanced double-lobe** (cam ring with major radius R_a, minor radius R_b ≈ R_r, stroke s = R_a − R_b): there are
  two suction and two discharge zones per revolution, giving **V = 2L[π(R_a² − R_b²) − zts]**.

Checked against the pocket geometry (2026-11-10, [vane-pocket model](#level-1-vane-pocket-model)): integrating each
pocket's area at its smallest and largest gives the swept volume directly, with no formula. Two results:

- **Esposito's V = (π/2)(D_c + D_r)eL is the crescent volume**, the liquid between rotor and ring at one instant
  (π(R_c² − R_r²)L). Each pocket swings from nearly empty to twice the crescent's average height, so the swept volume
  per turn is about twice the crescent. The 2eL(πD_c − zt) form is the right one.
- **2eL(πD_c − zt) is exact only for many vanes.** It takes each pocket's volume at the single widest and narrowest
  points, but a real pocket spans a whole vane pitch. At e = 0.05 in, L = 1 in, the exact swept volume is lower by
  3.9% (6 vanes), 2.1% (8), 1.3% (10) and 0.8% (12). The tables below use the formula, so they read 1–4% high. It
  also assumes the under-vane spaces return what they take in; if they are fed from the pocket's own port, they
  pump too and add z·t·2e·L.

Theoretical flow from [calcs/displacement.py](../calcs/displacement.py) at 3600 RPM, 100% volumetric efficiency, with
placeholder z = 8 and t = 0.10 in:

**Single-lobe**, flow in GPM:

| Eccentricity e (in) | L = 0.75 in | L = 1.0 in | L = 1.5 in | L = 2.0 in |
|---|---|---|---|---|
| 0.050 | 10.8 | 14.4 | 21.6 | 28.8 |
| 0.075 | 16.5 | 22.0 | 33.0 | 44.0 |
| 0.100 | 22.4 | 29.8 | 44.7 | 59.6 |
| 0.125 | 28.4 | 37.9 | 56.8 | 75.8 |
| 0.150 | 34.6 | 46.2 | 69.3 | 92.4 |

**Balanced double-lobe**, flow in GPM:

| Cam stroke s (in) | L = 0.75 in | L = 1.0 in | L = 1.5 in | L = 2.0 in |
|---|---|---|---|---|
| 0.050 | 10.6 | 14.2 | 21.3 | 28.4 |
| 0.075 | 16.1 | 21.4 | 32.2 | 42.9 |
| 0.100 | 21.6 | 28.8 | 43.3 | 57.7 |
| 0.125 | 27.3 | 36.4 | 54.5 | 72.7 |
| 0.150 | 33.0 | 44.0 | 66.0 | 88.0 |

Hydraulic power at Δp = 95 psi is 0.055 hp per GPM (10 GPM is 0.55 hp before losses).

What the tables show:

- A 3.1 in rotor at 3600 RPM is a high-flow pump even at small eccentricity: about 14 GPM at e = 0.05 in, L = 1 in.
  The smallest corner of the table (e = 0.05 in, L = 0.75 in) still gives about 11 GPM theoretical.
- For the same total vane travel per revolution, the two layouts give nearly the same flow. In the balanced pump
  each vane travels half as far per stroke but strokes twice per revolution.

### Smallest practical pump

Flow is an output ([D10](decisions.md)): we shrink e and L as far as they can go and report the flow that results.
What stops further shrinking:

- **Volumetric efficiency.** Leakage through the side, tip and slot clearances depends on clearance size, Δp and
  viscosity, not on e. As displacement shrinks, leakage becomes a larger share of it. In a liquid this thin
  (0.114 cP at 150 °F), this is probably the binding limit. A leakage model is the next calculation.
- **Manufacturing tolerance on e.** At e = 0.05 in, a ±0.001 in error in ring or rotor position is ±2% of
  displacement.
- **Vane proportions.** The vane has to stay well supported in its slot while extended by 2e, and very short vanes
  (small L) tilt more under the pressure difference across them.
- **Shaft, bearing span and coupling packaging** in the housing.

The vane-pocket model now gives the leakage side of this ([results below](#smallest-practical-pump-from-the-model)).
With a 0.0005 in side gap, leakage stops being the binding limit: manufacturing tolerance on e, vane proportions and
the under-vane feed take over.

## Modeling plan

The calculations go up in levels of detail. Each question gets the simplest model that can answer it, and a more
detailed model only where it could change the decision.

| Level | Model | What it answers | Status |
|---|---|---|---|
| 0 | Ideal displacement ([calcs/displacement.py](../calcs/displacement.py)) | Flow vs. e and L | Done |
| 1 | Chamber and leakage model: each vane pocket as a control volume, pressure vs. shaft angle, leakage through the side, tip and slot clearances, port timing | Volumetric efficiency, real flow, pressure ripple, shaft power. Sets the smallest practical pump ([Q2](open-questions.md)) and the clearance budget. | Built for the single-lobe layout ([below](#level-1-vane-pocket-model)); balanced layout to add |
| 2 | Vane dynamics: centrifugal force, under-vane pressure, friction and inertia on each vane | Tip contact force, lift-off, PV and wear rate. Feeds the 50,000 h wear allowance in [calcs/reliability.py](../calcs/reliability.py). | Started: the Level 1 model computes tip force, friction and lift-off. Under-vane timing ([Q30](open-questions.md)), PV and wear next |
| 3 | Finite-element analysis | Vane, rotor and shaft fatigue ([infinite life](#fatigue)), housing and can stress at the 300 psig design pressure ([D32](decisions.md)), deflections that use up clearance | Planned; tool proposed in [D6](decisions.md#d6-tooling) |
| 4 | 3D CFD with a moving mesh | Port shape, local flow losses | Only if a lower level can't answer a question |

How each step is checked:

- **Verification**: the code does the math right. Compare against a hand calculation.
- **Validation**: the math matches reality. Compare against published or test data.

Material properties from the Granta screen ([materials.md](materials.md#selection-in-granta)) are inputs to these
models: expansion sets the clearance change over temperature and so the leakage, density sets the vane tip force, and
fatigue strength sets the safety factor. In the other direction, the clearance budget from Level 1 sets how closely
the stack materials' expansion has to match.

### Order of work

Set 2026-11-12. The levels above are the models. The hand checks below fill the gaps between them, for the bearings,
the coupling, the ports and the relief. Each step uses results from the steps before it. The tool for each step,
with an industry-standard option, is in [D6](decisions.md#d6-tooling).

| Step | Work | Uses | Status |
|---|---|---|---|
| 1 | Ideal flow (Level 0) | — | Done |
| 2 | Vane-pocket model (Level 1). Add the balanced layout, then choose the layout ([D7](decisions.md)) | Step 1 | Single-lobe done; layout chosen single-lobe in [D36](decisions.md), so the balanced layout isn't modelled |
| 3 | Vane forces and wear (Level 2): fix the lift-off ([Q30](open-questions.md)), then PV and wear life | Step 2 | Started |
| 4 | Port pressure drop, by hand ([Q29](open-questions.md)) | Flow from step 2 | Not started |
| 5 | Bearing load and life ([D16](decisions.md), [bearing trade](#bearing-trade-study)) | Side load from steps 2–3 | Not started here. The team has bushing PV estimates ([bearing trade](#bearing-trade-study)) |
| 6 | Magnetic coupling: start-up torque at −20 °F, breakaway torque, and eddy-current heat if the can is metal ([Q28](open-questions.md), [Q22](open-questions.md)) | Torque from steps 2–3 | Not started here. The team has a slip torque spec ([magnetic drive](#magnetic-drive)) |
| 7 | Relief valve set point and size, by hand ([Q27](open-questions.md)) | Flow from step 2, [calcs/pressure_cases.py](../calcs/pressure_cases.py) | Not started |
| 8 | FEA (Level 3) | Final part shapes and sizes from steps 2–7 | Planned |
| 9 | CFD (Level 4) | Only if a step above can't answer a question | — |

Why this order:

- **The layout is chosen early.** It sets the bearing load, the ring shape and the port plates, so every step after
  step 2 depends on it.
- **FEA comes late,** so it runs on the final shapes and sizes instead of being redone after each change.
- **Cavitation isn't analysed,** because [D9](decisions.md) keeps the fluid liquid at all times.

### Level 1: vane-pocket model

[calcs/vane_pocket_model.py](../calcs/vane_pocket_model.py), built 2026-11-10 for the single-lobe layout. It follows
each pocket between two vanes through a turn of the rotor and tracks the pressure in it. From the pocket pressures it
works out the real flow, the shaft torque and power, and the force holding each vane tip on the ring. It is a "0D"
model: each pocket has one pressure, not a 3D flow field. About 33,000 cases run in under a minute.

#### Choices

Agreed with the team on 2026-11-10.

| Item | Choice | Why |
|---|---|---|
| Layout | Single-lobe first; balanced added later ([D7](decisions.md)) | Simpler to build and check |
| Side gap (rotor face to side plate) | Swept from 0.0003 to 0.002 in | Leakage grows with the cube of the gap; the result sets the machining tolerance |
| Pass mark | Volumetric efficiency ≥ 85% at 150 °F ([D34](decisions.md)) | Defines the smallest practical pump |
| Temperatures | 150 °F and −20 °F | [D9](decisions.md)'s bounding cases: thinnest liquid (most leakage) and thickest (most drag) |
| Under-vane feed | Both compared: **outlet pressure, always** under every vane; **pocket pressure, switching**, with grooves feeding inlet pressure over 0–180° and outlet pressure over 180–360° | What holds the vanes out decides leakage, friction and lift-off |
| Vane count | 6 to 12 | |
| Port edges | Plain, each land 1° wider than a pocket's opening; notches later | |
| Vane material | Tool steel, carbon-graphite, PEEK wear grade. Each sets the vane mass and, through its expansion, the vane-end and slot gaps at temperature. | Feeds the vane choice ([materials.md](materials.md#current-choices)) |
| Friction | 0.15, vane tip on ring and vane in slot | Rubbing in a thin liquid with no oil ([Q3](open-questions.md)); errs toward more power |
| Ports | Big enough to have no pressure loss: pockets see exactly 55 and 150 psig | Port sizing comes later ([Q29](open-questions.md)) |

The vane tip gap is not swept. A tip touches the ring, so its gap is set by surface roughness, not by machining.

#### How it works

1. **Pocket volume.** Seen from the rotor centre, the ring sits at ρ(θ) = −e cos θ + √(R_c² − e² sin² θ), with the
   ring touching the rotor at top dead centre (R_c = R_r + e). A pocket's cross-section is ∫(ρ² − R_r²)/2 dθ between
   its two vanes, less half of each vane's exposed part.
2. **Ports.** A pocket is open to the inlet over 0–180° and to the outlet over 180–360°. At each dead centre it is
   sealed for 1° as it changes over.
3. **Leakage** through four paths (table below), each a thin-film flow, Q ∝ gap³ × Δp / viscosity.
4. **Pressure.** Open pockets sit at port pressure. A sealed pocket follows dp/dt = (β/V)(Q_leak − dV/dt). β = ρa²
   from CoolProp is 100 MPa at 150 °F and 790 MPa at −20 °F. Hydraulic oil is about 1,500 MPa, so R-134a is much
   springier. When a sealed pocket opens, the port pushes in, or takes out, the volume that brings it to port
   pressure.
5. **Vane forces.** Pushing a vane out: spinning (m ω² r) and the under-vane pressure. Pushing it in: the average of
   the two pocket pressures on its tip, its own radial acceleration, and slot friction. The rest is the tip force on
   the ring. Below zero, the vane lifts off.
6. **Torque.** Pressure on each vane's exposed faces, the ring's push on each tip (which leans with the ring's
   slope), friction, and viscous drag on the rotor faces.

The whole pump repeats every vane pitch, so the model runs one pitch, after one pitch of warm-up, in 0.05° steps.

| Leakage path | How it's modelled | Notes |
|---|---|---|
| Rotor faces to side plates, both sides | Thin-film (Reynolds) flow in the side gap, solved exactly on the ring-shaped face from the slot bottoms to the rotor rim with a Fourier series. Rim at the pocket pressures, ramping across each vane end; inner edge at the under-vane groove pressure. | The main path. For the switching feed, liquid also flows from the outlet groove to the inlet groove across the face inside the grooves, which is assumed to dead-end at the shaft ([Q32](open-questions.md)). |
| Vane ends | Gap across the vane thickness, over the vane's exposed height | The gap changes with temperature by vane material |
| Vane tips | 0.0001 in effective gap (surface roughness) over a 0.02 in land | Tiny while the vane touches the ring |
| Vane slots | 0.0005 in gap down one side of the vane, over the length still in the slot, between the under-vane space and the neighbouring pocket with the larger pressure difference | The gap changes with temperature by vane material |

Placeholders, to replace as the vane, shaft and port design firms up:

| Placeholder | Value |
|---|---|
| Vane thickness | 0.10 in (as in [calcs/displacement.py](../calcs/displacement.py)) |
| Vane height | max(6e, 0.25 in), so two thirds of the vane stays in its slot at full stroke |
| Inner edge of the rotor face | 0.375 in radius (0.75 in shaft) |
| Gaps set at | 68 °F. Ring, side plates and rotor expand alike (6.5 µstrain/°F), so the side gap holds over temperature. |
| Tool steel vane | 0.283 lb/in³, 6.5 µstrain/°F |
| Carbon-graphite vane | 0.065 lb/in³ (1.8 g/cm³), 2.5 µstrain/°F: typical values; supplier data pending ([D23](decisions.md)) |
| PEEK wear grade vane | 0.053 lb/in³, 5.55 µstrain/°F: the Granta record in [materials.md](materials.md#vane-screen-in-granta) |

#### Verification

The code is checked against cases with known answers ([how each step is checked](#modeling-plan)). Reference pump:
e = 0.05 in, L = 1.0 in, 8 vanes, side gap 0.0005 in.

| Check | Expected | Model | Result |
|---|---|---|---|
| Rigid liquid, no gaps, no friction (outlet feed): delivered flow equals the swept volume | 14.115 GPM | 14.115 GPM | 0.00% off |
| No gaps, friction or drag (outlet feed): mean torque equals swept volume × Δp / 2π | 13.69 in·lbf | 13.69 in·lbf | 0.00% off |
| Same two checks, switching feed | 15.362 GPM, 14.90 in·lbf | 15.362 GPM, 14.90 in·lbf | 0.00%, 0.02% off |
| Side gap: flow into the pockets from the faces equals flow out of the grooves (both feeds) | equal | equal | 0.000% off |
| Energy balance at 150 °F: shaft power = swept volume × Δp + friction + drag | 0% left over | −0.00% (outlet), −0.04% (switching) | closes |
| Volume balance: inlet flow − outlet flow = compression of the pockets' swept volume | 0.0924 GPM | 0.0923 GPM | 0.1% off |
| Side-gap solver: 2,048 against 8,192 points around the rim | 0.3918 GPM leakage | 0.3918 GPM | 0.01% off |

Not yet validated against test data from a real pump (to find: published vane-pump leakage or efficiency data at a
known clearance).

#### Results: reference pump

e = 0.05 in, L = 1.0 in, 8 vanes, side gap 0.0005 in.

| Under-vane feed | Vane | Temp (°F) | Swept (GPM) | Delivered (GPM) | Vol. eff. | Shaft (hp) | Hydraulic (hp) | Overall eff. | Tip friction (hp) | Mean / peak torque (in·lbf) | Tip force min / max (lbf) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Outlet, always | Tool steel | 150 | 14.12 | 13.18 | 93.4% | 1.81 | 0.73 | 40% | 1.01 | 31.7 / 32.4 | 4.2 / 14.0 |
| Outlet, always | Tool steel | −20 | 14.12 | 13.86 | 98.2% | 1.84 | 0.77 | 42% | 1.01 | 32.2 / 33.0 | 2.3 / 14.0 |
| Outlet, always | Carbon-graphite | 150 | 14.12 | 13.07 | 92.6% | 1.43 | 0.72 | 51% | 0.63 | 24.9 / 25.6 | 0.8 / 10.4 |
| Outlet, always | Carbon-graphite | −20 | 14.12 | 13.88 | 98.4% | 1.46 | 0.77 | 53% | 0.63 | 25.5 / 26.5 | **−1.1** / 10.4 |
| Outlet, always | PEEK wear grade | 150 | 14.12 | 13.15 | 93.2% | 1.40 | 0.73 | 52% | 0.61 | 24.6 / 25.3 | 0.6 / 10.2 |
| Outlet, always | PEEK wear grade | −20 | 14.12 | 13.87 | 98.2% | 1.44 | 0.77 | 54% | 0.61 | 25.1 / 26.0 | **−1.3** / 10.2 |
| Switching | Tool steel | 150 | 15.36 | 14.97 | 97.4% | 1.38 | 0.83 | 60% | 0.51 | 24.1 / 24.9 | **−1.3** / 11.3 |
| Switching | Tool steel | −20 | 15.36 | 15.26 | 99.4% | 1.41 | 0.85 | 60% | 0.51 | 24.7 / 26.1 | **−1.3** / 11.3 |
| Switching | Carbon-graphite | 150 | 15.36 | 14.90 | 97.0% | 1.04 | 0.83 | 79% | 0.18 | 18.2 / 18.8 | **−4.9** / 7.5 |
| Switching | Carbon-graphite | −20 | 15.36 | 15.28 | 99.4% | 1.07 | 0.85 | 79% | 0.18 | 18.8 / 19.5 | **−4.9** / 7.5 |
| Switching | PEEK wear grade | 150 | 15.36 | 14.96 | 97.4% | 1.02 | 0.83 | 81% | 0.16 | 17.9 / 18.4 | **−5.2** / 7.2 |
| Switching | PEEK wear grade | −20 | 15.36 | 15.27 | 99.4% | 1.05 | 0.85 | 80% | 0.16 | 18.4 / 19.1 | **−5.2** / 7.2 |

Bold: the vane lifts off the ring somewhere in the turn. Where it does, the leakage and power figures assume the vane
stays on the ring, so they are optimistic there.

![Pocket pressure over one turn, with the two sealed zones enlarged](figures/vane-pocket-pressure.png)

![Vane tip force over one turn for each vane material and under-vane feed](figures/vane-pocket-tip-force.png)

Sealed-zone pressure, steel vanes:

| Under-vane feed | Temp (°F) | Lowest pocket pressure (psig) | Highest pocket pressure (psig) |
|---|---|---|---|
| Outlet, always | 150 | 55 | 154 |
| Outlet, always | −20 | 55 | 191 |
| Switching | 150 | 55 | 150 |
| Switching | −20 | 55 | 155 |

Vane gaps at temperature (both set at 68 °F: vane end = side gap 0.0005 in, slot 0.0005 in):

| Vane | Temp (°F) | Vane-end gap, each end (in) | Slot gap (in) |
|---|---|---|---|
| Tool steel | 150 / −20 | 0.00050 / 0.00050 | 0.00050 / 0.00050 |
| Carbon-graphite | 150 / −20 | 0.00066 / 0.00032 | 0.00053 / 0.00046 |
| PEEK wear grade | 150 / −20 | 0.00054 / 0.00046 | 0.00051 / 0.00049 |

#### Results: side gap, size and vane count

Volumetric efficiency against side gap at the reference size, steel vanes:

| Side gap (in) | Outlet, always, 150 °F | Outlet, always, −20 °F | Switching, 150 °F | Switching, −20 °F |
|---|---|---|---|---|
| 0.0003 | 96% | 99% | 98% | 100% |
| 0.0005 | 93% | 98% | 97% | 99% |
| 0.00075 | 85% | 96% | 95% | 99% |
| 0.001 | 68% | 91% | 90% | 97% |
| 0.0015 | flows backwards | 71% | 70% | 92% |
| 0.002 | flows backwards | 32% | 32% | 80% |

"Flows backwards": more liquid leaks from outlet to inlet than the pump moves.

![Volumetric efficiency against side gap for the two under-vane feeds](figures/vane-pocket-efficiency.png)

##### Smallest practical pump, from the model

Smallest swept volume with volumetric efficiency ≥ 85% at 150 °F, 8 steel vanes. The sweep covers e = 0.015–0.15 in
and L = 0.5–2.0 in. Each cell: e × L (in), then delivered flow and volumetric efficiency. `*` marks the smallest size
tried, so the leakage limit lies below the sweep.

| Side gap (in) | Outlet, always | Switching |
|---|---|---|
| 0.0003 | 0.02 × 0.5: 2.4 GPM, 88% | 0.015 × 0.5*: 2.1 GPM, 95% |
| 0.0005 | 0.04 × 0.5: 4.8 GPM, 85% | 0.015 × 0.5*: 2.0 GPM, 90% |
| 0.00075 | 0.08 × 0.5: 10.1 GPM, 88% | 0.015 × 1.0: 3.9 GPM, 86% |
| 0.001 | 0.125 × 0.5: 16.1 GPM, 87% | 0.025 × 1.5: 9.9 GPM, 87% |
| 0.0015 | 0.125 × 1.5: 47.5 GPM, 85% | 0.06 × 2.0: 32.2 GPM, 87% |
| 0.002 | none in the sweep | none in the sweep |

Vane count at the reference size, side gap 0.0005 in, steel vanes, 150 °F:

| Vanes | Outlet, always: vol. eff. | Outlet, always: shaft hp | Switching: vol. eff. | Switching: shaft hp | Switching: lowest tip force (lbf) |
|---|---|---|---|---|---|
| 6 | 93.8% | 1.56 | 97.4% | 1.24 | −1.3 |
| 8 | 93.4% | 1.81 | 97.4% | 1.38 | −1.3 |
| 10 | 92.8% | 2.05 | 97.5% | 1.51 | −1.3 |
| 12 | 92.3% | 2.29 | 97.5% | 1.64 | −1.3 |

Vane material barely changes leakage: at the reference size and 150 °F, the three materials are within 1.5 points
of each other at both 0.0005 and 0.001 in.

#### What it means

1. **The side gap is the main lever.** Leakage across the rotor faces dominates. With the outlet feed, the pump needs
   a side gap of 0.0005 in or less; with the switching feed, up to about 0.001 in passes the 85% mark at the
   reference size. Holding 0.0005 in means lapped or ground faces and a tight tolerance on rotor length against ring
   thickness ([Q31](open-questions.md), [manufacturing.md](manufacturing.md#critical-to-function-features)).
2. **At 0.0005 in, leakage no longer limits how small the pump can be.** With the switching feed, even the smallest
   size tried (e = 0.015 in, L = 0.5 in, 2 GPM) passes. The limit then comes from what can be made: at e = 0.02 in, a
   ±0.001 in error in ring or rotor position is ±5% of the flow. [Q2](open-questions.md) is now a manufacturing
   question.
3. **The under-vane feed is the biggest design choice in the model.** Feeding outlet pressure under every vane
   leaks across the rotor faces from the under-vane groove into the whole inlet half, and presses each vane on the
   ring with about 9.5 lbf more in the inlet half. With steel vanes, tip friction (1.0 hp) is more than the useful
   hydraulic power (0.73 hp), and overall efficiency is 40%. The switching feed leaks less (97% against 93%) and
   wastes less (60–81% overall).
4. **But with the switching feed the vanes lift off at the two sealing positions,** where one vane separates an
   outlet pocket from an inlet pocket while it still has inlet pressure under it. The tip sees the average of the two
   pockets, which outweighs spinning: −1.3 lbf for steel, about −5 lbf for carbon-graphite and PEEK. A lifted vane
   leaks and chatters. The fix is in the vane design: give the sealing vane outlet pressure underneath (move the
   groove ends by half a vane pitch), or use intra-vane or chamfered-tip vanes ([Q30](open-questions.md)).
5. **Light vanes cut friction about threefold.** Carbon-graphite and PEEK press on the ring far less than steel:
   0.16–0.18 hp of tip friction against 0.51 hp with the switching feed. Lower tip force also means less wear
   ([vane tip wear](#vane-tip-wear)). They are also the ones that lift off, so they need the fix in point 4.
6. **Vane count hardly changes leakage, but every vane adds friction.** From 6 to 12 vanes, shaft power rises from
   1.24 to 1.64 hp (switching) while volumetric efficiency stays at 97%. Fewer vanes are cheaper on both counts; the
   lower limit comes from pulsation and sealing.
7. **150 °F sets the size and −20 °F barely changes the torque.** Leakage at −20 °F is a third or less of that at
   150 °F (viscosity is 3.5× higher). Running torque at −20 °F is only about 2% higher, because friction, not the
   liquid's drag, dominates. The magnetic coupling sees a peak running torque of 18–33 in·lbf at the reference size,
   depending on feed and vane. Start-up torque isn't modelled yet.
8. **Plain ports are adequate for now.** With a 1° land overlap, the pocket trapped at top dead centre peaks at
   191 psig at −20 °F (outlet feed) and 155 psig (switching). Port notches can wait.
9. **The vane materials' expansion is acceptable for the grades in the docs.** Carbon-graphite opens the vane-end
   gap to 0.00066 in at 150 °F and closes it to 0.00032 in at −20 °F; the PEEK wear grade moves less than
   0.00005 in. Unfilled PEEK (about 26 µstrain/°F) would close the vane-end gap by about 0.0008 in per end at 150 °F
   and rub, so only filled or wear grades are candidates.

#### Not modelled yet

- Port pressure loss: the ports are ideal until they are sized ([Q29](open-questions.md)).
- What happens after a vane lifts off: the model flags it and carries on as if the vane stayed on the ring.
- Compressibility of the liquid in the under-vane spaces, and the switch of those spaces between grooves.
- Where the bearing and containment-can cavity drains: the face inside the grooves is taken as a dead end
  ([Q32](open-questions.md)).
- Rotor tilt, face flatness and deflection under pressure: the side gap is taken as uniform and the rotor as
  centred between the side plates.
- Start-up and the breakaway torque the coupling must pass.
- Cavitation and vapor ([D9](decisions.md)).
- The balanced layout ([D7](decisions.md)).

## CAD check

The team's latest assembly came out of Onshape on 2026-12-03:
[cad/2026-12-03__Mag_pump_assembly.step](../cad/2026-12-03__Mag_pump_assembly.step). It replaces the first full
assembly of 2026-11-19 ([cad/2026-11-19__Mag_pump_assembly.step](../cad/2026-11-19__Mag_pump_assembly.step), with one
STEP per part in [cad/2026-11-19__Mag_pump_assembly/](../cad/2026-11-19__Mag_pump_assembly/)), which stays in `cad/`
for comparison. [calcs/cad_check.py](../calcs/cad_check.py) reads the assembly and measures it; every number in this
section comes from that script, run on the 2026-12-03 file unless it says otherwise. Lengths are in inches. The shaft
axis is Y, and angles run from the top (+Z), where the rotor comes closest to the ring, towards +X.

### Changes since the 2026-11-19 snapshot

Measured by the script on both files (`uv run calcs/cad_check.py cad/2026-11-19__Mag_pump_assembly.step` for the
older one):

| Item | 2026-11-19 | 2026-12-03 |
|---|---|---|
| Kidney ports | 30° to 150° and 210° to 330° (120° each) | 25° to 155° and 205° to 335° (130° each) |
| Sealing lands at 0° and 180° | 60.0°, with a relief notch cut into each end: 50.0° between the notch tips | 50.0°, plain edges |
| Under-vane groove | Arcs of 240° and 100°, breaks at 215° and 325° | Arcs of 230° and 110°, breaks at 210° and 330° |
| Draft on the end plates' port, groove and notch walls | None | 5° on 17 of 20 walls |
| Vane thickness; rotor slot width | 0.1250; 0.1254 | 0.1248; 0.1252 (the clearance stays 0.0004) |
| Housing port bosses | Round: Y −1.20 to 1.20 (−X), −1.03 to 1.03 (+X) | Run back to the rear flange at Y 1.64 |
| Dowel between the cartridge and the housing | None | One 3/16 × 0.5 in pin at the top, into the rear end plate and the housing |
| Housing's part name | 01 Housing | Housing |

Everything else measures the same: rotor, ring, side gaps, bushings, shaft, can, hubs, adapter, motor block, screws and
the front cover clash. The rotor and vanes are drawn turned to a different angle, which changes nothing. The new export
is the assembly only, with no STEP per part. The size is unchanged, so the [motor sizing](#motor), run at the CAD size
of 2026-11-19, still holds, and so does the [motor fit](#fit-on-the-teams-adapter).

The team's task tracker of 2026-12-03 ([references.md](references.md#received-2026-12-03)) listed these changes
before the STEP came in. Against the STEP:

- **Anti-rotation pin** (done 2026-11-29): in the STEP. The tracker has a press hole in the housing and a clearance
  hole in the rear end plate, but the STEP draws both at 0.1873 in, a press fit on the 0.1877 in pin (point 7 below).
- **Vane thickness** (done 2026-11-30): 0.1248 in, so the slot becomes 0.1252 in, a result of tolerance stack S4. The
  STEP matches.
- **End-plate land** (done 2026-11-30): relief notches removed and the land cut from 60° to 50°, keeping the effective
  sealing land the same. The STEP matches: a plain 50° land in place of a 60° land with a 5° notch at each end
  ([Q36](open-questions.md)).
- **Rotor hub ring dropped** (done 2026-11-30): Onshape wouldn't model its 0.0003 in step. Neither snapshot has it.
- **Materials** finalised for every part (done 2026-11-30): none is assigned in the STEP
  ([materials.md](materials.md#teams-choices-2026-11-30)).
- **Not in the tracker:** the 5° draft on the end plates, which their chosen bar-stock route doesn't need (point 5
  below), and the housing's port bosses run back to the flange.

Still to do in the tracker, and where the STEP stands:

- Insert the cover O-ring (AS568-243) and the can O-ring from standard content, each mated into its groove. Not in
  the STEP yet.
- Add the hub nut and washer, and a shoulder or spacer at Y 2.20 in ([Q35](open-questions.md)). Not in the STEP yet.
- Cut the inner magnet hub's keyway, 0.125 in wide to Z 0.3175 in. The inner hub is unchanged in the STEP.
- Change the motor adapter's full-thread depth from 0.68 to 0.64 in (fastener calculation). The adapter is unchanged
  in the STEP.
- Measure the cover's flange-to-spigot length (0.885 in expected, assumed in stack S5) and the rotor keyway depth
  (0.719 in to the far side of the bore, on drawing R3-06).
- Run interference detection with standard content included: only the intended press fits should show, and the
  can screw heads should clear the outer magnet hub. On the 2026-12-03 STEP the can screw heads clear the outer hub
  at every point of the turn checked, but the front cover still clashes with the housing
  ([running motion](#running-motion)).
- Get mass properties of every made part for the title blocks; the cam ring (1.0 lb) and rotor (1.1 lb) are
  estimates.
- The manufacturability changes in [process routes](manufacturing.md#process-routes): draft, parting lines,
  fillets, chamfers and grooves.
- Recheck displacement and flow if the chamber changes. The tracker has 0.795 in³/rev and 10.5 GPM, against the
  0.754 in³/rev measured in both snapshots ([Q33](open-questions.md)).

Of the [fixes for the team](#for-the-team-to-fix-in-the-cad), the tracker covers the O-rings and the materials. It
doesn't mention the front cover clash, the can end, the outer hub keyway or the motor model; the can now comes with
the coupling ([Q28](open-questions.md)), and the housing gets a lead-in chamfer at the front of its Ø4.375 in bore for
the cover O-ring.

### Parts

21 distinct parts, 46 in all. No part has a material assigned in the file.

| Part | Count |
|---|---|
| 02 Front Cover | 1 |
| 03 Front End Plate | 1 |
| 04 Cam Ring | 1 |
| 05 Rear End Plate | 1 |
| 06 Rotor | 1 |
| 07 Vane | 7 |
| 08 Shaft | 1 |
| 09 Bushing | 2 |
| 10 Inner Magnet Hub | 1 |
| 11 Containment CAN | 1 |
| 12 Outer Magnet Hub | 1 |
| 13 Motor Adapter | 1 |
| 14 Motor | 1 |
| 15a Rotor Key | 1 |
| 15b Hub Key | 1 |
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 |
| Housing | 1 |
| Socket head cap screw 1/4-20 x 0.5 | 6 |
| Socket head cap screw 3/8-16 x 1 | 8 |
| Socket head cap screw with low head 5/16-18 x 1.25 | 6 |

### Pumping element

| Item | CAD | Docs |
|---|---|---|
| Rotor diameter | 3.1000 | 3.1 ([D5](decisions.md)) |
| Rotor length L | 0.5788 | Model reference: e = 0.05 in, L = 1.0 in, 8 vanes: 14.1 GPM |
| Cam ring bore | 3.2460, round (single-lobe) | Layout open ([D7](decisions.md)) |
| Eccentricity e | 0.0700; ring centre at 180° | — |
| Rotor to ring at the top | 0.0030 | Model and displacement.py take 0 |
| Vane stroke (2e) and largest protrusion | 0.1400, 0.1430 | — |
| Vanes | 7, pitch 51.4° | Model swept 6–12; reference 8 |
| Vane thickness × height × length | 0.1248 × 0.400 × 0.5786 | displacement.py placeholder t = 0.10 |
| Vane tip radius | 0.250 | — |
| Rotor slot width, vane-to-slot clearance | 0.1252, 0.0004 | Model 0.0005 at 68 °F |
| Vane left in its slot at full protrusion | 0.257 (64% of its height) | — |
| Slot-root holes | 7 × 0.188 dia at radius 1.130 | — |
| Ring thickness | 0.5800 | — |
| Side gap, rotor (front, rear) | 0.0006, 0.0006 | Model reference 0.0005 ([Q31](open-questions.md)) |
| Side gap, vane ends (each) | 0.0007 | — |
| Swept volume | 0.754 in³/rev | — |
| Ideal flow | 11.75 GPM at 3600 RPM, 11.26 at 3450 | Smallest passing pump 2.0–4.8 GPM at a 0.0005 in side gap ([Q2](open-questions.md)) |

### Ports and under-vane grooves

The front and rear end plates match. Ports and grooves are measured where each end plate meets the ring and rotor (its
sealing face): further into the plate the draft moves the walls, but it doesn't move the edges that set the timing.

| Item | CAD |
|---|---|
| Kidney port, +X side | 25° to 155° (130°) |
| Kidney port, −X side | 205° to 335° (130°) |
| Sealing land at 180° | 50.0°, plain edges, against a pocket opening of up to 47.2° (one 51.4° pitch less a vane's thickness): sealed for 2.8° as it crosses |
| Sealing land at 0° | 50.0°, plain edges, against a pocket opening of up to 47.2° (one 51.4° pitch less a vane's thickness): sealed for 2.8° as it crosses |
| Under-vane groove | 2.060 to 2.460 dia, 0.060 deep; slot-root holes at radius 1.130 sit over it |
| Groove arc, −X side | 215° to 325° (110°), covers no sealing land |
| Groove arc, +X side | 335° to 205° (230°), covers the sealing lands at 180°, 0° |
| Groove break at 330° | 10° |
| Groove break at 210° | 10° |
| Draft on the port, groove and notch walls at the sealing face | 5° on 17 of 20 walls; none on the groove wall at 205°, the port wall at 25°, the port wall at 335° |
| Housing port, −X side | bore 1.547 dia, spot face 2.300, boss 2.400 wide from Y -1.20 to 1.64 (the rear flange starts at 1.64) |
| Housing port, +X side | bore 1.234 dia, spot face 1.950, boss 2.050 wide from Y -1.02 to 1.64 (the rear flange starts at 1.64) |
| Drilled holes from the can space to the side passages | 2 × 0.125 dia, Y 1.29 to 2.04, on the +X and −X sides |

### Shaft, bushings, coupling and motor

| Item | CAD | Docs |
|---|---|---|
| Bushings | 2 flanged sleeves, bore 0.6265, OD 0.875 / 1.125, 1.000 long | Sleeve option of [D16](decisions.md) (open) |
| Shaft journal, diametral clearance | 0.6250, 0.0015 | — |
| Bushing centres apart; inner hub centre beyond the rear bushing | 1.580, 2.035 | For step 5 (bearing load) |
| Containment can | ID 2.440, OD 2.520, wall 0.040, flat end 0.040 thick, flange 0.100 | Material open ([Q28](open-questions.md)) |
| Inner magnet hub | OD 2.300, Y 2.20 to 3.45 | Magnets not drawn |
| Outer magnet hub bore | 2.800, Y 2.30 to 4.15 | Magnets not drawn |
| Radial gaps: inner hub to can, can to outer hub, total | 0.070, 0.140, 0.250 | — |
| Axial overlap of the two hubs | 1.150 | — |
| Axial room at the can end: inside (to the inner hub), outside (to the outer hub) | 0.560, 0.100 | — |
| Motor face: pilot, bolt circle, shaft | 4.500, 5.875, 0.625 | NEMA 56C: pilot (AK) 4.500, bolt circle (AJ) 5.875, shaft (U) 0.625 |

### Containment can at 300 psig

Wall 0.040 in at mean radius 1.240 in; end 0.040 in thick over radius 1.220 in. Compared with the 30,000 psi minimum
yield of annealed 316 stainless (check), with no safety factor. The formulas are thin-shell and flat-plate hand
formulas ([Roark](references.md#used), Table 11.2 cases 10a and 10b), not FEA.

| Stress | psi | Times the 316 yield |
|---|---|---|
| Tube, hoop (p·r/t) | 9,300 | 0.31 |
| Tube, axial (p·r/2t) | 4,650 | 0.16 |
| Flat end, edge held fixed (3pa²/4t²) | 209,306 | 6.98 |
| Flat end, edge simply supported (3(3+ν)pa²/8t²), at the centre | 345,355 | 11.51 |
| Hemispherical end of the same 0.040 in (p·r/2t) | 4,650 | 0.15 |

A flat end reaches the yield stress at 0.106 in thick with a fixed edge, or 0.136 in simply supported.

### Bolted joints

| Screw | Through | Hole dia | Holes | Screws placed |
|---|---|---|---|---|
| Socket head cap screw with low head 5/16-18 x 1.25 | 02 Front Cover | 0.344 | 6 | 6 |
| Socket head cap screw 1/4-20 x 0.5 | 11 Containment CAN | 0.281 | 6 | 6 |
| Socket head cap screw 3/8-16 x 1 | 13 Motor Adapter | 0.406 | 4 | 4 |
| Socket head cap screw 3/8-16 x 1 | Housing | 0.406 | 4 | 4 |

### Dowels

| Dowel | Pins | Radius and angle | Into | Pin dia | Hole dia | Interference | Length in the hole |
|---|---|---|---|---|---|---|---|
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 1.300 at 0° | 05 Rear End Plate | 0.1877 | 0.1873 | 0.0004 | 0.200 |
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 1.300 at 0° | Housing | 0.1877 | 0.1873 | 0.0004 | 0.300 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 03 Front End Plate | 0.1877 | 0.1875 | 0.0002 | 0.460 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 04 Cam Ring | 0.1877 | 0.1875 | 0.0002 | 0.580 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 05 Rear End Plate | 0.1877 | 0.1875 | 0.0002 | 0.460 |

### Parts that share volume

| Parts | Pairs | in³ each | What it is |
|---|---|---|---|
| 02 Front Cover / Housing | 1 | 0.16380 | **Clash**: 0.0625 in deep on the radius, from 4.375 to 4.500 in diameter, Y -1.640 to -1.452 in |
| 03 Front End Plate / Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 0.00003 | Dowel press fit (expected) |
| 04 Cam Ring / Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 0.00003 | Dowel press fit (expected) |
| 05 Rear End Plate / Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 0.00002 | Dowel press fit (expected) |
| 05 Rear End Plate / Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 0.00002 | Dowel press fit (expected) |
| 13 Motor Adapter / Socket head cap screw 3/8-16 x 1 | 4 | 0.01962 | Screw drawn at full size in a tapped hole (expected) |
| 14 Motor / Socket head cap screw 3/8-16 x 1 | 4 | 0.05459 | Motor drawn as a solid block with no tapped holes (expected) |
| Hardened ground machine dowel pin 3/16 x 0.5 / Housing | 1 | 0.00003 | Dowel press fit (expected) |
| Housing / Socket head cap screw 1/4-20 x 0.5 | 6 | 0.00668 | Screw drawn at full size in a tapped hole (expected) |
| Housing / Socket head cap screw with low head 5/16-18 x 1.25 | 6 | 0.01175 | Screw drawn at full size in a tapped hole (expected) |

### Running motion

[cad/models/pump_running.py](../cad/models/pump_running.py) makes the snapshot turn, in text-to-cad. The shaft, rotor,
keys and inner magnet hub turn as one. The outer hub follows them through the coupling, with slip ignored. Each vane
slides in its slot so its tip stays on the ring. The STEP draws every vane pushed fully in, so the model moves each
one out until its tip touches the ring. The rotor turns counterclockwise seen from the front, so the −X port is the
inlet, as [Q34](open-questions.md) assumes. WEG's motor ([D35](decisions.md),
[references.md](references.md#vendor-cad)) replaces the team's placeholder block, seated on the adapter as in the
[motor fit](#fit-on-the-teams-adapter). It is one solid, so its shaft and key stay still while the outer hub turns.
[figures/pump_running.gif](figures/pump_running.gif) shows one turn of the 2026-12-03 snapshot at 1/180 of real speed,
with the front cover and front end plate left off.

text-to-cad's interference check, run on the 2026-12-03 snapshot with WEG's motor, as built and at six points in the
turn, finds no moving part sharing volume with another. No vane cuts into the ring or the rotor, and the shaft, rotor
and hubs clear the bushings, end plates and can. 30 fixed overlaps remain, the same at every point: the 25 in the table
above that don't involve the placeholder motor, the four adapter screws drawn full size in the motor's tapped holes,
and the motor's shaft key in the outer hub's plain bore (the missing keyway). The check treats every part as rigid and
exact: it says nothing about bushing running clearance, deflection or thermal growth.

### What it means

1. **The pump is bigger than the smallest practical one.** The size hasn't changed since 2026-11-19. The CAD is a
   single-lobe pump: a round ring offset by e = 0.070 in, a 0.579 in long rotor and 7 vanes. It sweeps 0.754 in³ per
   turn, 11.75 GPM at 3600 RPM or 11.26 GPM at 3450 RPM. The vane-pocket model passes pumps of 2.0–4.8 GPM at a
   0.0005 in side gap, and [D10](decisions.md) asks for the smallest practical pump. The size needs a reason or a cut
   ([Q33](open-questions.md)).
2. **The side gaps are close to the model's reference.** They are 0.0006 in per side at the rotor and 0.0007 in at the
   vane ends, against 0.0005 in in the model. With the switching feed the model passes up to about 0.001 in at its
   reference size, but it hasn't been run at the CAD's size yet. Holding 0.0006 in still means ground or lapped faces
   ([Q31](open-questions.md)).
3. **The lands are now plain, with no relief notches.** Each end plate has two 130° kidney ports with a 50° land
   between them. A pocket between two vanes opens over at most 47.2° (one 51.4° vane pitch less a vane's thickness),
   so no pocket ever opens to both ports at once, and it is closed off for 2.8° as it crosses a land. The 2026-11-19
   plates had the same 50° between the tips of a relief notch at each end of a 60° land, so the timing hasn't
   changed. What has changed is that a pocket now opens to the next port all at once, not gradually through a notch,
   so its pressure can jump ([Q36](open-questions.md)). Plain edges with a short closed stretch are what the
   vane-pocket model assumes (1°), so it can be run at this land.
4. **The under-vane groove switch moved with the ports.** Each end plate's groove is split into a 230° arc on the +X
   side, which runs under both sealing lands, and a 110° arc on the −X side. The 230° arc ends exactly at the −X port's
   edges (205° and 335°), as it did before the ports widened. Each arc is joined to the port on its side by a shallow
   notch. If +X is the outlet, every vane crossing a sealing land has outlet pressure under it, which is the change the
   model suggested ([Q30](open-questions.md)). The file doesn't say which port is the inlet or which way the rotor
   turns ([Q34](open-questions.md)).
5. **The end plates have draft their route doesn't need.** 17 of the 20 port, groove and notch walls that meet the
   sealing face now have 5° draft. The team's chosen route for the end plates is continuous-cast bar with the ports
   and grooves milled, which needs no draft or parting line
   ([process routes](manufacturing.md#process-routes)). Draft only belongs on a cast plate, the team's alternate
   route, and there three walls of each plate would still lack it: the port ends at 25° and 335° and the groove end
   at 205°. Draft doesn't move the edges at the sealing face, so it doesn't change the port timing (check with the
   team which route the CAD follows).
6. **The housing ports fit SAE O-ring ports.** The bores are 1.547 in on −X and 1.234 in on +X, each with a shallow
   spot face. Those are the tap drills for 1-5/8-12 and 1-5/16-12 threads, the SAE −20 and −16 straight-thread O-ring
   port sizes (check), and the team's housing drawing plan calls for SAE J1926-1 ports
   ([drawing plan](manufacturing.md#teams-drawing-plan), [Q14](open-questions.md), [Q29](open-questions.md)). The
   larger one is probably the inlet (check). The bosses around them now run back into the rear flange, which should
   stiffen them against pipe loads (check with the team why).
7. **A dowel now fixes the cartridge's angle in the housing.** A 3/16 × 0.5 in pin at the top, 1.300 in from the axis,
   goes 0.200 in into the rear end plate and 0.300 in into the housing, so the cartridge's ports stay lined up with the
   housing's side passages. In the 2026-11-19 file nothing set that angle. The pin is drawn 0.0004 in larger than its
   hole in both parts, but the tracker has a clearance hole in the rear end plate. The cartridge is meant to come out
   on site as one part ([serviceability.md](serviceability.md)), so the plate's hole should be the clearance size the
   tracker gives it (check with the team; a STEP file carries no fits).
8. **The vanes differ from the model's.** The CAD has 7 vanes, 0.1248 in thick and 0.400 in tall, with a 0.25 in tip
   radius. The model's reference has 8, and `displacement.py` uses 0.10 in as a placeholder thickness. The slots are
   0.1252 in, so the vane-to-slot clearance is 0.0004 in, a little under the model's 0.0005 in. At full protrusion,
   0.257 in of each vane (64%) is still in its slot.
9. **The bearings are sleeves, and the coupling hangs outboard.** Two flanged sleeve bushings in the end plates carry
   a 0.625 in shaft with 0.0015 in diametral clearance. Their centres are 1.580 in apart, and the inner magnet hub's
   centre is 2.035 in beyond the rear bushing. This is the sleeve option of [D16](decisions.md), and these lengths go
   into step 5 of the [order of work](#order-of-work).
10. **The containment can's flat end is far too thin.** The end is 0.040 in thick, the same as the wall. The tube is
    fine at 300 psig (9,300 psi hoop stress). The flat end isn't: the hand formulas give 209,306 psi at the edge if
    it's held fixed and 345,355 psi at the centre if it's simply supported, about 7 and 11.5 times the yield of
    annealed 316 stainless. That is far above the strength of every can material on the list
    ([materials.md](materials.md)) (check). A flat end needs 0.106–0.136 in just to reach yield, before any safety
    factor. A hemispherical end of the same 0.040 in would see 4,650 psi. There is 0.560 in of room between the inner
    hub and the can end, so a thicker flat end can grow inwards. A domed end bulges outwards, where there is only
    0.100 in before the outer hub, so it needs a deeper outer hub ([Q28](open-questions.md)).
11. **The coupling can't be checked yet.** The hubs are plain solids with no magnets drawn. The radial gap from the
    inner hub to the outer hub's bore is 0.250 in (0.070 in inside the can and 0.140 in outside it), and the hubs
    overlap axially for 1.150 in. Torque comes in step 6.
12. **The motor is a NEMA 56C face motor.** The adapter has a 4.500 in pilot and a 5.875 in bolt circle, and the motor
    shaft is 0.625 in, matching NEMA 56C (check). That is the standard motor of [D33](decisions.md).
13. **The can space drains to both sides.** Two 0.125 in holes run from the space behind the rear end plate to the side
    passages, one on each side. With one side at outlet pressure, liquid flows from the outlet through the can space
    to the inlet. That cools the can and bushings but costs volumetric efficiency; the model treats the space as a
    dead end ([Q32](open-questions.md)).
14. **The rotor clears the ring by 0.003 in at the top.** The model and `displacement.py` assume they touch. Its effect
    isn't modelled.

### For the team to fix in the CAD

- **Front cover clash:** still there on 2026-12-03. A 4.500 in diameter band on the cover sits inside the housing's
  4.375 in bore, between Y −1.640 and −1.452 in, 0.0625 in deep on the radius. It may be a groove drawn as a solid
  ring.
- **Can end:** thicken it or dome it (point 10).
- **Anti-rotation pin hole in the rear end plate:** drawn at the housing's press size; the tracker has a clearance
  hole, which lets the cartridge come out on site (point 7).
- **End-plate draft:** take it out for the bar-stock route, or add it to the three walls without it if the plates are
  cast (point 5).
- **Materials:** none is assigned to any part.
- **Outer hub keyway:** the motor's 0.625 in shaft carries a 3/16 in key; the hub's bore needs a keyway and a set
  screw ([motor fit](#fit-on-the-teams-adapter)).
- **Motor:** WEG's STEP of the chosen motor can replace the placeholder block
  ([cad/vendor/](../cad/vendor/), [D35](decisions.md)).
- **Not drawn:** magnets, O-rings and seals. The front cover and the can flange are bolted to the housing with no seal
  drawn at either joint.

### How it was checked

- **By hand:** swept volume 2 × 0.070 × 0.5788 × (π × 3.240 − 7 × 0.1248) = 0.754 in³; largest pocket opening
  51.43° − 2 asin(0.1248 / (2 × 1.693)) = 47.2°, at the ring's largest radius 1.623 + 0.070 = 1.693 in; hoop stress
  300 × 1.240 / 0.040 = 9,300 psi; flat end with a fixed edge 3 × 300 × 1.220² / (4 × 0.040²) = 209,306 psi. All
  match the script. `displacement.py` takes the ring as D_r + 2e = 3.240 in rather than the CAD's 3.246 in, so its
  swept volume is very slightly low.
- **Against the first version of the script:** the ports and grooves are now read at the sealing face so that draft
  can't move them. Run on the 2026-11-19 file, this gives the same ports, lands, groove arcs and breaks as the first
  version of the script did, and also finds the relief notches at the port ends, which the first version missed.
- **With a second STEP reader:** text-to-cad's `cad` tool gave the same sizes and the same overlap volumes on
  2026-11-19, and on 2026-12-03 its interference check found the same overlapping pairs as the table above, apart
  from the motor ([running motion](#running-motion)). Both use the OpenCascade kernel, so this checks the script's
  logic, not the kernel.
- **Built into the script:** it stops with an error if the rotor isn't 3.1 in, if the end plates don't close the ring
  faces, if the ports don't follow the ring bore, if the two end plates are ported or drafted differently, or if a
  dowel sits differently in the same part.
- **Validation:** none yet. The can formulas are to be checked against Roark.

### Not checked

- Which port is the inlet and which way the rotor turns ([Q34](open-questions.md)).
- Tolerances and surface finish: a STEP file has none, so the 0.0006 in gaps and the dowel fits are nominal.
- Which end-plate features are cast and which are machined.
- The can by FEA (step 8). The real edge of the can end lies between the two plate cases above.
- The front cover, housing and bolts at 300 psig.
- Magnet torque (step 6).

## Vane layout trade study

Settled on 2026-12-03: single-lobe ([D36](decisions.md), which settles [D7](decisions.md)). The team's CAD, process
plans and drawings are all single-lobe ([CAD check](#cad-check)). The table stays as the record of the trade.

| Factor | Single-lobe (eccentric round ring) | Balanced double-lobe (elliptical cam ring) |
|---|---|---|
| Radial bearing load | Net hydraulic load of roughly Δp × D_c × L: about 300 lbf per inch of rotor length at 95 psi. The bearings carry it in a thin fluid. | The two opposed pressure zones cancel, leaving almost no net radial load. |
| Bearing life vs. 50,000 h | Harder. A thin-fluid sleeve bearing carries a steady load. | Easier. Bearings carry only weight, imbalance and coupling magnetic pull. |
| Ring manufacture | Round bore: turn or bore, then hone or grind. Cheap. | Non-circular profile: profile grinding, jig grinding, or wire EDM followed by finishing. Costs more. |
| Port plates | One inlet and one outlet port. | Two of each, cross-connected inside the housing. More complex passages. |
| Variable displacement | Possible by moving the ring. Probably not needed at fixed speed. | Not possible. Displacement is fixed by the cam. |
| Vane motion | Stroke 2e once per revolution. | Stroke s twice per revolution. Higher vane acceleration for the same flow, depending on the cam profile. |
| Pressure pulsation and noise | One pumping event per vane per revolution. | Two per vane per revolution, at a higher frequency. Both depend on z. |
| Fatigue ([below](#fatigue)) | The fixed-direction hydraulic load puts the rotating shaft in fully reversed bending every revolution, 1.08 × 10¹⁰ cycles. | Little shaft bending, but each vane sees 2.16 × 10¹⁰ load cycles, twice the single-lobe count. |
| Typical use | Low-pressure transfer pumps and variable pumps. | Industrial hydraulic vane pumps, chosen mainly for bearing life. |

To settle before deciding: bearing type and load capacity in liquid R-134a ([below](#bearing-trade-study)), and
the cost difference of the non-circular ring at 7,000/yr (see [manufacturing.md](manufacturing.md)).

## Bearing trade study

Decision [D16](decisions.md) is open. Liquid R-134a (0.11–0.29 cSt) gives almost no lubricating film, so the bearing
choice largely sets wear life. The team's CAD of 2026-12-03 uses two flanged sleeve bushings
([CAD check](#cad-check)).

| Factor | Product-lubricated sleeve (carbon-graphite or SiC) | Rolling-element (hybrid ceramic) |
|---|---|---|
| Lubrication in R-134a | Runs in boundary or mixed lubrication. Carbon-graphite is self-lubricating. SiC is very hard and wear-resistant but needs liquid present. | Rolling contacts need only a very thin film, and ceramic balls tolerate marginal lubrication better than steel. Still marginal at R-134a viscosity. |
| Load capacity | Limited by the PV (pressure × velocity) rating. Suits low radial loads, so it pairs with the balanced layout. | Higher. Copes better with the single-lobe side load. |
| How life is rated | PV limit and wear rate, giving a wear allowance over 50,000 h. No standard rating life. | ISO 281 L10h ≥ 50,000 h ([D12](decisions.md)). The standard's modified life uses a viscosity ratio κ that heavily penalizes thin lubricants, and R-134a falls far below its normal range (check). |
| Running dry or on vapor | Carbon-graphite tolerates brief dry running. | Tolerates brief poor lubrication. |
| Radial precision | The running clearance lets the shaft move, which eats into vane and side clearances. | Tighter radial location of the rotor. |
| Thermal expansion | Carbon-graphite (CTE about 2–3 × 10⁻⁶/°F) against a steel shaft (about 6.5) changes the running clearance over 170 °F. | Steel races match a steel shaft. |
| Size | Compact radially. | Larger outside diameter. |
| Cost | Low: pressed bushings. | Higher: hybrid ceramic bearings are premium parts. |
| Serviceability | Can be built into the replaceable cartridge, or pressed in and out. | Standard catalogue parts, easy to stock and swap. |

**Team's working choice (2026-12-03).** Two flanged carbon-graphite sleeve bushings, pressed into the end plates
and finish-bored after pressing, running on a 17-4PH shaft with an HVOF WC-Co coating. The rear bushing's flange is
the shaft's thrust face. The team puts the bushing PV at about 80,000–85,000 psi·ft/min and is getting supplier
ratings (tracker; team's figures, not reproduced). D16 stays open until that is checked. The bushing material is set
as antimony-impregnated carbon, the vanes' material ([D43](decisions.md), 2026-12-03).

**Team notes on the bearings** ([references.md](references.md#received-2026-12-03)):

- **Alignment.** The two bearings sit close together (1.580 in between centres in the CAD), so a small offset between
  their bores is a large angle. Each bearing type allows a different misalignment, and that sets how tightly the
  two bores are aligned. The bores are in separate end plates doweled to the cam ring, so the dowels and the
  [tolerance stacks](manufacturing.md#tolerance-analysis) (S3) carry it.
- **Load and speed.** Size the bearings for radial load and speed: for a sleeve, its PV.
- **Axial location.** Fix the shaft axially at one bearing and let it float at the other; pressure on both sides
  can centre a floating shaft. A spring at the floating bearing gives it travel, so the question is how much travel
  it needs. The team's design has one thrust face, on the rear flange ([Q35](open-questions.md)).
- **Thermal growth.** The rotor and shaft grow and shrink with temperature, but the notes rate this as less
  important for this assignment than tolerances.

To research: refrigerant-lubricated bearings in oil-free refrigeration compressors, and carbon-graphite bushing PV
data from suppliers.

## Magnetic drive

Decided in [D33](decisions.md), from the team notes ([references.md](references.md#team-notes)). An outer magnet
rotor on the motor shaft turns an inner magnet rotor on the pump shaft. Between them, a containment can bolted to the
housing closes the pressure boundary, so the pump has no shaft seal.

| Item | What it means here |
|---|---|
| Motor | A standard 2-pole motor in air, bolted to an adapter on the housing that centres the outer rotor around the can. No refrigerant-rated insulation and no terminal through the pressure boundary. 2 hp, 3-phase, TEFC, NEMA 56C face ([D35](decisions.md), [below](#motor)). |
| Pump bearings | Still product-lubricated in R-134a, inside the can ([bearing trade](#bearing-trade-study)). |
| Breakaway torque | Must exceed the pump's torque at a cold start (−20 °F, most drag) with margin. Too much margin means a bigger, dearer coupling. |
| Slip | Above breakaway the coupling decouples and doesn't re-engage until the motor stops. Slipping heats the magnets. It limits torque but isn't overpressure protection ([Q27](open-questions.md)). |
| Containment can | Holds the 300 psig design pressure ([D32](decisions.md)) inside the magnetic gap. A metal can heats the liquid with eddy currents; a non-metallic one doesn't ([Q28](open-questions.md), [Q22](open-questions.md)). |
| Magnets | Neodymium magnets lose strength when hot, so the grade is checked against the hottest liquid. The inner rotor's magnets are encapsulated so refrigerant and oil never touch them. |
| Service | The motor changes on site without opening the refrigerant circuit ([serviceability.md](serviceability.md)). |

The team's CAD of 2026-12-03 has a NEMA 56C face motor, a 0.040 in can with a flat end that is too thin for 300 psig,
and no magnets drawn yet ([CAD check](#cad-check)).

The team's spec for the coupling vendor (tracker, 2026-12-03; team's figures, not reproduced): slip torque at least
60 in·lbf with a soft starter, or at least 90 in·lbf starting direct on line; a 316L can rated at least 300 psig at
150 °F and to UL 207 ([Q7](open-questions.md), [Q28](open-questions.md)); the can's seal diameter to confirm. For
scale, the model's highest running peak at the CAD size is 23.9 in·lbf and the motor gives about 36 in·lbf at full
load ([motor](#motor)), so the spec is set by starting, not running.

### Motor

Chosen in [D35](decisions.md): 2 hp, 2-pole, 3-phase induction, TEFC, NEMA 56C face, 208–230/460 V. The shaft power
comes from the [vane-pocket model](#level-1-vane-pocket-model), run by
[calcs/motor_sizing.py](../calcs/motor_sizing.py) at the team's CAD size and at the two smallest sizes from the
[sweep](#smallest-practical-pump-from-the-model).

Side gap 0.0005 in; both under-vane feeds, three vane materials, 150 °F and −20 °F:

| Size | e × L (in), vanes | Delivered (GPM) | Shaft power, lightest to heaviest case (hp) | Heaviest case | Load on 1.5 hp | Load on 2 hp | Highest peak torque (in·lbf) |
|---|---|---|---|---|---|---|---|
| Team CAD, 2026-11-19 | 0.07 × 0.579, 7 | 11.0–12.5 | 0.81–1.30 | outlet pressure, always, tool steel, −20 °F | 54–87% | 40–65% | 23.9 |
| Smallest passing, outlet feed | 0.04 × 0.5, 8 | 4.7–6.0 | 0.42–0.82 | outlet pressure, always, tool steel, −20 °F | 28–55% | 21–41% | 14.6 |
| Smallest tried, switching feed | 0.015 × 0.5, 8 | 1.3–2.2 | 0.20–0.61 | outlet pressure, always, tool steel, −20 °F | 14–41% | 10–31% | 10.8 |

Catalog motors at the team CAD's heaviest case (1.30 hp, 65% of 2 hp). Speed at part load is estimated with slip in
proportion to load:

| Motor | Rated speed (RPM) | Full-load torque (in·lbf) | Speed at this load, estimated (RPM) | Swept flow below the 3600 RPM figure |
|---|---|---|---|---|
| WEG 00236ET3E56C-S | 3520 | 35.8 | 3548 | 1.4% |
| Baldor VEM3555 | 3490 | 36.1 | 3528 | 2.0% |

What it means:

1. **2 hp has margin for what the model leaves out.** The model has no bushing friction, no eddy-current loss in a
   metal can ([Q28](open-questions.md)) and no start-up. At 65% load the motor can take those. A 1.5 hp motor would
   already be at 87% on the modelled losses alone. The team's tracker puts it at 92% (2026-12-03; team's figure, not
   reproduced), and has the team still to confirm the 2 hp motor.
2. **Steel vanes with the outlet feed set the motor size.** Light vanes or the switching feed bring the pump down to
   0.81 hp, 40% of the motor ([Q30](open-questions.md)).
3. **The motor is oversized if the pump shrinks.** At the smallest sizes a 2 hp motor runs at 10–41% load, where
   efficiency and power factor fall. A 1 hp motor in the same frame fits then ([Q33](open-questions.md)).
4. **The pump turns 1.4–2.0% slower than 3600 RPM** at the CAD's heaviest load, and flows that much less
   ([Q4](open-questions.md)).
5. **The coupling's torque is set by the pump, not the motor.** The motor gives about 36 in·lbf at full load. The
   coupling only has to pass the pump's start-up torque with margin (step 6 of the [order of work](#order-of-work)),
   which the model doesn't give yet. The highest running peak is 23.9 in·lbf.

#### Fit on the team's adapter

WEG's STEP of the 00236ET3E56C-S ([references.md](references.md#vendor-cad)) is placed on the adapter of the team's
CAD of 2026-12-03 in place of the placeholder block, by its pilot and mounting face, feet down (the same result as on
the CAD of 2026-11-19). Measured by
[cad/models/motor_fit.py](../cad/models/motor_fit.py) (`cad run cad/models/motor_fit.py --check`), with an exact
interference check of the whole assembly:

| Item | Measure | Value |
|---|---|---|
| Motor against the adapter (pilot and face) | Shared volume | none |
| Motor's tapped holes (0.3125 in tap drill) | Count, circle, angles | 4 on 5.874 in, at 45°, 135°, 225°, 315° |
| Adapter's clearance holes (0.406 in) | Count, circle, angles | 4 on 5.875 in, at 45°, 135°, 225°, 315° |
| Adapter screws 3/8-16 × 1 into the motor | Thread engagement; drilled depth | 0.500 in (1.33 × diameter); 0.866 in |
| Motor shaft beyond the mounting face | Length | 2.063 in |
| Motor shaft in the outer hub's 0.625 in bore | Engaged length; tip to the bore's inner end | 1.813 in; 0.237 in |
| Motor's shaft key against the outer hub | Shared volume; width × length | 0.0223 in³; 0.187 × 1.417 in |
| Outer hub's end face to the motor (off the shaft) | Axial gap | 0.061 in |
| Motor feet below the shaft axis | Depth | 3.501 in |
| Lowest pump part (13 Motor Adapter) | Depth below the axis; below the feet | 3.875 in; 0.374 in |

What it means:

1. **The motor bolts on as drawn.** The pilot seats in the adapter's recess and the four holes line up, with the
   motor feet down. Nothing clashes between the motor and the adapter.
2. **The outer hub needs a keyway.** The motor's shaft carries a 3/16 in key, 1.42 in long. The hub's bore is plain,
   so the key runs through the hub wall. The hub needs a 3/16 in keyway and a set screw to hold it on the shaft.
3. **The real shaft is 0.183 in longer than the placeholder's** (2.063 in against 1.880 in from the face, the NEMA
   56C length). It still ends 0.237 in short of the hub's inner end, so the hub as drawn takes it.
4. **The hub clears the motor by only 0.061 in.** Its end face sits that close to the motor's shaft seal boss. A
   small motor's shaft can float axially in its bearings by a few thousandths, so this works, but there is little
   room to move the hub toward the motor (check).
5. **The screws can't bottom out.** They reach 0.500 in into holes drilled 0.866 in deep. 0.500 in is 1.33 times the
   screw diameter, which is enough for steel and short of the 1.5 times often used for cast iron (check the motor's
   end bell material and thread depth). The team's fastener calculation flags the same joint and needs the motor
   drawing to clear it (tracker, 2026-12-03).
6. **The pump can't stand on the motor's feet.** The housing and the adapter flange reach 3.875 in below the shaft
   axis, 0.374 in below the bottom of the feet. On a flat base the pump would hit first. It needs a spacer of at
   least 3/8 in under the motor feet, or a foot on the pump itself ([Q15](open-questions.md)).

The STEP's fan cover is an invalid solid in WEG's file. Its exact bounding box follows the cover's untrimmed surface
0.22 in below the feet, so the depths above come from a mesh of the parts.

## Functional risks

| Risk | Why it matters here | Lever |
|---|---|---|
| **Fatigue** | Rotating parts see about 10¹⁰ load cycles, and fatigue causes most mechanical failures ([below](#fatigue)). | Infinite-life design: alternating stress below the corrected endurance limit, with stress concentrations kept low. |
| **Internal leakage** | Liquid R-134a is 0.11–0.39 cP. ISO VG 32 hydraulic oil is about 28 cP at 40 °C, so the refrigerant is roughly 100× thinner. Leakage through a gap scales as c³Δp/μ, so matching an oil pump's volumetric efficiency needs clearances about 100^(1/3) ≈ 4.6× tighter. The worst case is 150 °F (0.114 cP). | Side (axial) clearance, tip sealing, vane slot clearance, materials with matched expansion. |
| **Vane tip wear** | The tip slides at about 49 ft/s against the ring in a fluid with almost no film strength, about 2.8 × 10⁹ m over the life ([below](#vane-tip-wear)). Wear of vane tips is the likely life-limiting failure for 50,000 h. | Vane material pairing, contact force control (under-vane pressure balance), surface finish and hardness of the ring (team proposal: honed bore, 8–16 µin Ra), lubricant ([Q3](open-questions.md)). |
| **Vane contact force** | Centrifugal force at 3600 RPM plus under-vane pressure. Too low and the vanes lift off and leak; too high and they wear. | Vane mass, under-vane porting, intra-vane or dual-vane designs. |
| **Bearings in a thin fluid** | Product-lubricated bearings get little hydrodynamic film from R-134a. | Balanced layout (to cut load), carbon-graphite or SiC sleeve bearings, or rolling bearings. |
| **Thermal expansion over 170 °F** | Dissimilar materials change clearances. For example, an aluminium ring against a steel rotor opens about 0.003 in over the range on a 3.1 in diameter ([materials.md](materials.md)). | Matched expansion coefficients, or clearances set at the critical temperature. |
| **Magnetic coupling** | It slips if torque passes its rating, at a cold start or against a blocked outlet, and doesn't re-engage until stopped. A metal can heats the liquid with eddy currents ([above](#magnetic-drive)). | Breakaway torque sized above the cold-start torque; a relief for overpressure ([Q27](open-questions.md)); can material ([Q28](open-questions.md)). |
| **Overpressure** | A positive-displacement pump against a blocked outlet, or liquid trapped between the closed isolation valves as it warms, raises pressure within moments: from 55 to about 360 psig after 5 °F of warming ([calcs/pressure_cases.py](../calcs/pressure_cases.py)). | Relief valve and thermal relief ([Q27](open-questions.md)); 300 psig design pressure ([D32](decisions.md)). |
| **Cavitation and vapor lock** (real fluid, outside the course basis) | Real R-134a at the 55 psig inlet boils at 58 °F, and the local pressure dips further as liquid enters the vane cells: bubbles form and collapse on the vanes. After the pump sits idle in a hot space, the first cold liquid at restart flashes to vapor on the hot metal, and the pump briefly pumps vapor (vapor lock): noise, cavitation damage and little flow until the body cools. [D9](decisions.md) assumes neither happens. | The team's 50 °F inlet limit (10 psi margin, [real-fluid check](requirements.md#real-fluid-check)); port sizing ([Q29](open-questions.md)). |

## Fatigue

Course guidance: 80% of mechanical failures are due to fatigue. At 3600 RPM for 50,000 h, from
[calcs/reliability.py](../calcs/reliability.py):

| Load | Cycles per rev | Cycles in 50,000 h at 3600 RPM |
|---|---|---|
| Shaft, rotating bending under a fixed-direction load | 1 | 1.08e+10 |
| Vane load and stroke, single-lobe | 1 | 1.08e+10 |
| Vane load and stroke, balanced double-lobe | 2 | 2.16e+10 |
| Vane passes and pressure pulses on ring and housing (z = 6) | z | 6.48e+10 |
| Vane passes and pressure pulses on ring and housing (z = 8) | z | 8.64e+10 |

Every cyclically loaded part runs far past the 10⁶–10⁷ cycle knee of the S-N curve. Finite-life design doesn't
apply: each part must be designed for infinite life, with its alternating stress below an endurance limit corrected
for surface, size, reliability and temperature. Materials without a true endurance limit are a poor fit for these
parts ([materials.md](materials.md#fatigue)).

| Part | Cyclic load | Likely crack site |
|---|---|---|
| Shaft | Rotating bending from the hydraulic side load (single-lobe) and coupling magnetic pull. Torque ripple at z per rev. The team's Goodman check gives a factor of 4.7, to redo if any shaft diameter or fillet changes (tracker, 2026-12-03; not reproduced). | Shoulders (team: fillets r ≥ 0.03 in), keyway, magnet-rotor fit |
| Vanes | Bending from Δp across the vane as it crosses the sealing arcs, tip contact load, centrifugal load. 1 or 2 cycles per rev. | Where the vane leaves the slot |
| Rotor | Vanes load the slot walls each rev. | Slot root corners |
| Cam ring | Vane tips pass 6.5–8.6 × 10¹⁰ times (6–8 vanes): contact (surface) fatigue | Ring bore surface (pitting, spalling) |
| Rolling bearings (if used) | Rolling contact fatigue. L10 life is itself a fatigue rating. | Races |
| Housing and side plates | Pressure pulsation at z per rev | Port edges, bolt holes |
| Housing bolts and O-ring joints | Pressure cycles at each start and stop (few), pulsation, vibration | Bolt threads if preload is too low to keep the joint closed |
| Under-vane springs (if used) | One cycle per rev each | Better to avoid them, or design them for infinite life |

## Vane tip wear

From the teammates' *Formulas and Calculations* (2026-11-05, [references.md](references.md#team-notes)), with numbers
from [calcs/vane_kinematics.py](../calcs/vane_kinematics.py). The 3.22 in cam bore is illustrative (a round ring with
e = 0.06 in). The layout is now single-lobe ([D36](decisions.md)), and the team's CAD has 7 vanes and a 3.246 in bore
([CAD check](#cad-check)). The team's tracker (2026-12-03) puts the peak vane tip PV at about 332,000 psi·ft/min
(team's figure, not reproduced), with supplier ratings for the carbon vanes still to get.

| Diameter | D (in) | Surface speed (ft/min) | Surface speed (m/s) | Centripetal acceleration (g) |
|---|---|---|---|---|
| Rotor rim | 3.10 | 2,922 | 14.8 | 571 |
| Cam bore (illustrative) | 3.22 | 3,035 | 15.4 | 593 |

- **Contact force.** A vane would keep going in a straight line; the ring bore stops it by pushing it inward
  (centripetal force). The vane pushes back on the ring with an equal outward force, often called centrifugal force.
  That reaction, from about 570 g acting on the vane's mass, plus any under-vane pressure, holds the tip on the ring
  and seals the cells.
- **Sliding distance.** The rotor diameter and speed are both fixed, so the tip speed can't be lowered. Materials,
  coatings, finish and lubrication have to manage it. Over 50,000 h the tips slide about 2.8 × 10⁹ m (2.8 million
  km).
- **Wear budget.** Archard's law: worn volume ∝ contact force × sliding distance ÷ hardness. If a tip can lose about
  0.002 in (50 µm) before leakage gets bad, the wear rate must stay below about **0.018 µm per 1,000 km**
  (1.8 × 10⁻⁵ µm per km). The team notes give 0.02 µm per km, which is 1,000× too lenient; this is the corrected
  figure.
- **Team view.** Only very hard, coated pairs come close: nitrided or PVD-coated steel vanes on hardened cast iron,
  with a honed ring bore. Plain aluminium, bronze or unfilled plastics would wear out in a small fraction of the life.
  This is recorded as the team's argument. The vane choice stays open ([materials.md](materials.md#current-choices)),
  and the team expects to add a lubricant ([Q3](open-questions.md)), which changes the wear regime.
- **To check.** In a sliding vane pump the vane moves outward as its tip wears, so tip wear alone doesn't open a tip
  gap. Pin down what the 50 µm protects (tip profile, ring track, vane length left in the slot) before using it as a
  limit.

**Ring bore finish (team proposal).** Honed to 8–16 µin Ra, the usual range for a sliding seal surface. Honing (a
rotating, reciprocating stone) smooths a bore and also improves its roundness and cylindricity. The team's reasons:

- The R-134a film between tip and ring is very thin. Peaks taller than the film touch metal to metal, causing wear,
  scuffing and heat. Keeping Ra below the film thickness lets the tips ride on liquid more of the time.
- Over 2.8 × 10⁹ m, rough peaks act like a file on the tips and shed debris that scores the slots and side plates.
- Valleys are channels that leak past the tips. Smoother surfaces seal better.
- Rougher surfaces make more friction heat, and more risk of the liquid boiling at the tip.

See [manufacturing.md](manufacturing.md#critical-to-function-features).

## Reliability

The 50,000 h MTBF is handled the way industry handles it for mechanical equipment ([D12](decisions.md)), in two
parts.

**1. Reliability prediction.** The unit fails if any part fails, so its failure rate is the sum of its parts':
MTBF = 1/Σλᵢ ≥ 50,000 h, i.e. Σλᵢ ≤ 2.0 × 10⁻⁵ per hour (0.175 per unit-year).

- The budget covers the pump mechanism only ([D17](decisions.md)): bearings, vanes, ring, rotor, side plates and
  shaft. The motor, magnetic coupling and isolation valves are judged separately against their suppliers' ratings.
- NSWC-11 (*Handbook of Reliability Prediction Procedures for Mechanical Equipment*) is the standard source for
  mechanical parts. It builds each failure rate from the design itself (loads, materials, lubricant viscosity,
  contamination) rather than from a fixed table value. Motor and coupling rates come from vendor data.
- The prediction assumes a constant failure rate during useful life. A population that just meets the MTBF looks
  like this, from [calcs/reliability.py](../calcs/reliability.py):

| Running time | Hours | Fraction of units surviving |
|---|---|---|
| 1 year | 8,760 | 83.9% |
| Median life (MTBF × ln 2) | 34,657 | 50.0% |
| MTBF | 50,000 | 36.8% |

**2. Keep wear-out beyond the life.** A constant failure rate only holds if nothing wears out inside the 50,000 h.
The usual way to ensure that:

| Part | Industry-standard check | Target |
|---|---|---|
| Rolling bearings (if used) | ISO 281 basic rating life L10h: the life 90% of bearings reach before fatigue | **L10h ≥ 50,000 h** at rated conditions. API 610 requires only 25,000 h for process pumps; guideline tables give 40,000–60,000 h for continuous-duty pumps. |
| Sleeve bearings (if used) | PV limit and wear rate of the bearing material | Wear allowance not used up in 50,000 h |
| Vanes and ring | Wear rate at the tip-to-ring contact | Wear allowance not used up in 50,000 h, without vane lift-off |
| Shaft, rotor, vanes, housing | Fatigue | Infinite life ([above](#fatigue)) |

L10 and MTBF measure different things: L10 is a 90%-survival life for one part, while MTBF is a mean for the whole
unit. Sizing bearings to L10h ≥ 50,000 h keeps their wear-out beyond the life. Their contribution to Σλᵢ during
useful life still comes from the prediction in part 1.

### What it means for maintenance

MTBF counts unscheduled failures; it says nothing about scheduled maintenance. This pump needs none: there's no
shaft seal, no oil to change and no bearings to regrease. The maintenance events are failures, each handled by field
repair or by swapping the unit and remanufacturing it at the factory ([serviceability.md](serviceability.md)).

At a 50,000 h MTBF (5.7 years of continuous running), with each failure repaired or swapped, from
[calcs/reliability.py](../calcs/reliability.py):

| Years installed | Original pumps failed | Expected failures per installed position |
|---|---|---|
| 1 | 16% | 0.18 |
| 2 | 30% | 0.35 |
| 3 | 41% | 0.53 |
| 5 | 58% | 0.88 |
| 10 | 83% | 1.75 |

For a fleet, every 1,000 pumps in service need about 175 repairs or swaps a year.
