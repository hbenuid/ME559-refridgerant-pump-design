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
| 4 | 3D CFD with a moving mesh | Port shape, local flow losses | The passages, without the moving vanes, done 2026-12-08 ([CFD](#cfd-port-passages)). A moving mesh only if a lower level can't answer a question |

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
| 4 | Port pressure drop, by hand ([Q29](open-questions.md)) | Flow from step 2 | Done by CFD at the swept flow, with a hand check: 0.91 psi at the inlet ([CFD](#cfd-port-passages)) |
| 5 | Bearing load and life ([D16](decisions.md), [bearing trade](#bearing-trade-study)) | Side load from steps 2–3 | Not started here. The team has bushing PV estimates ([bearing trade](#bearing-trade-study)) |
| 6 | Magnetic coupling: start-up torque at −20 °F, breakaway torque, and eddy-current heat if the can is metal ([Q28](open-questions.md), [Q22](open-questions.md)) | Torque from steps 2–3 | Not started here. The team has a slip torque spec ([magnetic drive](#magnetic-drive)) |
| 7 | Relief valve set point and size, by hand ([Q27](open-questions.md)) | Flow from step 2, [calcs/pressure_cases.py](../calcs/pressure_cases.py) | Not started |
| 8 | FEA (Level 3) | Final part shapes and sizes from steps 2–7 | Planned |
| 9 | CFD (Level 4) | Only if a step above can't answer a question | Port passages and can-space holes done 2026-12-08 ([CFD](#cfd-port-passages)) |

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

The team's latest export came out of Onshape on 2026-12-08 as two files: the assembly,
[cad/2026-12-08__Mag_pump_assembly.step](../cad/2026-12-08__Mag_pump_assembly.step), and a parts file,
[cad/2026-12-08__Mag_pump_parts.step](../cad/2026-12-08__Mag_pump_parts.step), with one of each part the team makes.
They replace the snapshot of 2026-12-03
([cad/2026-12-03__Mag_pump_assembly.step](../cad/2026-12-03__Mag_pump_assembly.step)), which stays in `cad/` for
comparison, as does the first one of 2026-11-19
([cad/2026-11-19__Mag_pump_assembly.step](../cad/2026-11-19__Mag_pump_assembly.step), with one STEP per part in
[cad/2026-11-19__Mag_pump_assembly/](../cad/2026-11-19__Mag_pump_assembly/)).
[calcs/cad_check.py](../calcs/cad_check.py) reads the assembly and measures it; every number in this section comes
from that script, run on the 2026-12-08 files
(`uv run calcs/cad_check.py --parts cad/2026-12-08__Mag_pump_parts.step`) unless it says otherwise. Lengths are in
inches. The shaft axis is Y, from the front cover (−Y) to the motor (+Y), and angles run from the top (+Z), where the
rotor comes closest to the ring, towards +X.

### Changes since the 2026-12-03 snapshot

Measured by the script on both files (`uv run calcs/cad_check.py cad/2026-12-03__Mag_pump_assembly.step` for the
older one):

| Item | 2026-12-03 | 2026-12-08 |
|---|---|---|
| Housing, front cover, motor adapter | Drawn as turned shapes: no draft on any wall | Drawn as castings: draft on every as-cast wall, R0.1 rounds ([cast parts](#cast-parts)) |
| Housing | 68.217 in³; round Ø7.750 rear flange | 86.897 in³; the rear flange has four bolt ears at the top, bottom and sides, reaching 4.51 from the axis |
| Motor adapter | 38.760 in³; plain Ø6.000–7.000 body | 43.037 in³; drafted body with four cored side windows, and four bolt ears matching the housing's |
| Screws, housing to adapter | 4 on a 6.749 circle; 0.600 of thread in a hole 0.700 deep | 4 through the ears, on an 8.200 circle; 0.500 of thread in a hole drilled through the adapter's 0.500 ear |
| Screws, adapter to motor | 4 drawn | None drawn; the adapter's four holes on the 5.875 circle stay |
| Housing ports | Bores 1.547 and 1.234, 1.077 and 1.033 long, with 2.300 and 1.950 spot faces; boss faces run back to the flange at Y 1.64 | Same bores, 1.264 and 1.217 long, no spot faces; boss faces end at Y 1.27 |
| Front cover | A Ø4.500 band 0.0625 into the housing bore (the clash); 34.246 in³ | The band is now the O-ring groove, root Ø4.155; 33.584 in³ |
| Cover O-ring | Not drawn | AS568-243 drawn, half out of its groove ([O-ring gland](#front-cover-o-ring-gland)) |
| End-plate draft | 5° on 17 of 20 port, groove and notch walls | None; the plates grow from 12.007 and 12.000 in³ to 12.528 and 12.521 |
| Ring dowels (3/16 × 1.5) | Holes 0.1875: 0.0002 press fit in the ring and both end plates | Holes 0.1881: 0.0004 clearance in all three |
| Shaft | Ø0.500 from Y 1.45 to 3.45; collar behind the rear bushing to Y 1.42 | Ø0.625 from Y 1.45 to a shoulder at 2.20, where the inner magnet hub starts, then Ø0.500; collar to Y 1.39 |
| Vanes as drawn | All pushed fully into their slots | Four reach 1.005 from the axis, into the rotor below their slots; two reach into the ring ([parts that share volume](#parts-that-share-volume)) |
| Housing's part name | Housing | 01 Housing again |

Everything else measures the same: the rotor, ring, vanes, side gaps, ports, lands and under-vane grooves of the
pumping element, the bushings, can, magnet hubs, motor block, the cover and can screws, the drain holes and the
anti-rotation pin. The pump's size hasn't changed, so the [motor sizing](#motor) still holds. The
[motor fit](#fit-on-the-teams-adapter) is rerun on the new adapter.

**The parts file** holds the 12 parts the team makes: 01 to 06, 08, 13, 15a and 15b, one vane and one bushing. Each
has the same volume as in the assembly, to 0.0001 in³. It leaves out the bought parts: the coupling's two magnet hubs
and its can ([magnetic drive](#magnetic-drive)), the motor ([D35](decisions.md)), and the screws, pins and O-ring.

**Against the team's task tracker** of 2026-12-03 ([references.md](references.md#received-2026-12-03)), the open items
stand like this in the 2026-12-08 STEP. The team has since locked the physical design at this snapshot
([D45](decisions.md)), so those not done stay as they are:

- Cover O-ring (AS568-243) into its groove: drawn, and the groove is the tracker's (root Ø4.155, 0.188 wide), but
  the O-ring is mated off centre (point 3 below).
- Can O-ring: not drawn, and there is no face groove for it in the housing's rear face, which has only the Ø1.000
  shaft passage. The tracker disagrees with itself on whether the groove goes in the housing or in the bought can's
  flange ([manufacturing.md](manufacturing.md#01-housing)).
- Shoulder at Y 2.20: done. The shaft now steps from Ø0.625 to Ø0.500 at Y 2.20, where the inner hub starts
  ([Q35](open-questions.md)). The hub nut and washer aren't drawn.
- Inner magnet hub keyway: not cut; the hub is unchanged (4.712 in³).
- Adapter thread depth (0.68 to 0.64): overtaken. The adapter is redrawn, and the housing screws now thread through
  its 0.500 ears (point 7).
- Cover flange-to-spigot length: 0.885, what stack S5 assumes
  ([tolerance analysis](manufacturing.md#tolerance-analysis)). The rotor keyway depth isn't measured here.
- Interference detection: the team's intended fits aren't the only overlaps yet. The vanes, the O-ring and two screw
  heads still share volume with other parts ([parts that share volume](#parts-that-share-volume)).
- Mass properties: the [parts table](#parts) gives each part's volume; mass needs its material's density.
- Manufacturability: the castings are drafted and rounded and the end plates' draft is out, but the rounds are
  smaller than the tracker's minimum and the bore's lead-in chamfer isn't there (points 1 and 2).
- Displacement: unchanged at 0.754 in³/rev, against the tracker's 0.795 ([Q33](open-questions.md)).

The front cover clash, which the tracker didn't list, is gone: the band that clashed is now the O-ring groove.

### Parts

22 distinct parts, 43 in all. No part has a material assigned in the file.

| Part | Count | Volume of one, in³ |
|---|---|---|
| 01 Housing | 1 | 86.897 |
| 02 Front Cover | 1 | 33.584 |
| 03 Front End Plate | 1 | 12.528 |
| 04 Cam Ring | 1 | 3.886 |
| 05 Rear End Plate | 1 | 12.521 |
| 06 Rotor | 1 | 3.898 |
| 07 Vane | 7 | 0.029 |
| 08 Shaft | 1 | 1.367 |
| 09 Bushing | 2 | 0.340 |
| 10 Inner Magnet Hub | 1 | 4.712 |
| 11 Containment CAN | 1 | 1.614 |
| 12 Outer Magnet Hub | 1 | 5.407 |
| 13 Motor Adapter | 1 | 43.037 |
| 14 Motor | 1 | 334.747 |
| 15a Rotor Key | 1 | 0.016 |
| 15b Hub Key | 1 | 0.015 |
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 0.014 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 0.041 |
| O-ring -243 4.109 x 0.139 | 1 | 0.203 |
| Socket head cap screw 1/4-20 x 0.5 | 6 | 0.047 |
| Socket head cap screw 3/8-16 x 1 | 4 | 0.184 |
| Socket head cap screw with low head 5/16-18 x 1.25 | 6 | 0.116 |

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
sealing face).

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
| Draft on the port, groove and notch walls at the sealing face | none on any of the 20 walls |
| Housing port, −X side | bore 1.547 dia, 1.264 long, no spot face; boss 2.400 wide, its face 3.550 from the axis and from Y -1.27 to 1.27 (the rear flange starts at 1.64) |
| Housing port, +X side | bore 1.234 dia, 1.217 long, no spot face; boss 2.050 wide, its face 3.550 from the axis and from Y -1.10 to 1.27 (the rear flange starts at 1.64) |
| Drilled holes from the can space to the side passages | 2 × 0.125 dia, Y 1.29 to 2.04, on the +X and −X sides |

### Shaft, bushings, coupling and motor

| Item | CAD | Docs |
|---|---|---|
| Bushings | 2 flanged sleeves, bore 0.6265, OD 0.875 / 1.125, 1.000 long | Sleeve option of [D16](decisions.md) (open) |
| Shaft journal, diametral clearance | 0.6250, 0.0015 | — |
| Shaft diameters, front to rear | 0.625 from Y -1.22 to 1.27; 0.875 from Y 1.29 to 1.39; 0.625 from Y 1.45 to 2.20; 0.500 from Y 2.20 to 3.45; 0.375 from Y 3.48 to 3.83 | — |
| Bushing centres apart; inner hub centre beyond the rear bushing | 1.580, 2.035 | For step 5 (bearing load) |
| Containment can | ID 2.440, OD 2.520, wall 0.040, flat end 0.040 thick, flange 0.100 | Material open ([Q28](open-questions.md)) |
| Inner magnet hub | OD 2.300, Y 2.20 to 3.45 | Magnets not drawn |
| Outer magnet hub bore | 2.800, Y 2.30 to 4.15 | Magnets not drawn |
| Radial gaps: inner hub to can, can to outer hub, total | 0.070, 0.140, 0.250 | — |
| Axial overlap of the two hubs | 1.150 | — |
| Axial room at the can end: inside (to the inner hub), outside (to the outer hub) | 0.560, 0.100 | — |
| Motor face: pilot, bolt circle, shaft | 4.500, 5.875, 0.625 | NEMA 56C: pilot (AK) 4.500, bolt circle (AJ) 5.875, shaft (U) 0.625 |

### Containment can at 300 psig

Unchanged since 2026-11-19. Wall 0.040 in at mean radius 1.240 in; end 0.040 in thick over radius 1.220 in. Compared
with the 30,000 psi minimum yield of annealed 316 stainless (check), with no safety factor. The formulas are thin-shell
and flat-plate hand formulas ([Roark](references.md#used), Table 11.2 cases 10a and 10b), not FEA.

| Stress | psi | Times the 316 yield |
|---|---|---|
| Tube, hoop (p·r/t) | 9,300 | 0.31 |
| Tube, axial (p·r/2t) | 4,650 | 0.16 |
| Flat end, edge held fixed (3pa²/4t²) | 209,306 | 6.98 |
| Flat end, edge simply supported (3(3+ν)pa²/8t²), at the centre | 345,355 | 11.51 |
| Hemispherical end of the same 0.040 in (p·r/2t) | 4,650 | 0.15 |

A flat end reaches the yield stress at 0.106 in thick with a fixed edge, or 0.136 in simply supported.

### Bolted joints

| Screw | Through | Hole dia | On a circle of | Holes | Screws placed | Threads into | Tap drill | Screw length in the tapped hole | Tapped hole depth |
|---|---|---|---|---|---|---|---|---|---|
| Socket head cap screw 3/8-16 x 1 | 01 Housing | 0.406 | 8.200 | 4 | 4 | 13 Motor Adapter | 0.312 | 0.500 | 0.500 |
| Socket head cap screw with low head 5/16-18 x 1.25 | 02 Front Cover | 0.344 | 5.249 | 6 | 6 | 01 Housing | 0.257 | 0.490 | 0.650 |
| Socket head cap screw 1/4-20 x 0.5 | 11 Containment CAN | 0.281 | 3.626 | 6 | 6 | 01 Housing | 0.201 | 0.400 | 0.550 |

The adapter's four 0.406 holes on the 5.875 motor bolt circle have no screws in this file
([motor fit](#fit-on-the-teams-adapter)).

### Dowels

| Dowel | Pins | Radius and angle | Into | Pin dia | Hole dia | Interference | Length in the hole |
|---|---|---|---|---|---|---|---|
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 1.300 at 0° | 05 Rear End Plate | 0.1877 | 0.1873 | 0.0004 | 0.200 |
| Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 1.300 at 0° | 01 Housing | 0.1877 | 0.1873 | 0.0004 | 0.300 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 03 Front End Plate | 0.1877 | 0.1881 | -0.0004 | 0.460 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 04 Cam Ring | 0.1877 | 0.1881 | -0.0004 | 0.580 |
| Hardened ground machine dowel pin 3/16 x 1.5 | 2 | 1.940 at 160°, 345° | 05 Rear End Plate | 0.1877 | 0.1881 | -0.0004 | 0.460 |

### Cast parts

The housing, front cover and motor adapter are green-sand castings ([process routes](manufacturing.md#process-routes),
[D37](decisions.md), [D44](decisions.md)). The script lists each wall along the pull (Y), its draft, and which way it
draws: a wall that draws to +Y comes free of the sand as the pattern moves towards the rear, one that draws to −Y as it
moves towards the front. Blends and holes across the pull are left out. The radial distance is that of each wall's
centre.

| Part | Walls with draft: angle, which way it draws, how many, how far from the axis, Y | Walls with no draft | Rounds |
|---|---|---|---|
| 01 Housing | 6° to +Y, 1, 3.20–3.20, Y -2.17 to 1.55; 6° to −Y, 4, 2.27–2.43, Y -1.20 to 1.18; 3° to +Y, 6, 3.55–3.73, Y -0.14 to 1.55; 2° to +Y, 32, 3.88–4.51, Y 1.64 to 2.04 | 2 × flat, 2.27 from the axis; 2 × flat, 3.55 from the axis; Ø0.187; 6 × Ø0.201; 6 × Ø0.257; 4 × Ø0.406; Ø1.000; Ø4.375 | R0.005 × 14, R0.1 × 59 |
| 02 Front Cover | 2° to +Y, 1, 2.99–2.99, Y -2.83 to -2.17 | 6 × Ø0.344; Ø4.155; 2 × Ø4.373 | R0.1 × 1 |
| 13 Motor Adapter | 6° to +Y, 1, 3.16–3.16, Y 2.04 to 5.86; 6° to −Y, 1, 3.60–3.60, Y 2.57 to 6.45; 3° to +Y, 8, 3.37–3.37, Y 3.07 to 5.48; 3° to −Y, 32, 3.88–4.51, Y 2.04 to 2.45 | 4 × Ø0.312; 4 × Ø0.406; Ø4.500 | R0.1 × 57, R0.5 × 16 |

Housing: lead-in chamfer at the front of the Ø4.375 bore: none. On-axis features in the rear face (Y 2.04): Ø1.000.

The same check on the 2026-12-03 file finds no draft on any wall of the three parts, and four R0.12 rounds on the
housing.

### Front cover O-ring gland

O-ring -243 4.109 x 0.139: 0.139 cross-section, 4.109 ID, as drawn.

| Item | CAD |
|---|---|
| Groove in the cover's spigot | root Ø4.155, 0.188 wide, Y -1.640 to -1.452 |
| Housing bore; cover spigot; radial gap | Ø4.375; Ø4.373; 0.0010 |
| Gland depth (bore to groove root, on the radius) | 0.1100 |
| Squeeze (cross-section less gland depth, over cross-section) | 20.9% |
| Stretch of the ID onto the groove root | 1.1% |
| Groove fill (O-ring section over groove section) | 73% |
| O-ring centre against the groove centre, along Y | -0.094 (O-ring at Y -1.640) |
| Cover flange face to spigot end (stack S5 assumes 0.885) | 0.885 |

### Parts that share volume

| Parts | Pairs | in³ each | What it is |
|---|---|---|---|
| 01 Housing / Socket head cap screw 3/8-16 x 1 | 2 | 8.3e-07 | **Clash**: the screw head sits 0.0016 in into the part, 3.825 in from the axis |
| 04 Cam Ring / 07 Vane | 1 | 0.00503 | **Clash**: from 1.553 to 1.618 in from the axis, Y -0.289 to 0.289 in |
| 04 Cam Ring / 07 Vane | 1 | 0.00851 | **Clash**: from 1.580 to 1.696 in from the axis, Y -0.289 to 0.289 in |
| 06 Rotor / 07 Vane | 3 | 0.00282 | **Clash**: from 1.005 to 1.062 in from the axis, Y -0.289 to 0.289 in |
| 06 Rotor / 07 Vane | 1 | 0.00285 | **Clash**: from 1.004 to 1.062 in from the axis, Y -0.289 to 0.289 in |
| 01 Housing / Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 0.00003 | Dowel press fit (expected) |
| 01 Housing / O-ring -243 4.109 x 0.139 | 1 | 0.00314 | O-ring drawn at its free size (see the O-ring gland) |
| 01 Housing / Socket head cap screw 1/4-20 x 0.5 | 6 | 0.00668 | Screw drawn at full size in a tapped hole (expected) |
| 01 Housing / Socket head cap screw with low head 5/16-18 x 1.25 | 6 | 0.01175 | Screw drawn at full size in a tapped hole (expected) |
| 02 Front Cover / O-ring -243 4.109 x 0.139 | 1 | 0.10997 | O-ring drawn at its free size (see the O-ring gland) |
| 05 Rear End Plate / Hardened ground machine dowel pin 3/16 x 0.5 | 1 | 0.00002 | Dowel press fit (expected) |
| 13 Motor Adapter / Socket head cap screw 3/8-16 x 1 | 4 | 0.01687 | Screw drawn at full size in a tapped hole (expected) |

### Running motion

[cad/models/pump_running.py](../cad/models/pump_running.py) makes the snapshot turn, in text-to-cad. The shaft, rotor,
keys and inner magnet hub turn as one. The outer hub follows them through the coupling, with slip ignored. Each vane
slides in its slot so its tip stays on the ring: wherever the STEP draws a vane, the model moves it along its slot
until its tip touches the ring, which also undoes the misplaced vanes of the 2026-12-08 file. The rotor turns
counterclockwise seen from the front, so the −X port is the inlet, as [Q34](open-questions.md) assumes. WEG's motor
([D35](decisions.md), [references.md](references.md#vendor-cad)) replaces the team's placeholder block, seated on the
adapter as in the [motor fit](#fit-on-the-teams-adapter). It is one solid, so its shaft and key stay still while the
outer hub turns. [figures/pump_running.gif](figures/pump_running.gif) shows one turn of the 2026-12-08 snapshot at
1/180 of real speed, with the front cover, its O-ring and the front end plate left off.

text-to-cad's interference check, run on the 2026-12-08 snapshot with WEG's motor, as built and at six points in the
turn, finds no moving part sharing volume with another. No vane cuts into the ring or the rotor, and the shaft, rotor
and hubs clear the bushings, end plates and can. 23 fixed overlaps remain, the same at every point: the 22 in the
table above that don't involve the vanes, and the motor's shaft key in the outer hub's plain bore (the missing
keyway). The check treats every part as rigid and exact: it says nothing about bushing running clearance, deflection
or thermal growth.

### What it means

New on 2026-12-08:

1. **The castings are drawn for the mould, and each parts at the face it bolts to.** Every as-cast wall of the housing
   draws towards the rear: the body at 6°, the port bosses' sides at 3°, and the rear flange and its ears at 2°. So
   the housing's pattern parts at its rear face (Y 2.04), the face the adapter bolts to. The adapter's outside draws
   the other way, its body at 6° and its ears at 3°, so it parts at its front face, the same joint. Both parting
   lines sit on faces that are machined flat anyway, so the flash comes off with the facing cut. The front cover's
   only as-cast wall, its flange rim, has 2° and parts at the flange's rear face; its spigot is machined all over.
   Every wall without draft is a machined bore, hole or port face, apart from two gallery end walls (below). The
   draft meets the tracker's rule of 2° outside and 3° in pockets everywhere. The housing body's 6° is three times
   that minimum and adds iron at the rear; the housing has grown 27%, from 68.2 to 86.9 in³, with the ears and
   drafted body (check with the team why 6°).
2. **The cores, rounds and bore edge fall short of the tracker's rules in places.**
   - The housing's side galleries draw towards the front at 6°: they come from its core, as the route says. Two of
     the four gallery end walls, at the bottom, have no draft, where the two at the top have 6° (check whether the
     core box needs it).
   - The adapter's inside and its four side windows draw towards the rear, against its outside, so they come from a
     core too, as the tracker's "cored side windows" says.
   - Every casting round is R0.1: 59 on the housing, 57 on the adapter and 1 on the cover. The tracker asks for
     R0.12 at least. The adapter's windows have R0.5 corners; the housing's R0.005 rounds are edge breaks on the
     machined port faces.
   - The housing's Ø4.375 bore has no lead-in chamfer at its front edge, so the cover O-ring meets a sharp edge as
     the cover goes in. The tracker asks for 15–20°.
   - A STEP of the finished part can't show machining stock, gates, risers or core prints. Those go on the casting
     drawing.
3. **The cover O-ring is in, but half out of its groove.** The groove matches the tracker: root Ø4.155, 0.188 wide.
   Against the Ø4.375 bore that gives a 0.110 gland depth, 20.9% squeeze, 1.1% stretch and 73% groove fill, which
   look normal for a static radial seal (check against the Parker O-Ring Handbook, ORD 5700, which the tracker
   cites). But the O-ring is mated with its centre on the groove's front edge (Y −1.640), 0.094 forward of the
   groove's centre. Half of it sits inside the cover's spigot (0.110 in³ shared), so the STEP can't pass an
   interference check. It needs mating to the groove's centre. The gap it seals across, spigot to bore, is 0.0010
   on the radius at nominal size. That is the extrusion gap, and the tracker already plans stacks for the squeeze and
   this gap ([tolerance analysis](manufacturing.md#tolerance-analysis)).
4. **The vanes are drawn out of place.** The vanes and slots are unchanged, and each vane lines up with its slot.
   But four reach 1.005 from the axis, past the bottom of their slot-root holes (1.130 − 0.188 / 2 = 1.036), so
   they cut into the rotor. Two reach into the ring, up to 1.696 from the axis where the bore is at 1.580. In
   Onshape, each vane's slide needs a limit, or its tip mated to the ring. In the running model, which places every
   vane on the ring, nothing clashes.
5. **The pump hangs lower.** The housing's and adapter's bottom ears reach 4.514 below the shaft axis, 1.013 below
   WEG's motor feet ([motor fit](#fit-on-the-teams-adapter)). It was 0.374 with the round flange. A spacer under
   the motor feet now has to be over 1 in, or the pump needs a foot of its own ([Q15](open-questions.md)).
6. **The side screw heads sit on a round, and may be hard to reach.** The housing-to-adapter screws are on an 8.200
   circle, 4.100 from the axis. The two beside the ports sit 0.0016 into the housing, on the round between the port
   boss and the flange, so they don't seat flat; a spot face there fixes it. They are also outboard of the port faces
   (3.550 from the axis) and in line with the ports from the front, so a fitting in the port may stop a hex key
   reaching them (check with the fitting sizes).
7. **The adapter now takes the housing screws through its ears.** Each 3/8-16 screw has 0.500 of thread in a tapped
   hole drilled right through the 0.500 ear, so the tip stands out behind it. That is 1.33 times the screw
   diameter, less than the 0.600 in the 2026-12-03 flange and short of the 1.5 times often used for cast iron
   (check against the team's fastener calculation). The four motor screws aren't drawn.
8. **The ring dowels are now loose in every part.** The two 3/16 × 1.5 pins that line up the ring and end plates have
   0.0004 clearance in the ring and both plates, where they had 0.0002 interference in all three. The cartridge then
   comes apart by hand for remanufacture, but a pin can fall out when it does, and the ring can shift on the plates
   by up to the clearance, small next to the 0.003 rotor-to-ring gap at the top. Stack S3 has these dowels in its
   loop, so it needs rerunning with the clearance ([tolerance analysis](manufacturing.md#tolerance-analysis)). A
   press fit in one part, usually the plate, keeps the pins with it (check with the team which they intend). The
   anti-rotation pin is still drawn as a press fit in both the housing and the rear end plate, where the tracker has
   a clearance hole in the plate ([serviceability.md](serviceability.md)).
9. **The housing ports have lost their spot faces.** The bores are the same, 1.547 and 1.234 (the tap drills for
   SAE −20 and −16 straight-thread O-ring ports, check), and now 1.264 and 1.217 long. Each boss face is 2.400 or
   2.050 wide, wider than the old spot faces of 2.300 and 1.950, so the whole boss face can be the port's machined
   seal face if it's faced to the port's finish (check against SAE J1926-1, [Q14](open-questions.md)). The boss
   faces now stop at Y 1.27, 0.37 short of the flange, where they ran back to it before.
10. **The shaft has its shoulder.** It steps from Ø0.625 to Ø0.500 at Y 2.20, where the inner magnet hub starts,
    so the hub has something to sit against ([Q35](open-questions.md)). The nut and washer that would clamp it there
    aren't drawn yet. The team's Goodman check on the shaft is to be redone when a diameter or fillet changes
    ([fatigue](#fatigue)), and this is one.
11. **The end plates have no draft now.** Their chosen route is continuous-cast bar
    ([process routes](manufacturing.md#process-routes)), so that is right. The ports, lands and grooves at the
    sealing face are unchanged.

Unchanged since 2026-12-03:

12. **The size is locked, and it is bigger than the smallest practical pump.** The CAD is a single-lobe pump: a
    round ring offset by e = 0.070 in, a 0.579 in long rotor and 7 vanes. It sweeps 0.754 in³ per turn, 11.75 GPM at
    3600 RPM or 11.26 GPM at 3450 RPM. The vane-pocket model passes pumps of 2.0–4.8 GPM at a 0.0005 in side gap,
    and [D10](decisions.md) asked for the smallest practical pump, but the team has locked the physical design at
    this size ([D45](decisions.md), [Q33](open-questions.md#answered)).
13. **The side gaps are close to the model's reference.** They are 0.0006 in per side at the rotor and 0.0007 in at
    the vane ends, against 0.0005 in in the model. With the switching feed the model passes up to about 0.001 in at
    its reference size, but it hasn't been run at the CAD's size yet. Holding 0.0006 in still means ground or lapped
    faces ([Q31](open-questions.md)).
14. **The lands are plain, with no relief notches.** Each end plate has two 130° kidney ports with a 50° land between
    them. A pocket between two vanes opens over at most 47.2° (one 51.4° vane pitch less a vane's thickness), so no
    pocket ever opens to both ports at once, and it is closed off for 2.8° as it crosses a land. A pocket opens to
    the next port all at once, not gradually through a notch, so its pressure can jump ([Q36](open-questions.md)).
    Plain edges with a short closed stretch are what the vane-pocket model assumes (1°), so it can be run at this
    land.
15. **The under-vane groove switches with the ports.** Each end plate's groove is split into a 230° arc on the +X
    side, which runs under both sealing lands, and a 110° arc on the −X side. Each arc is joined to the port on its
    side by a shallow notch. If +X is the outlet, every vane crossing a sealing land has outlet pressure under it,
    which is the change the model suggested ([Q30](open-questions.md)). The file doesn't say which port is the inlet
    or which way the rotor turns ([Q34](open-questions.md)).
16. **The vanes differ from the model's.** The CAD has 7 vanes, 0.1248 in thick and 0.400 in tall, with a 0.25 in tip
    radius. The model's reference has 8, and `displacement.py` uses 0.10 in as a placeholder thickness. The slots are
    0.1252 in, so the vane-to-slot clearance is 0.0004 in, a little under the model's 0.0005 in. At full protrusion,
    0.257 in of each vane (64%) is still in its slot.
17. **The bearings are sleeves, and the coupling hangs outboard.** Two flanged sleeve bushings in the end plates carry
    a 0.625 in shaft with 0.0015 in diametral clearance. Their centres are 1.580 in apart, and the inner magnet hub's
    centre is 2.035 in beyond the rear bushing. This is the sleeve option of [D16](decisions.md), and these lengths
    go into step 5 of the [order of work](#order-of-work).
18. **The containment can's flat end is far too thin.** The end is 0.040 in thick, the same as the wall. The tube is
    fine at 300 psig (9,300 psi hoop stress). The flat end isn't: the hand formulas give 209,306 psi at the edge if
    it's held fixed and 345,355 psi at the centre if it's simply supported, about 7 and 11.5 times the yield of
    annealed 316 stainless. A flat end needs 0.106–0.136 in just to reach yield, before any safety factor. A
    hemispherical end of the same 0.040 in would see 4,650 psi. There is 0.560 in of room between the inner hub and
    the can end, so a thicker flat end can grow inwards. A domed end bulges outwards, where there is only 0.100 in
    before the outer hub. The team now buys the can with the coupling, rated for at least 300 psig
    ([Q28](open-questions.md)), so the drawn can stands in until the maker's drawing comes.
19. **The coupling can't be checked yet.** The hubs are plain solids with no magnets drawn. The radial gap from the
    inner hub to the outer hub's bore is 0.250 in (0.070 in inside the can and 0.140 in outside it), and the hubs
    overlap axially for 1.150 in. Torque comes in step 6.
20. **The motor is a NEMA 56C face motor.** The adapter has a 4.500 in pilot and a 5.875 in bolt circle, and the motor
    shaft is 0.625 in, matching NEMA 56C (check). That is the standard motor of [D33](decisions.md).
21. **The can space drains to both sides.** Two 0.125 in holes run from the space behind the rear end plate to the side
    passages, one on each side. With one side at outlet pressure, liquid flows from the outlet through the can space
    to the inlet. That cools the can and bushings but costs volumetric efficiency; the model treats the space as a
    dead end ([Q32](open-questions.md)). The [CFD](#cfd-port-passages) puts this loop at 2.05 GPM, 17.5% of the
    swept flow, at 150 °F.
22. **The rotor clears the ring by 0.003 in at the top.** The model and `displacement.py` assume they touch. Its
    effect isn't modelled.

### Known issues in the locked design

The team locked the physical design at this snapshot on 2026-12-08 ([D45](decisions.md)), so the model isn't being
changed for these. They are listed so the analysis, the report and any later revision account for them.

In the parts:

- **Casting rounds** are R0.1 everywhere, under the tracker's R0.12 minimum (point 2).
- **No lead-in chamfer** at the front of the housing's Ø4.375 bore, where the cover O-ring goes in (point 2).
- **No can O-ring**, and no face groove for one in the housing or the can.
- **The two side screw heads** sit on the boss round, and a port fitting may block a hex key (point 6).
- **Mounting:** the bottom ears hang 1.013 below the motor feet (point 5).
- **Pins:** the ring dowels are loose in every part, and the anti-rotation pin is a press fit in the rear end plate
  where the tracker has a clearance hole (point 8).
- **Outer hub:** its bore has no keyway for the motor's 3/16 in key ([motor fit](#fit-on-the-teams-adapter)).
- **The can's flat end** is far too thin for 300 psig; the drawn can stands in for the bought one (point 18).
- **The can-space holes** join the outlet to the inlet: 2.05 GPM, 17.5% of the swept flow, goes round at 150 °F,
  so the pump delivers at most 82.5% of its swept volume, under the 85% of [D34](decisions.md), before any leakage
  past the vanes (point 21, [CFD](#cfd-port-passages)).

Only in how the model is drawn, with no part changed:

- **The cover O-ring** is mated half out of its groove (point 3).
- **The vanes** are drawn in and out of their slots (point 4).
- **Not drawn:** the hub nut and washer, the magnets, the motor screws, and WEG's motor in place of the placeholder
  block ([cad/vendor/](../cad/vendor/), [D35](decisions.md)). The BOM lists the nut, washer and motor screws all the
  same; the shaft's thread takes a jam nut but not a full-height one ([bom.md](bom.md#rows-not-in-the-cad)).
- **No material** is assigned to any part in the file; they are chosen in [D37](decisions.md)–[D44](decisions.md).

### How it was checked

- **By hand:** swept volume 2 × 0.070 × 0.5788 × (π × 3.240 − 7 × 0.1248) = 0.754 in³; largest pocket opening
  51.43° − 2 asin(0.1248 / (2 × 1.693)) = 47.2°, at the ring's largest radius 1.623 + 0.070 = 1.693 in; hoop stress
  300 × 1.240 / 0.040 = 9,300 psi; flat end with a fixed edge 3 × 300 × 1.220² / (4 × 0.040²) = 209,306 psi. O-ring
  gland: depth (4.375 − 4.155) / 2 = 0.110 in; squeeze 1 − 0.110 / 0.139 = 20.9%; stretch 4.155 / 4.109 − 1 = 1.1%;
  fill π × 0.0695² / (0.188 × 0.110) = 73%; groove centre (−1.640 − 1.452) / 2 = −1.546, so the O-ring at −1.640 is
  0.094 forward of it. All match the script. `displacement.py` takes the ring as D_r + 2e = 3.240 in rather than the
  CAD's 3.246 in, so its swept volume is very slightly low.
- **Planted faults:** the cast-part checks were run on a test solid with a known 4° wall and a 15° × 0.060 in
  lead-in chamfer, and found both. On the 2026-12-03 file they find no draft, as expected of turned shapes.
- **With a second STEP reader:** text-to-cad's interference check of the running model found the same fixed
  overlapping pairs as the table above, apart from the vanes, which the model places on the ring, and the motor
  ([running motion](#running-motion)). Both use the OpenCascade kernel, so this checks the script's logic, not the
  kernel.
- **Built into the script:** it stops with an error if the rotor isn't 3.1 in, if the end plates don't close the ring
  faces, if the ports don't follow the ring bore, if the two end plates are ported or drafted differently, or if a
  dowel sits differently in the same part.
- **Validation:** none yet. The can formulas are to be checked against Roark.

### Not checked

- Which port is the inlet and which way the rotor turns ([Q34](open-questions.md)).
- Tolerances and surface finish: a STEP file has none, so the 0.0006 in gaps, the dowel fits and the O-ring gland
  are nominal.
- Machining stock, gates, risers and core prints on the castings, and the draft inside the cores' own core boxes.
- The can by FEA (step 8). The real edge of the can end lies between the two plate cases above.
- The front cover, housing and bolts at 300 psig.
- Magnet torque (step 6).

## CFD: port passages

Step 9 of the [order of work](#order-of-work), and the port pressure drop of step 4, by 3D CFD in OpenFOAM
([D6](decisions.md#d6-tooling)). [calcs/cfd_ports.py](../calcs/cfd_ports.py) builds the case from the team's
2026-12-08 STEP ([D45](decisions.md)), meshes it, solves it and prints the tables below
(`uv run calcs/cfd_ports.py`, about 30 minutes on 12 cores). It also draws two pictures and an animation, which are
meant for the presentation.

It meshes the latest model, not the STEP as received: the inner magnet hub is fitted to the shaft as the running model
draws it ([cad/models/inner_hub.py](../cad/models/inner_hub.py)). The STEP draws the hub 0.100 in loose all round on
the shaft, a ring of liquid under it. The first run, with that ring open, put 2.07 GPM (17.6%) round the can loop; the
rerun of 2026-12-08 with the hub fitted gives the numbers below. The ring hardly mattered.

### Model

| Item | How it is modelled |
|---|---|
| Fluid region | Everything wetted inside the housing: both port bores, the C-shaped chamber cast round the cam ring on each side, the kidney slots through both end plates, and the can space with its two 0.125 in drilled holes ([CAD check](#cad-check) point 21) |
| Vane pockets | Not meshed. The ring bore is a solid plug. Its faces under the inlet slots draw the swept flow, 11.75 GPM at 3600 RPM, evenly out of the slots, and its faces under the outlet slots push the same flow in. No leakage past the vanes. |
| System | 55 psig at the inlet pipe and 150 psig at the outlet pipe. The fittings aren't drawn, so each bore carries on as a straight pipe 5 in long. −X is the inlet, as [Q34](open-questions.md) assumes. |
| Moving parts | The shaft, keys and inner magnet hub turn at 3600 RPM, counterclockwise seen from the front. The hub is fitted to the shaft, Ø0.500 in line to line and keyed, and meshed as one solid with the shaft and keys. |
| Liquid | R-134a saturated liquid at 150 °F ([D9](decisions.md)): 0.0369 lb/in³, 1.728 × 10⁻⁴ in²/s. The hot end of the range, where the liquid is thinnest and lightest, so the most goes through the holes. |
| Flow | Steady, incompressible, turbulent: k-ω SST with wall functions ([references.md](references.md#used)). |
| Simplified | Gaps smaller than a mesh cell are closed: the bushings, the side gaps, rotor to ring. Each kidney slot tapers from 0.14 in wide to almost nothing; its thin end, under 0.03 in wide, is filled, 0.028 in² or 5% of the slot area, because the solver went unstable in it. |
| Mesh | snappyHexMesh, 1,606,171 cells: 0.1 in cells in the open, 0.025 in at the walls, 0.0125 in in the slots and drilled holes. |

### Results

| Flow | GPM |
|---|---|
| Swept by the vanes | 11.75 |
| Through the inlet pipe: what the pump delivers | 9.70 (82.5% of swept) |
| Round the can-space loop (swept less delivered) | 2.05 (17.5% of swept) |
| Same, by hand: two 0.125 in holes in series | 2.47 |

| Pressure | Value |
|---|---|
| Inlet slots, mean over their faces | 54.07 psig |
| Outlet slots, mean over their faces | 150.46 psig |
| Lost from the inlet pipe to the slots | 0.914 psi |
| Lost from the slots to the outlet pipe | 0.459 psi |
| Dynamic head of the mean slot speed, by hand | 0.402 psi |

| Speed | ft/s |
|---|---|
| Kidney slots: mean at the swept flow, by hand | 7.6 |
| Kidney slots: fastest 1% of cells | 13.2 |
| Drilled holes: mean at the loop flow, by hand | 54 |
| Drilled holes: fastest cell | 95 |

![Streamlines through the cut-away pump, coloured by speed](figures/cfd/flow_cutaway.png)

*Streamlines in the lower half of the pump, cut through the port axes, coloured by speed on a log scale. Liquid comes
in on the left, splits round both end plates and turns down into the kidney slots. On the right it rises out of the
slots and leaves with a swirl. The dark line on the right is liquid going from the outlet chamber up the drilled hole
into the can space.*

![Liquid speed on the cut through the port axes](figures/cfd/speed_section.png)

*Speed on the same cut. The fastest liquid, dark blue, is in the two drilled holes. The spinning magnet hub stirs the
can space.*

![Dots carried along the streamlines through the cut-away pump](figures/cfd/flow_animation.gif)

*The same flow as dots carried along the streamlines at their own speeds, 240 times slower than real, in a 1.2 s loop.
The vanes aren't shown: the CFD replaces the pumping element with its port faces.*

![The pump at work, seen from the front, cut through the middle of the cam ring](figures/cfd/pumping.gif)

*The pump at work, from [calcs/cfd_pumping.py](../calcs/cfd_pumping.py): the rotor and vanes of the 2026-12-08 CAD
turning counterclockwise, one revolution in 4 s, 240 times slower than real. In the port passages the liquid follows
the CFD's streamlines, drawn only where the cut is liquid. In the vane pockets it isn't computed: it rides round with
its pocket, appearing as the pocket grows over the inlet port and going as it shrinks over the outlet port. Colour is
pressure: the CFD's in the passages, and in each pocket that of the port it is open to. The pockets are a thin
crescent, at most 0.14 in deep, because the ring is offset from the rotor by only 0.070 in.*

### Checks

- **By hand (verification):** the two holes as orifices in series (sharp entry 0.5, exit 1.0, Blasius friction; K =
  3.30 in all) pass 2.47 GPM, against the CFD's 2.05 GPM: the CFD's path loses more than the textbook losses, as
  expected with the jets turning and hitting the hub. The pressure lost at the inlet slots is about twice the dynamic
  head of the mean slot speed, a plausible loss for the turn from the chamber into the slots (check).
- **Mesh:** a coarser run (`--coarse`: 866,526 cells, 0.05 in at the walls, 0.025 in in the holes, the slots
  unchanged) gives 1.99 GPM round the loop, 0.856 psi lost at the inlet and 0.502 psi at the outlet, against 2.07
  GPM, 0.871 and 0.447 psi on the fine mesh. The loop flow moves 4% between the two meshes. Both were run with the hub
  as received, before the fitted-hub rerun; the coarse case hasn't been rerun. The slot cells are the same size in
  both, so the slot losses aren't mesh-checked.
- **Convergence:** the residuals level off after about 600 iterations rather than falling further, which points to
  some unsteady flow, probably the jets in the stirred can space. Over the last 40% of the 1500 iterations the inlet
  flow moved 1.6%, and the inlet-slot pressure 14% of its 0.93 psi drop below 55 psig.
- **Mesh quality:** checkMesh fails one check, 9 highly skewed faces out of 1.6 million. The fastest cells in the
  slots, up to 94.7 ft/s, sit at corners where a slot face meets a filled end or a slot wall: artifacts of the even
  draw imposed on the slot faces. The table gives the fastest 1% instead.
- **Validation:** none. There is no test data.

### What it means

1. **The ports and passages are big enough.** Liquid loses 0.91 psi between the inlet pipe and the vane pockets at
   the swept flow, and 99% of the slot cells stay under 13.2 ft/s. The inlet's margin to boiling
   ([real-fluid check](requirements.md#real-fluid-check)) loses less than 1 psi to the ports ([Q29](open-questions.md)).
2. **The can-space holes cost 17.5% of the flow.** They join the outlet chamber to the inlet chamber through the can
   space, and 2.05 GPM goes round. The pump delivers at most 82.5% of its swept volume before any leakage past the
   vanes, under the 85% pass mark of [D34](decisions.md), which [D45](decisions.md) applies to this pump. The
   design is locked, so this is a [known issue](#known-issues-in-the-locked-design), not a change. A restriction in
   one hole, or a single hole to the inlet side with the can fed through the rear bushing, would cut it (not
   modelled; [Q32](open-questions.md)).
3. **The loop barely flushes the can.** The liquid from the holes crosses the 0.16 in gap between the housing's rear
   face and the magnet hub, from one hole to the other, and doesn't reach the far end of the can (check). Whether
   that cools the can enough waits on its eddy-current heat ([Q28](open-questions.md)).
4. **The holes carry jets at up to 95 ft/s** that hit the magnet hub's front face (check for wear on its coating).

### Moving vanes, stage 1

A first CFD with the vanes moving, run 2026-12-08: [calcs/cfd_vanes.py](../calcs/cfd_vanes.py)
(`uv run calcs/cfd_vanes.py`, about 25 minutes). It meshes the seven vane pockets and the two kidney-port slots of
the 2026-12-08 CAD, not the passages above. Half the rotor's length is modelled, from its mid-plane (a symmetry
plane) to one end plate, where the pockets slide past the ports through OpenFOAM's cyclicACMI interfaces. Each
pocket's mesh is placed by formula every time step: turned with the rotor, and stretched through its depth to reach
the ring. The vane tips touch the ring, so no liquid passes a vane. The slots end at 55 and 150 psig. The liquid is
slightly compressible (ρa², 14,519 psi at 150 °F, from CoolProp), so a sealed pocket builds pressure. Laminar, no
leakage, half a degree per time step, three turns with the last one recorded.

| Result, last turn | Value |
|---|---|
| Displaced by the modelled pockets | 11.47 GPM (the displacement formula gives 11.75: it keeps only the first-order term in e) |
| Out through the outlet port, mean | 11.40 GPM, 99.4% of displaced |
| Out through the outlet port, lowest and highest | 9.6 to 13.0 GPM, seven dips a turn |
| In through the inlet port, mean | 12.01 GPM |
| Highest pocket pressure | 348 psig, as the pocket reaches the top |
| Lowest pocket pressure | below zero absolute for 6.2° of the turn, just past the top |

![Pressure in one pocket as it goes round a turn](figures/cfd/vane_pocket_pressure.png)

![Flow out of the pump over a turn](figures/cfd/vane_outlet_flow.png)

![The moving-vane CFD: pressure at the rotor's mid-plane](figures/cfd/vane_cfd.gif)

*Pressure at the rotor's mid-plane from the moving-vane CFD, one turn, 218 times slower than real. The colour scale
stops at 40 and 170 psig; the pockets at the top go beyond both.*

What it means:

1. **The moving mesh works.** The pockets turn and change shape as the CAD says, and the flow out matches what they
   displace to 0.6%.
2. **The pocket at the top is squeezed, then pulled below zero.** As a pocket reaches the top it is sealed for 3.2°
   by the plain 50° land, and for several degrees either side it reaches a port only through the port's thin end,
   0.009 in wide. Its pressure rises to 348 psig, then falls below zero absolute as it leaves the top, where real
   liquid would boil (cavitate; the model can't, [D9](decisions.md)). Sealed only over the 3.2°, the squeeze alone
   would add 74 psi (by hand, ρa² ln(V_in/V_top)); the thin port ends make it worse. This answers
   [Q36](open-questions.md): the trapped pocket matters (check).
3. **Each pocket opens to the outlet at inlet pressure.** Outlet liquid rushes back into it, its pressure overshoots
   to about 215 psig and rings, and the flow out dips: from 9.6 to 13.0 GPM, seven times a turn. Relief notches at
   the land ends would open the pocket gradually and soften both.
4. **Mass isn't conserved at the sliding interfaces.** About 5% more liquid comes in at the inlet than leaves at the
   outlet each turn, though the pockets don't fill up: the interfaces lose it. The loss across the interface was
   measured directly in a short check run, and switching on OpenFOAM's flux correction (`correctPhi`) didn't help.
   It is most likely the very thin faces at the ports' ends. The outlet flow, the pressures and the timing stand;
   the size of the peaks is to confirm on a finer mesh (check).

Limits: no leakage (side gaps, slot clearances, under-vane spaces), which would relieve the trapped pocket; laminar;
no cavitation; the passages above the slots are left out. Stage 2 joins the moving pockets to the port passages of
the [CFD above](#cfd-port-passages) and refines the ports' thin ends.

### Not modelled

- The vanes moving, in the passage model above: the pocket pressure pulses and the uneven draw along each slot. The
  [moving-vane CFD](#moving-vanes-stage-1) and the [vane-pocket model](#level-1-vane-pocket-model) cover the pockets.
- Leakage past the vanes, which adds to the can-space loop.
- −20 °F: the liquid is denser and thicker, so somewhat less goes round the loop. Not run.
- Boiling and cavitation ([D9](decisions.md)), and the fittings.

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
choice largely sets wear life. The team's CAD of 2026-12-08 uses two flanged sleeve bushings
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

The team's CAD of 2026-12-08 has a NEMA 56C face motor, a 0.040 in can with a flat end that is too thin for 300 psig
(a stand-in for the bought can), and no magnets drawn yet ([CAD check](#cad-check)).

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
3. **The motor would be oversized if the pump shrank.** At the smallest sizes a 2 hp motor runs at 10–41% load,
   where efficiency and power factor fall, and a 1 hp motor in the same frame would fit. The size is locked at the
   team's CAD ([D45](decisions.md)), so the 2 hp motor stands.
4. **The pump turns 1.4–2.0% slower than 3600 RPM** at the CAD's heaviest load, and flows that much less
   ([Q4](open-questions.md)).
5. **The coupling's torque is set by the pump, not the motor.** The motor gives about 36 in·lbf at full load. The
   coupling only has to pass the pump's start-up torque with margin (step 6 of the [order of work](#order-of-work)),
   which the model doesn't give yet. The highest running peak is 23.9 in·lbf.

#### Fit on the team's adapter

WEG's STEP of the 00236ET3E56C-S ([references.md](references.md#vendor-cad)) is placed on the adapter of the team's
CAD of 2026-12-08 in place of the placeholder block, by its pilot and mounting face, feet down. Measured by
[cad/models/motor_fit.py](../cad/models/motor_fit.py) (`cad run cad/models/motor_fit.py --check`), with an exact
interference check of the whole assembly:

| Item | Measure | Value |
|---|---|---|
| Motor against the adapter (pilot and face) | Shared volume | none |
| Motor's tapped holes (0.3125 in tap drill) | Count, circle, angles | 4 on 5.874 in, at 45°, 135°, 225°, 315° |
| Adapter's clearance holes (0.406 in) | Count, circle, angles | 4 on 5.875 in, at 45°, 135°, 225°, 315° |
| Adapter screws into the motor | Drawn; motor's drilled depth | none drawn; 0.866 in |
| Motor shaft beyond the mounting face | Length | 2.063 in |
| Motor shaft in the outer hub's 0.625 in bore | Engaged length; tip to the bore's inner end | 1.813 in; 0.237 in |
| Motor's shaft key against the outer hub | Shared volume; width × length | 0.0223 in³; 0.187 × 1.417 in |
| Outer hub's end face to the motor (off the shaft) | Axial gap | 0.061 in |
| Motor feet below the shaft axis | Depth | 3.501 in |
| Lowest pump part (01 Housing) | Depth below the axis; below the feet | 4.514 in; 1.013 in |

What it means:

1. **The motor bolts on as drawn.** The pilot seats in the adapter's recess and the four holes line up, with the
   motor feet down. Nothing clashes between the motor and the adapter. The redrawn adapter of 2026-12-08 changes
   none of this.
2. **The outer hub needs a keyway.** The motor's shaft carries a 3/16 in key, 1.42 in long. The hub's bore is plain,
   so the key runs through the hub wall. The hub needs a 3/16 in keyway and a set screw to hold it on the shaft.
3. **The real shaft is 0.183 in longer than the placeholder's** (2.063 in against 1.880 in from the face, the NEMA
   56C length). It still ends 0.237 in short of the hub's inner end, so the hub as drawn takes it.
4. **The hub clears the motor by only 0.061 in.** Its end face sits that close to the motor's shaft seal boss. A
   small motor's shaft can float axially in its bearings by a few thousandths, so this works, but there is little
   room to move the hub toward the motor (check).
5. **The motor screws are no longer drawn.** On 2026-12-03 four 3/8-16 × 1 screws reached 0.500 in into the motor's
   holes, drilled 0.866 in deep: 1.33 times the screw diameter, enough for steel and short of the 1.5 times often
   used for cast iron (check the motor's end bell material and thread depth). The team's fastener calculation flags
   the same joint and needs the motor drawing to clear it (tracker, 2026-12-03).
6. **The pump can't stand on the motor's feet.** The bottom bolt ears of the housing and adapter reach 4.514 in below
   the shaft axis, 1.013 in below the bottom of the feet; the round flange of 2026-12-03 reached 0.374 in below. On
   a flat base the pump would hit first. It needs a spacer of more than 1 in under the motor feet, or a foot on the
   pump itself ([Q15](open-questions.md)).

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
| Shaft | Rotating bending from the hydraulic side load (single-lobe) and coupling magnetic pull. Torque ripple at z per rev. The team's Goodman check gives a factor of 4.7, to redo if any shaft diameter or fillet changes (tracker, 2026-12-03; not reproduced). The CAD of 2026-12-08 adds a shoulder at Y 2.20 in, so it needs redoing ([CAD check](#cad-check)). | Shoulders (team: fillets r ≥ 0.03 in), keyway, magnet-rotor fit |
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
