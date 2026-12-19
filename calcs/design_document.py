"""Design calculations summary (PDF) for the final deliverables' Supporting Documentation folder.

Builds docs/design-calculations.pdf: the design basis, the pump's size, the Level 1 vane-pocket model, the motor and
coupling, bushings, fatigue and reliability, the containment can, the bolted joints, the tolerance stacks and the
known issues, each with the script that computes it. The numbers are quoted from docs/functional-design.md,
docs/requirements.md, docs/manufacturing.md, docs/bom.md and docs/decisions.md, where each traces to a calcs/
script; the figures are the model's PNGs in docs/figures/ and a frame of the running-pump animation.

Edit the text here, not the PDF, and rerun.

    uv run calcs/design_document.py
"""
from PIL import Image

from pdf_doc import CAPTION, FIGURES, H1, H2, ROOT, Spacer, bullets, build, figure, p, table, title_block
from reliability import revolutions

OUT = ROOT / "docs" / "design-calculations.pdf"
DATE = "2026-12-10"
VANES = 7                         # locked design (D45)
IDEAL_GPM, RISE_PSI = 11.75, 95   # locked design at 3,600 RPM; 150 - 55 psig
HYDRAULIC_HP = IDEAL_GPM * RISE_PSI / 1714     # hp = GPM x psi / 1714


def pump_frame():
    gif = Image.open(FIGURES / "pump_running.gif")
    gif.seek(0)
    return gif.convert("RGB")


def basis():
    return [
        *title_block("Design Calculations Summary", "Sealless rotary vane pump for liquid R-134a, magnetic-coupling "
                     "drive", DATE),
        p("This document summarises the calculations behind the design: what each one checks, its result, and what "
          "the result means for the pump. Each number comes from a Python script in the team's repository, named in "
          "its section (<i>calcs/…</i>), and the open problems are listed at the end. Results marked <b>reference "
          "pump</b> are for the model's reference size (e = 0.05 in, L = 1.0 in, 8 vanes); the locked design is "
          "e = 0.070 in, L = 0.579 in, 7 vanes."),
        p("1. Design basis", H1),
        table([
            ["Item", "Value", "What it sets"],
            ["Fluid", "Liquid R-134a, treated as liquid at all times over −20 °F to 150 °F", "150 °F: thinnest "
             "liquid (0.114 cP, 63.8 lb/ft³), most leakage. −20 °F: thickest (0.394 cP, 86.5 lb/ft³), most drag"],
            ["Pressures", "55 psig in, 150 psig out: 95 psi rise", "Leakage, torque and power"],
            ["Design pressure", "300 psig", "An idle pump at 150 °F reaches 263 psig, rounded up for hot spots, "
             "spikes and the relief setting; 300 psig is R-134a's saturation pressure at 160 °F (calcs/"
             "pressure_cases.py)"],
            ["Speed", "3,600 RPM (2-pole motor)", "Flow and vane cycles"],
            ["Life", "50,000 h MTBF, continuous running", "About 10<super>10</super> load cycles: every loaded part "
             "needs infinite fatigue life"],
            ["Volume", "7,000 a year for 5 years (35,000)", "Process and tooling choices"],
            ["Rotor diameter", "3.1 in (fixed by the brief)", "Everything else is sized around it"],
            ["Flow", "Ours to choose; the smallest practical pump must deliver at least 85% of its swept volume at "
             "150 °F", "The size, the side gaps and the vane-feed design"],
        ], [0.15, 0.37, 0.48]),
    ]


def sizing():
    return [
        p("2. Size of the pump", H1),
        p("The locked design (team CAD of 2026-12-08, revised 2026-12-09 and 2026-12-10) is a single-lobe pump: a round rotor "
          "turning off-centre in a round ring. Measured from the STEP file by <i>calcs/cad_check.py</i>:"),
        table([
            ["Item", "Value (in)", "Item", "Value (in)"],
            ["Rotor diameter", "3.1000", "Vanes", "7, at 51.4° pitch"],
            ["Ring bore", "3.2460, round", "Vane size", "0.1248 × 0.400 × 0.5786"],
            ["Eccentricity e", "0.0700", "Vane-to-slot clearance", "0.0004"],
            ["Rotor length L", "0.5788", "Side gap", "0.0006 per side at the rotor; 0.0007 at the vane ends"],
            ["Rotor to ring at the top", "0.0030", "Swept volume", "<b>0.754 in³/rev</b>"],
            ["", "", "Ideal flow", "<b>11.75 GPM at 3,600 RPM</b> (11.26 at 3,450)"],
        ], [0.22, 0.2, 0.22, 0.36]),
        Spacer(1, 6),
        figure(pump_frame(), "The team's CAD of 2026-12-10 from the front, cover and end plate removed: the rotor "
               "(blue) with its seven carbon vanes (orange) in the round cam ring. A frame of the running-pump "
               "animation; the direction of rotation is assumed.", width=0.42),
        bullets([
            "<b>Displacement</b> (<i>calcs/displacement.py</i>): V = 2eL(πD<sub>c</sub> − zt), with D<sub>c</sub> = "
            "D<sub>r</sub> + 2e. By hand: 2 × 0.070 × 0.5788 × (π × 3.240 − 7 × 0.1248) = 0.754 in³. The formula "
            "reads 1–4% high against the exact swept volume, less with more vanes.",
            "<b>Single lobe</b>, not balanced: a round ring is simply bored and honed, the end plates and housing "
            "are simpler, and each vane strokes once a turn instead of twice. The cost is a steady side load of "
            "about 300 lbf per inch of rotor length at 95 psi on the bushings, and rotating bending in the shaft.",
            "<b>Smallest practical pump.</b> The model's size sweep (8 steel vanes, 0.0005 in side gap) finds the "
            "smallest sizes that pass 85% at 150 °F deliver 2.0–4.8 GPM, depending on the vane feed. The locked pump "
            "is deliberately larger: at small sizes manufacturing limits the pump rather than leakage (at e = 0.02 "
            "in, a ±0.001 in error in e is ±5% of flow).",
            f"<b>Hydraulic power</b> at the locked size is {HYDRAULIC_HP:.2f} hp (11.75 GPM × 95 psi) before losses.",
        ]),
    ]


def model():
    return [
        p("3. Level 1 vane-pocket model", H1),
        p("<i>calcs/vane_pocket_model.py</i> follows each pocket between two vanes through one turn in 0.05° steps, "
          "as a control volume with the liquid's compressibility, and adds four leakage paths: past the rotor faces "
          "(solved as Reynolds flow, the main path), the vane ends, the vane tips and the vane slots. It gives "
          "delivered flow, torque, power and the force pressing each vane on the ring. About 33,000 cases run in "
          "under a minute. Two ways of feeding the space under the vanes are compared: outlet pressure always, or "
          "the pocket's own pressure (switching)."),
        figure(FIGURES / "vane-pocket-efficiency.png", "Volumetric efficiency at 150 °F against the side gap between "
               "rotor face and end plate (reference pump, steel vanes). The rotor-face gap is the main leak.",
               width=0.8),
        table([
            ["Feed", "Vanes", "°F", "Vol. eff.", "Shaft hp", "Overall eff.", "Tip friction hp", "Torque mean / peak "
             "(in·lbf)", "Tip force min / max (lbf)"],
            ["Outlet", "Tool steel", "150", "93.4%", "1.81", "40%", "1.01", "31.7 / 32.4", "4.2 / 14.0"],
            ["Outlet", "Carbon-graphite", "150", "92.6%", "1.43", "51%", "0.63", "24.9 / 25.6", "0.8 / 10.4"],
            ["Outlet", "Carbon-graphite", "−20", "98.4%", "1.46", "53%", "0.63", "25.5 / 26.5", "−1.1 / 10.4"],
            ["Switching", "Tool steel", "150", "97.4%", "1.38", "60%", "0.51", "24.1 / 24.9", "−1.3 / 11.3"],
            ["Switching", "Carbon-graphite", "150", "97.0%", "1.04", "79%", "0.18", "18.2 / 18.8", "−4.9 / 7.5"],
            ["Switching", "Carbon-graphite", "−20", "99.4%", "1.07", "79%", "0.18", "18.8 / 19.5", "−4.9 / 7.5"],
        ], [0.1, 0.14, 0.06, 0.09, 0.09, 0.1, 0.1, 0.16, 0.16]),
        p("Reference pump, 0.0005 in side gap. A negative tip force means the vane lifts off the ring.", CAPTION),
        p("What it shows", H2),
        bullets([
            "<b>The side gap decides the pump.</b> With outlet pressure under the vanes the pump needs a side gap of "
            "0.0005 in or less to pass 85%; with the switching feed, up to about 0.001 in passes. The locked CAD "
            "has 0.0006 in per side, and the tolerance stacks hold 0.0008–0.0014 in in total (Section 9).",
            "<b>Hot is the leaky case.</b> Leakage at −20 °F is a third or less of that at 150 °F (the liquid is 3.5× "
            "more viscous), and running torque at −20 °F is only about 2% higher.",
            "<b>Light vanes cut friction about threefold</b>: 0.16–0.18 hp of tip friction for carbon-graphite "
            "against 0.51 hp for steel with the switching feed. This is the model's case for carbon vanes.",
            "<b>But light vanes can lift off</b> with the switching feed (about −5 lbf for carbon-graphite), which "
            "would leak. The CAD's under-vane groove split may already prevent it; that arrangement is not "
            "modelled yet (open check).",
            "<b>Vane count</b> matters little for leakage: from 6 to 12 vanes the switching-feed shaft power goes "
            "from 1.24 to 1.64 hp while volumetric efficiency stays at 97%.",
        ]),
        figure(FIGURES / "vane-pocket-pressure.png", "Pocket pressure over one turn (reference pump), with the "
               "sealed zones between the ports enlarged. The model's trapped-pocket peak is 154 psig (outlet feed, "
               "150 °F) to 191 psig (−20 °F).", width=0.85),
        figure(FIGURES / "vane-pocket-tip-force.png", "Vane tip force over one turn for each vane material and "
               "feed (reference pump). Below zero, the vane lifts off the ring.", width=0.85),
        p("How the model was checked", H2),
        table([
            ["Check (verification, 2026-11-10)", "Model", "Expected", "Error"],
            ["Delivered flow, no leakage", "14.115 GPM", "14.115 GPM", "0.00%"],
            ["Torque, no leakage", "13.69 in·lbf", "13.69 in·lbf", "0.00%"],
            ["Switching feed: flow and torque", "15.362 GPM, 14.90 in·lbf", "By hand", "0.00%, 0.02%"],
            ["Energy balance", "—", "—", "−0.00% / −0.04%"],
            ["Volume balance", "0.0924 GPM", "0.0923 GPM", "0.1%"],
            ["Side-gap leakage solver", "0.3918 GPM", "Analytic", "0.01%"],
        ], [0.4, 0.22, 0.2, 0.18]),
        p("Validation against test data from a real pump: not yet done.", CAPTION),
    ]


def drive():
    return [
        p("4. Motor and magnetic coupling", H1),
        p("<i>calcs/motor_sizing.py</i> runs the vane-pocket model at the locked size (0.0005 in side gap) over "
          "both feeds, both vane materials and both temperatures: delivered flow 11.0–12.5 GPM, <b>shaft power "
          "0.81–1.30 hp</b>, highest running peak torque <b>23.9 in·lbf</b>. The heaviest case is outlet feed, "
          "steel vanes, −20 °F."),
        table([
            ["Motor", "Rating", "Full-load torque", "Speed at this load (est.)", "Load"],
            ["WEG 00236ET3E56C-S (chosen)", "2 hp, 2-pole, 3-phase, TEFC, 56C, 3,520 RPM", "35.8 in·lbf",
             "3,548 RPM: swept flow 1.4% below the 3,600 RPM figure", "40–65% of 2 hp"],
            ["Baldor VEM3555 (alternative)", "2 hp, 3,490 RPM", "36.1 in·lbf", "3,528 RPM: 2.0% below", "—"],
        ], [0.24, 0.26, 0.13, 0.25, 0.12], chosen=(1,)),
        Spacer(1, 4),
        bullets([
            "<b>Why 2 hp, not 1.5 hp:</b> 1.5 hp would run at 54–87% load, and the model leaves out bushing "
            "friction, the coupling's eddy-current loss and start-up. 2 hp keeps margin for those.",
            "<b>Coupling:</b> the first candidate, KTR MINEX-S SA 60/8, carries 62.0 in·lbf at about 68 °F, against "
            "the 23.9 in·lbf running peak and the motor's 35.8 in·lbf full-load torque. Its speed limit is 3,600 "
            "RPM. The team's spec is set by starting, not running: at least 60 in·lbf with a soft starter or 90 "
            "in·lbf starting direct on line. <b>The start-up torque check is not done yet.</b>",
        ]),
        p("5. Bushings", H1),
        p("Two flanged antimony-impregnated carbon sleeves, 1.000 in long, run on the 17-4PH shaft's HVOF-coated "
          "0.6250 in journals with 0.0015 in diametral clearance; the rear flange takes the thrust. The single-lobe "
          "side load, about 300 lbf per inch of rotor length, gives a PV of about 80,000–85,000 psi·ft/min (team's "
          "estimate, not reproduced), to compare with the carbon supplier's rating. Sleeves or rolling bearings "
          "stays open until that check."),
        p("6. Fatigue and reliability", H1),
        table([
            ["Part", "Load cycles in 50,000 h", "Check"],
            ["Shaft (rotating bending)", "1.08 × 10<super>10</super>", "Goodman factor 4.7 (team's, to redo for "
             "the new shoulder)"],
            ["Vanes and rotor slots (single lobe)", "1.08 × 10<super>10</super>", "Vane bending and slot-root "
             "stress not yet calculated"],
            ["Ring track, one pass per vane", sci(revolutions() * VANES) + f" with {VANES} vanes", "Contact, mostly "
             "compressive"],
        ], [0.33, 0.27, 0.4]),
        p("<i>calcs/reliability.py</i>. Every count is far past the 10<super>6</super>–10<super>7</super> cycle knee "
          "of a fatigue curve, so the loaded parts are steels with an endurance limit (4140 rotor, 17-4PH shaft).",
          CAPTION),
        bullets([
            "<b>What 50,000 h MTBF means</b> in continuous running: a failure rate of 2.0 × 10<super>−5</super> per "
            "hour, so 83.9% of pumps survive their first year, and every 1,000 pumps in service need about 175 "
            "repairs or swaps a year. That is why the pump is built to be repaired on site or swapped and "
            "remanufactured.",
            "<b>Vane tip wear:</b> the tips slide about 49 ft/s against a ring honed to 8–16 µin Ra; the wear "
            "allowance is 0.002 in. The carbon supplier's wear rate in liquid R-134a decides whether that lasts.",
        ]),
    ]


def sci(x):
    """1.08e10 as 1.08 × 10<super>10</super>."""
    m, e = f"{x:.2e}".split("e")
    return f"{float(m):.2g} × 10<super>{int(e)}</super>"


def pressure_parts():
    return [
        p("7. Containment can at 300 psig", H1),
        p("The drawn can stands in for the coupling maker's can. Roark's formulas (<i>calcs/cad_check.py</i>), wall "
          "and end 0.040 in thick, against the 30,000 psi minimum yield of annealed 316 stainless:"),
        table([
            ["Stress at 300 psig", "psi", "× 316 yield"],
            ["Tube, hoop", "9,300", "0.31"],
            ["Tube, axial", "4,650", "0.16"],
            ["Flat end, fixed edge", "209,306", "6.98"],
            ["Flat end, simply supported", "345,355", "11.51"],
            ["Hemispherical end (for comparison)", "4,650", "0.15"],
        ], [0.5, 0.25, 0.25]),
        Spacer(1, 4),
        p("The tube is fine; <b>the flat end as drawn is far too thin</b>. It would reach yield at 0.106 in (fixed) "
          "to 0.136 in (simply supported) thick, and there is room for that. The real can comes with the coupling, "
          "rated by its maker; KTR's two documents disagree on that rating (580 psi against 232 psi), so it is to "
          "confirm in writing."),
        p("8. Bolted joints", H1),
        p("<i>calcs/bom.py</i>: ASTM A574 socket head cap screws, preload 75% of proof load (a joint opened for "
          "service), torque T = 0.20 × F × d. Two checks: the thread in the cast iron must be stronger than the "
          "screw, so an over-tightened screw breaks rather than strips the casting; and the preload must exceed the "
          "300 psig pressure load."),
        table([
            ["Screw", "Into", "Torque", "Thread strip / screw break", "Preload / pressure load"],
            ["1/4-20 × 1/2, can (6)", "Housing, ductile iron", "165 in·lbf (14 ft·lbf)", "2.08", "6.5"],
            ["5/16-18 × 1-1/4 low head, front cover (6)", "Housing, ductile iron", "345 in·lbf (29 ft·lbf)",
             "2.35", "7.3"],
            ["3/8-16 × 1, housing to adapter and adapter to motor (8 in all)", "Gray iron (adapter; motor frame "
             "assumed)", "610 in·lbf (51 ft·lbf)", "1.17", "No pressure load"],
        ], [0.32, 0.18, 0.18, 0.16, 0.16]),
        p("The smallest strip margin, 1.17, rests on a typical shear strength for the iron. Not validated by test.",
          CAPTION),
    ]


def stacks():
    return [
        p("9. Tolerance stacks", H1),
        p("The team's eight stacks, reproduced by <i>calcs/tolerance_stacks.py</i> by worst case, root-sum-square "
          "and Monte Carlo (200,000 assemblies). <b>All eight pass all three ways at 68 °F.</b>"),
        table([
            ["Stack", "What must hold", "Required (in)", "Worst case (in)"],
            ["S1", "Rotor side clearance", "0.00060 to 0.00160", "0.00080 to 0.00140"],
            ["S2", "Vane side clearance", "0.00060 to 0.00160", "0.00120 to 0.00160"],
            ["S3", "Rotor-to-ring gap at the top", "0.00050 to 0.00600", "0.00115 to 0.00510"],
            ["S4", "Vane to slot", "0.00030 to 0.00080", "0.00030 to 0.00080"],
            ["S5", "Cover flange gap", "0.00200 to 0.0200", "0.00390 to 0.0161"],
            ["S6", "Pin enters the rear plate", "≥ 0", "0.00035 to 0.00910"],
            ["S7", "Pin can't hold the cartridge off the wall", "≥ 0.0100", "0.0300 to 0.0700"],
            ["S8", "Outer hub to can", "≥ 0.0500", "0.1115 to 0.1685"],
        ], [0.08, 0.42, 0.25, 0.25]),
        Spacer(1, 4),
        bullets([
            "<b>Over temperature</b> some stacks drift out: S1 at −20 °F (0.00022 to 0.00098 in), S2 at 150 °F "
            "(0.00179 against 0.0016 in), and S4 at both ends by about 0.00005 in. The carbon parts expand much less "
            "than the iron and steel around them.",
            "<b>Side gap and leakage:</b> the stacks allow up to 0.0014 in of total side gap. If it all sits on one "
            "face, that face leaks about four times as much as with the rotor centred, so the model's 0.0005 in "
            "case is optimistic (open check).",
            "Against the CAD, S3 and S8 still pass. S6 fails: the CAD of 2026-12-10 presses the anti-rotation pin "
            "into the rear end plate as well as the housing, where D48 has a clearance hole in the plate.",
        ]),
    ]


def issues():
    return [
        p("10. Known issues and open checks", H1),
        p("The physical design is locked at the team's CAD of 2026-12-08. What the checks found is recorded here as "
          "known issues rather than changed:"),
        table([
            ["Issue", "Effect", "Where it stands"],
            ["Containment can's flat end 0.040 in thick", "Yields at 300 psig as drawn", "The bought can is rated by "
             "its maker; rating to confirm"],
            ["No O-ring or groove for the can seal", "The can joint isn't sealed as drawn", "Size and compound from "
             "the can maker"],
            ["Motor pilot drafted 6°", "The motor can't be fitted", "Drawing change"],
            ["No keyway in the inner or outer magnet hub", "Torque has no positive drive", "Drawing change"],
            ["Washer rests on the thread's root fillet; hub flush with its shaft step", "The hub may not clamp",
             "Axial location and locking open"],
            ["Anti-rotation pin pressed into the rear plate too; ring dowels loose in their holes",
             "Stack S6 fails; the cartridge has to be pulled off the pin at service", "CAD change (D48)"],
            ["Adapter windows run out through its housing face, leaving four legs", "Machining; a guard for the "
             "outer magnet hub (check)", "To check with the team"],
            ["Casting rounds R0.1, under the R0.12 minimum; no lead-in chamfer at the Ø4.375 bore", "Foundry and "
             "assembly", "Drawing change"],
            ["Mounting ears 1.013 in below the motor feet", "Mounting", "Mounting open"],
            ["Can floats 0.0155 in, 22% of the 0.070 in hub-to-can gap", "Can centring", "With the can choice"],
        ], [0.38, 0.32, 0.3]),
        Spacer(1, 6),
        p("Calculations still to do", H2),
        bullets([
            "Run the vane-pocket model at the CAD's 0.0006 in side gap and with the CAD's under-vane groove split.",
            "Flow through the containment-can cavity, which bypasses from outlet to inlet and counts against the 85% "
            "target; and the pressure in a pocket trapped on the plain port lands.",
            "Coupling start-up torque; bushing PV against the supplier's rating; vane bending and rotor slot stress; "
            "the shaft Goodman check after the new shoulder; FEA of the housing and can.",
        ]),
        Spacer(1, 6),
        p("All numbers are the team's results as of 2026-12-10, from the scripts named in each section; the full "
          "record, with every input and source, is in the team repository (docs/functional-design.md, "
          "docs/manufacturing.md and docs/decisions.md).", CAPTION),
    ]


def main():
    story = basis() + sizing() + model() + drive() + pressure_parts() + stacks() + issues()
    build(OUT, "Design calculations summary", DATE, story, "Sealless rotary vane pump for liquid R-134a")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
