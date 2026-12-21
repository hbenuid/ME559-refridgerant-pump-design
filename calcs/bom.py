"""Bill of materials for the assembly drawing (R3-00), with a tightening torque for every screw.

Reads the team's assembly as handed in (submission/, D51), counts each part, and fills the BOM in the drawing's
format: item number, part number, description, quantity. Every part in the file must have a row here, or the script
stops. Part numbers follow D46: the team's R3-01 to R3-15b for the parts named in Onshape, then R3-16 onwards for the
bought parts and fasteners; the three machined castings carry -PC, as on the team's final drawings (D51). Rows for
what the CAD doesn't draw (the can O-ring, the assembly oil) are added and listed separately. Descriptions give the
material and process chosen in D37-D44, and the maker's part number for bought parts.

Torque for each socket head cap screw (D47: alloy steel ASTM A574, black oxide):

    preload  F_i = 0.75 x A_t x S_p       Shigley Eq. 8-31, a reused joint (the pump is opened for service)
    torque   T   = K x F_i x d, K = 0.20  Shigley Eq. 8-27, as-received oiled threads

with the tensile stress area A_t = pi/4 x (d - 0.9743/n)^2 and the A574 proof stress S_p. Then two checks:

- Stripping of the internal thread in the cast iron. Shear area (FED-STD-H28/2, as in Machinery's Handbook)
  A_n = pi x n x L_e x Ds_min x [1/(2n) + 0.57735 x (Ds_min - En_max)], with Ds_min the screw's smallest major
  diameter (class 3A) and En_max the tapped hole's largest pitch diameter (class 2B). Strip load = A_n x the iron's
  ultimate shear strength. It should exceed the screw's breaking load, so a screw tightened too hard breaks rather
  than stripping the casting.
- Joint separation at the 300 psig design pressure (D32): the pressure on the sealed area, shared by the screws,
  against the preload. All of the pressure load is put on the screws (no joint stiffness share), which overstates it.

The motor screws' length is checked here: the shortest standard length that passes the strip check without reaching
the last 5 threads of the motor's drilled hole (a plug tap's chamfer) must be the length the team drew. The hub nut's
fit on the shaft's 3/8-24 end is checked as drawn and against the largest standard nut and washer thicknesses.

Prints Markdown tables quoted in docs/bom.md. Takes about 10 s.

    uv run calcs/bom.py
"""
import math

from cad_check import STEP, cylinders, fasteners, load, on_axis, one, oring_gland, planes, MM, ybox
from pressure_cases import DESIGN_PSIG

# ---------- inputs ----------

# Screws, ASTM A574 up to 1/2 in: proof stress and minimum tensile strength (Fastenal, Mechanical Properties of Inch
# Fasteners, rev. 2009, check against A574 Table 2; current listings give 170 ksi tensile)
PROOF_PSI = 140_000
TENSILE_PSI = 180_000          # the higher value, so the strip check is conservative
K_NUT = 0.20                   # Shigley Eq. 8-27
PRELOAD_SHARE = 0.75           # Shigley Eq. 8-31, reused connection

# Unified threads: d, threads per inch, Ds_min (3A major), En_max (2B pitch). ASME B1.1 limits, as tabulated in
# Machinery's Handbook (check).
THREADS = {
    "1/4-20": (0.2500, 20, 0.2419, 0.2224),
    "5/16-18": (0.3125, 18, 0.3038, 0.2817),
    "3/8-16": (0.3750, 16, 0.3656, 0.3401),
}

# Ultimate shear strength of the irons the screws thread into, psi (check):
#   ductile iron: about 0.9 x tensile (Ductile Iron Society, Ductile Iron Data for Design Engineers)
#   gray iron: Shigley Table A-24, shear modulus of rupture over tensile for ASTM 30 (40/31 kpsi), times the class
#   minimum tensile strength
IRON_SHEAR = {
    "Ductile iron A536 60-40-18": 0.9 * 60_000,
    "Gray iron A48 Class 30": 30_000 * 40 / 31,
}
IRON_OF = {"01 Housing": "Ductile iron A536 60-40-18", "13 Motor Adapter": "Gray iron A48 Class 30",
           "14 Motor": "Gray iron A48 Class 30"}       # the motor's C-face end shield: material not confirmed (check)

MOTOR_HOLE_DEPTH = 0.866       # in, drilled depth of the motor's tapped holes, WEG STEP (cad/models/motor_fit.py)
TAP_CHAMFER_THREADS = 5        # incomplete threads at the bottom of a hole tapped with a plug tap (check)
SHCS_LENGTHS = [0.75, 0.875, 1.0, 1.25, 1.5]     # standard lengths, in

# Hub nut and washer, 3/8 in (largest thicknesses, ASME B18.2.2 and B18.22.1, check)
JAM_NUT_H = 0.227
FULL_NUT_H = 0.337
SAE_WASHER_T = 0.080

# ---------- the BOM ----------
# (part number, CAD part name or None, description, quantity not in the CAD)
ROWS = [
    ("R3-01-PC", "01 Housing", "Housing. Ductile iron ASTM A536 60-40-18, green-sand cast (R3-01-CAST), machined",
     0),
    ("R3-02-PC", "02 Front Cover", "Front cover. Ductile iron ASTM A536 60-40-18, green-sand cast (R3-02-CAST), "
     "machined", 0),
    ("R3-03", "03 Front End Plate", "Front end plate. Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 "
     "or equal), machined, sealing face lapped", 0),
    ("R3-04", "04 Cam Ring", "Cam ring. Gray iron ASTM A48 Class 40, continuous-cast bar, bored and honed", 0),
    ("R3-05", "05 Rear End Plate", "Rear end plate. Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 "
     "or equal), machined, sealing face lapped", 0),
    ("R3-06", "06 Rotor", "Rotor. AISI 4140 quenched and tempered, slots wire EDM, gas nitrided to AMS 2759/6, "
     "ground", 0),
    ("R3-07", "07 Vane", "Vane. Antimony-impregnated carbon-graphite, molded and ground", 0),
    ("R3-08", "08 Shaft", "Shaft. 17-4PH stainless (UNS S17400) H1025, turned and ground, HVOF WC-Co on the "
     "journals", 0),
    ("R3-09", "09 Bushing", "Bushing. Antimony-impregnated carbon-graphite, pressed in and finish-bored", 0),
    ("R3-10", "10 Inner Magnet Hub", "Inner magnet rotor. KTR MINEX-S SA 60/8 internal rotor, Sm2Co17, "
     "bored 0.500 H7 with a 1/8 keyway", 0),
    ("R3-11", "11 Containment CAN", "Containment can. KTR MINEX-S SA 60/8 containment shroud, stainless "
     "1.4571, to be rated 300 psig at 150 °F", 0),
    ("R3-12", "12 Outer Magnet Hub", "Outer magnet rotor. KTR MINEX-S SA 60/8 external rotor, Sm2Co17, "
     "bored 0.625 H7 with a 3/16 keyway and set screw for the motor shaft", 0),
    ("R3-13-PC", "13 Motor Adapter", "Motor adapter. Gray iron ASTM A48 Class 30, green-sand cast (R3-13-CAST), "
     "machined", 0),
    ("R3-14", "14 Motor", "Motor. WEG 00236ET3E56C-S: 2 hp, 2-pole, 3-phase, TEFC, NEMA 56C face", 0),
    ("R3-15a", "15a Rotor Key", "Rotor key. Square key {key}, round ends, carbon steel. McMaster-Carr "
     "98870A696", 0),
    ("R3-15b", "15b Hub Key", "Hub key. Square key {key}, round ends, carbon steel. McMaster-Carr 98870A664",
     0),
    ("R3-16", "Hardened ground machine dowel pin 3/16 x 1.5", "Dowel pin 3/16 x 1-1/2, hardened and ground, alloy "
     "steel, ASME B18.8.2. Zoro 18R150DPSO", 0),
    ("R3-17", "Hardened ground machine dowel pin 3/16 x 0.5", "Dowel pin 3/16 x 1/2, hardened and ground, alloy "
     "steel, ASME B18.8.2. McMaster-Carr 98381A505", 0),
    ("R3-18", "O-ring -243 4.109 x 0.139", "O-ring AS568-243 (4.109 ID x 0.139 CS), HNBR, front cover. Parker "
     "2-243 N1239-70", 0),
    ("R3-19", "Socket head cap screw 1/4-20 x 0.5", "Socket head cap screw 1/4-20 UNC-3A x 1/2, ASTM A574, black "
     "oxide. Torque {torque}", 0),
    ("R3-20", "Socket head cap screw with low head 5/16-18 x 1.25", "Low-head socket head cap screw 5/16-18 UNC-3A x "
     "1-1/4, alloy steel, black oxide. Torque {torque}", 0),
    ("R3-21", "Socket head cap screw 3/8-16 x 1", "Socket head cap screw 3/8-16 UNC-3A x {length}, ASTM A574, black "
     "oxide. Torque {torque}", 0),
    ("R3-22", None, "O-ring, containment can seal. Size and compound per the can maker", 1),
    ("R3-23", "Hex jam nut 3/8-24", "Hex jam nut 3/8-24 UNF, inner magnet hub", 0),
    ("R3-24", "Type A flat washer 3/8 Narrow", "Flat washer 3/8 SAE (ASME B18.22.1 Type A narrow), inner magnet hub",
     0),
    ("R3-25", None, "Assembly oil, POE refrigeration oil ISO VG 32. Thin coat on O-rings, vanes, rotor slots, "
     "bushings and journals at assembly", "A/R"),
]
NOT_IN_CAD = {
    "R3-22": "Not drawn, and no groove for it in the housing or the can",
    "R3-25": "Consumable",
}

# ---------- calculations ----------


def thread_size(name):
    return next(s for s in THREADS if s in name)


def stress_area(size):
    d, n, _, _ = THREADS[size]
    return math.pi / 4 * (d - 0.9743 / n) ** 2


def strip_area(size, engaged):
    d, n, ds_min, en_max = THREADS[size]
    return math.pi * n * engaged * ds_min * (1 / (2 * n) + 0.57735 * (ds_min - en_max))


def screw(size, engaged, iron):
    d = THREADS[size][0]
    at = stress_area(size)
    preload = PRELOAD_SHARE * at * PROOF_PSI
    breaking = at * TENSILE_PSI
    strip = strip_area(size, engaged) * IRON_SHEAR[iron]
    return {"at": at, "preload": preload, "torque": K_NUT * preload * d, "breaking": breaking, "strip": strip}


def key_size(solid):
    """Width, height and length of a square key: distances between its parallel flat sides, and its Y extent."""
    sides = {}
    for f, n in planes(solid):
        if abs(n[1]) > 0.5:                            # the ends, across the shaft axis
            continue
        sign = 1 if next(v for v in n if abs(v) > 1e-3) > 0 else -1
        axis = tuple(round(sign * v, 3) + 0.0 for v in n)
        c = f.center()
        sides.setdefault(axis, []).append((c.X * axis[0] + c.Y * axis[1] + c.Z * axis[2]) / MM)
    widths = sorted(max(v) - min(v) for v in sides.values() if len(v) == 2)
    y0, y1 = ybox(solid)
    return widths[0], widths[-1], y1 - y0


def frac(x):
    """0.1875 -> 3/16, 1.0 -> 1, 1.25 -> 1-1/4."""
    whole, rest = int(x), x - int(x)
    if rest < 1e-3:
        return f"{whole}"
    for den in (2, 4, 8, 16, 32, 64):
        if abs(rest * den - round(rest * den)) < 2e-3:
            f = f"{round(rest * den)}/{den}"
            return f"{whole}-{f}" if whole else f
    return f"{x:.3f}"


def torque_text(t):
    return f"{5 * round(t / 5):.0f} in·lbf ({t / 12:.0f} ft·lbf)"


def main():
    parts = load(STEP)
    counts = {name: len(solids) for name, solids in parts.items()}
    named = {r[1] for r in ROWS if r[1]}
    missing = set(counts) - named
    assert not missing, f"parts in the CAD with no BOM row: {sorted(missing)}"
    absent = named - set(counts)
    assert not absent, f"BOM rows for parts not in the CAD: {sorted(absent)}"

    # Screws in the CAD: which part each threads into, and how much thread is in the hole. One screw can serve two
    # joints (3/8-16 x 1: housing to adapter, adapter to motor), so a joint is a screw and the part it passes through.
    joints = {}
    for row in fasteners(parts):
        name, through, _, circle, holes, placed, into, _, engaged, depth = row
        joints[(name, through)] = {"circle": circle, "holes": holes, "placed": placed, "into": into,
                                   "engaged": engaged, "depth": depth}
    # The motor is drawn as a block with no tapped holes, so its joint is worked out from the adapter flange below
    motor_joint = [k for k in joints if k[1] == "13 Motor Adapter"]
    assert len(motor_joint) == 1 and joints[motor_joint[0]]["placed"] == 4, "expected 4 motor screws in the adapter"
    motor_screw = motor_joint[0][0]
    del joints[motor_joint[0]]

    # Motor screws: through the adapter's motor flange into the motor face
    adapter = one(parts, "13 Motor Adapter")
    flange = [c for c in cylinders(adapter)
              if c["along_y"] and not on_axis(c) and abs(2 * c["r"] - 0.406) < 0.002
              and c["y0"] > sum(ybox(adapter)) / 2]
    flange_t = flange[0]["y1"] - flange[0]["y0"]
    pitch = 1 / THREADS["3/8-16"][1]
    usable = MOTOR_HOLE_DEPTH - TAP_CHAMFER_THREADS * pitch
    motor_iron = IRON_OF["14 Motor"]
    tried = []
    for length in SHCS_LENGTHS:
        engaged = length - flange_t
        s = screw("3/8-16", engaged, motor_iron)
        ok = s["strip"] >= s["breaking"] and engaged <= usable
        tried.append((length, engaged, s["strip"] / s["breaking"], engaged <= usable))
        if ok:
            motor_len = length
            break
    else:
        raise ValueError("no standard length fits the motor's tapped holes")
    drawn_len = float(motor_screw.rsplit(" x ", 1)[1])        # "Socket head cap screw 3/8-16 x 1"
    assert motor_len == drawn_len, f"the team drew {motor_screw}, but {motor_len} in is the length that passes"

    # Pressure loads at the design pressure
    gland = oring_gland(parts)
    cover_area = math.pi / 4 * gland["bore"] ** 2
    can_circle = joints[("Socket head cap screw 1/4-20 x 0.5", "11 Containment CAN")]["circle"]
    can_area = math.pi / 4 * can_circle ** 2           # no can seal drawn: the bolt circle bounds the sealed area

    table = []
    for (name, through), j in sorted(joints.items(), key=lambda kv: thread_size(kv[0][0])):
        size = thread_size(name)
        iron = IRON_OF[j["into"]]
        s = screw(size, j["engaged"], iron)
        load_each = None
        if through == "02 Front Cover":
            load_each = DESIGN_PSIG * cover_area / j["holes"]
        elif through == "11 Containment CAN":
            load_each = DESIGN_PSIG * can_area / j["holes"]
        table.append((name, size, through, j["into"], iron, j["engaged"], s, load_each, j["holes"]))
    ms = screw("3/8-16", motor_len - flange_t, motor_iron)
    table.append((motor_screw, "3/8-16", "13 Motor Adapter", "14 Motor", motor_iron, motor_len - flange_t, ms, None, 4))
    torque_of = {}
    for name, size, *_rest in table:
        torque_of.setdefault(size, _rest[4]["torque"])

    # Keys
    keys = {n: key_size(one(parts, n)) for n in ("15a Rotor Key", "15b Hub Key")}

    # Hub nut on the shaft's 3/8-24 end
    shaft = one(parts, "08 Shaft")
    end = max((c for c in cylinders(shaft) if on_axis(c)), key=lambda c: c["y1"])
    thread_len = end["y1"] - end["y0"]
    hub_end = ybox(one(parts, "10 Inner Magnet Hub"))[1]
    can = one(parts, "11 Containment CAN")
    can_inside = ybox(can)[1] - 0.040                  # the can's flat end, 0.040 thick (CAD check)
    nut_y, washer_y = ybox(one(parts, "Hex jam nut 3/8-24")), ybox(one(parts, "Type A flat washer 3/8 Narrow"))

    # ---------- output ----------
    print("## Bill of materials, R3-00 Mag pump assembly\n")
    print(f"From {STEP.name}: {len(counts)} distinct parts, {sum(counts.values())} in all; every one has a row.\n")
    print("| ITEM NO. | PART NUMBER | DESCRIPTION | QTY. |")
    print("|---|---|---|---|")
    for item, (pn, cad, desc, extra) in enumerate(ROWS, start=1):
        qty = extra if cad is None else counts[cad] + extra
        if cad in keys:
            w, h, length = keys[cad]
            desc = desc.format(key=f"{frac(w)} x {frac(h)} x {frac(length)}")
        if "{torque}" in desc:
            size = thread_size(cad)
            desc = desc.format(torque=torque_text(torque_of[size]), length=frac(motor_len))
        print(f"| {item} | {pn} | {desc} | {qty} |")

    print("\n### Rows not in the CAD\n")
    print("| Item | Part number | What |")
    print("|---|---|---|")
    for item, (pn, *_r) in enumerate(ROWS, start=1):
        if pn in NOT_IN_CAD:
            print(f"| {item} | {pn} | {NOT_IN_CAD[pn]} |")

    print("\n### Screw torques\n")
    print(f"ASTM A574: proof {PROOF_PSI:,} psi, tensile {TENSILE_PSI:,} psi. Preload {PRELOAD_SHARE} × proof load, "
          f"K = {K_NUT}. Design pressure {DESIGN_PSIG:.0f} psig.\n")
    print("| Screw | Through | Threads into | Iron's shear strength, psi | Thread engaged, in | Stress area, in² "
          "| Preload, lbf | Torque | Strip load / screw breaking load | Preload / pressure load per screw |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, size, through, into, iron, engaged, s, load_each, holes in table:
        sep = f"{s['preload'] / load_each:.1f} ({load_each:,.0f} lbf each)" if load_each else "No pressure load"
        print(f"| {name} | {through} | {into} ({iron}) | {IRON_SHEAR[iron]:,.0f} | {engaged:.3f} | {s['at']:.4f} "
              f"| {s['preload']:,.0f} | {torque_text(s['torque'])} | {s['strip']:,.0f} / {s['breaking']:,.0f} = "
              f"{s['strip'] / s['breaking']:.2f} | {sep} |")
    print(f"\nPressure areas: front cover sealed at the housing bore, Ø{gland['bore']:.3f} in "
          f"({cover_area:.2f} in²); can sealed inside its bolt circle, Ø{can_circle:.3f} in ({can_area:.2f} in²), "
          "an upper bound, since the can seal isn't drawn.\n")

    print("### Motor screw length\n")
    print(f"Adapter flange {flange_t:.3f} in thick; motor's holes drilled {MOTOR_HOLE_DEPTH} in, of which "
          f"{usable:.3f} in is full thread (less {TAP_CHAMFER_THREADS} threads of tap chamfer).\n")
    print("| Screw length, in | Thread in the motor, in | Strip load / screw breaking load | Within the full thread |")
    print("|---|---|---|---|")
    for length, engaged, ratio, fits in tried:
        print(f"| {frac(length)} | {engaged:.3f} | {ratio:.2f} | {'yes' if fits else 'no'} |")
    print(f"\nThe team drew 3/8-16 x {frac(drawn_len)}, and {frac(motor_len)} in is the shortest that passes: the same "
          "screw as the housing-to-adapter joint (R3-21).\n")

    print("### Keys, measured\n")
    print("| Key | Width, in | Height, in | Length, in |")
    print("|---|---|---|---|")
    for name, (w, h, length) in keys.items():
        print(f"| {name} | {w:.4f} | {h:.4f} | {length:.4f} |")

    print("\n### Hub nut on the shaft end\n")
    print(f"Shaft end Ø{2 * end['r']:.3f} in (3/8-24), threaded length {thread_len:.3f} in, from Y {end['y0']:.3f} "
          f"to {end['y1']:.3f}. Inner hub's end face at Y {hub_end:.3f}; inside of the can's end at Y "
          f"{can_inside:.3f}.\n")
    print("| Stack on the hub face | Height, in | Fits the thread | Thread left beyond the nut, in |")
    print("|---|---|---|---|")
    w_t, n_h = washer_y[1] - washer_y[0], nut_y[1] - nut_y[0]
    assert abs(washer_y[0] - hub_end) < 1e-4 and abs(nut_y[0] - washer_y[1]) < 1e-4, "nut and washer not stacked"
    print(f"| As drawn: washer {w_t:.3f} + jam nut {n_h:.3f} | {w_t + n_h:.3f} | "
          f"{'yes' if nut_y[1] <= end['y1'] else 'no'} | {end['y1'] - nut_y[1]:+.3f} |")
    for label, nut in (("SAE washer + jam nut, largest", JAM_NUT_H), ("SAE washer + full hex nut, largest", FULL_NUT_H)):
        stack = SAE_WASHER_T + nut
        top = hub_end + stack
        print(f"| {label} | {stack:.3f} | {'yes' if top <= end['y1'] else 'no'} | {end['y1'] - top:+.3f} |")
    print(f"\nRoom from the shaft end to the can's end: {can_inside - end['y1']:.3f} in.")


if __name__ == "__main__":
    main()
