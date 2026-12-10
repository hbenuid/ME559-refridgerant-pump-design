"""Material comparison document (PDF) for the final deliverables' Supporting Documentation folder.

Builds docs/material-comparison.pdf from the Granta screens recorded in docs/materials.md and the material decisions
D37-D44 and D47 in docs/decisions.md: for each part we make, the candidates compared, their Granta data, the chart
that decides, and why the chosen material won. Bought parts get the maker's material and what we specify.

The values are Granta EduPack 2026 R1 (Level 3) datasheet values as recorded in docs/materials.md; the charts are the
screenshots in docs/figures/granta/, cropped to the chart. Edit the text here, not the PDF, and rerun.

    uv run calcs/material_comparison.py
"""
import io
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "material-comparison.pdf"
FIGS = ROOT / "docs" / "figures" / "granta"
DATE = "2026-12-10"
CROP = (420, 188, 1278, 946)      # the plot area of a 1280 x 970 Granta window screenshot, below its toolbar

FONTS = Path("/System/Library/Fonts/Supplemental")
pdfmetrics.registerFont(TTFont("Arial", str(FONTS / "Arial.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONTS / "Arial Bold.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Italic", str(FONTS / "Arial Italic.ttf")))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic",
                              boldItalic="Arial-Bold")

INK = colors.HexColor("#1f2933")
ACCENT = colors.HexColor("#1d4e89")
RULE = colors.HexColor("#c9d1da")
CHOSEN = colors.HexColor("#e3eefb")
HEAD = colors.HexColor("#eef1f4")

BODY = ParagraphStyle("body", fontName="Arial", fontSize=9.5, leading=12.5, textColor=INK, spaceAfter=5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=7.8, leading=9.6, spaceAfter=0)
SMALL_B = ParagraphStyle("smallb", parent=SMALL, fontName="Arial-Bold")
CAPTION = ParagraphStyle("caption", parent=BODY, fontName="Arial-Italic", fontSize=8.2, leading=10.5,
                         textColor=colors.HexColor("#52606d"), spaceAfter=8)
H1 = ParagraphStyle("h1", parent=BODY, fontName="Arial-Bold", fontSize=14, leading=17, textColor=ACCENT,
                    spaceBefore=10, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Arial-Bold", fontSize=10.5, leading=13, textColor=INK,
                    spaceBefore=6, spaceAfter=3, keepWithNext=1)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Arial-Bold", fontSize=22, leading=26, textColor=ACCENT,
                       alignment=TA_LEFT, spaceAfter=4)
SUB = ParagraphStyle("sub", parent=BODY, fontSize=11.5, leading=15, textColor=INK, spaceAfter=2)

WIDTH = letter[0] - 1.4 * inch


def p(text, style=BODY):
    return Paragraph(text, style)


def bullets(items):
    return ListFlowable([ListItem(p(t), leftIndent=12, value="•") for t in items], bulletType="bullet",
                        start="•", leftIndent=12, bulletFontName="Arial", bulletFontSize=9)


def table(rows, widths, chosen=(), head=True):
    """rows: lists of strings; the first is the header. chosen: indices of rows to shade as the chosen material."""
    cells = [[p(c, SMALL_B if (head and i == 0) else SMALL) for c in row] for i, row in enumerate(rows)]
    t = Table(cells, colWidths=[w * WIDTH for w in widths], repeatRows=1 if head else 0)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
    ]
    if head:
        style.append(("BACKGROUND", (0, 0), (-1, 0), HEAD))
    for r in chosen:
        style.append(("BACKGROUND", (0, r), (-1, r), CHOSEN))
    t.setStyle(TableStyle(style))
    return t


def figure(name, caption, width=0.62):
    img = PILImage.open(FIGS / name).crop(CROP)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    w = width * WIDTH
    h = w * img.size[1] / img.size[0]
    return KeepTogether([Image(buf, width=w, height=h), Spacer(1, 3), p(caption, CAPTION)])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(colors.HexColor("#52606d"))
    canvas.drawString(0.7 * inch, 0.45 * inch, f"ME559 Team R3  ·  Material comparison  ·  Initial release {DATE}")
    canvas.drawRightString(letter[0] - 0.7 * inch, 0.45 * inch, f"Page {doc.page}")
    canvas.setStrokeColor(RULE)
    canvas.line(0.7 * inch, 0.6 * inch, letter[0] - 0.7 * inch, 0.6 * inch)
    canvas.restoreState()


# ---------- content ----------

def summary():
    s = [
        p("Material Comparison", TITLE),
        p("Sealless rotary vane pump for liquid R-134a, magnetic-coupling drive", SUB),
        p(f"ME559 Team R3  ·  Supporting documentation  ·  Initial release, {DATE}", SUB),
        Spacer(1, 10),
        p("This document compares the candidate materials for each part we make and says why each one was chosen. "
          "Every made part was screened in <b>Granta EduPack 2026 R1</b> (Level 3 database, 4,392 materials). Bought "
          "parts take their maker's material; what we specify for them is in Section 10. All values are Granta "
          "datasheet values; a * marks a value Granta estimates. Prices are Granta's raw-material price per unit "
          "volume, which is the fair way to compare materials for parts whose size is fixed."),
        p("1. The choices", H1),
    ]
    rows = [
        ["Part", "Chosen material", "Compared against", "Why it won"],
        ["Cam ring (R3-04)", "Gray iron ASTM A48 Class 40, continuous-cast bar (Dura-Bar G2 or equal); bore honed",
         "Gray iron Class 45; AISI 4140; Ni-Resist",
         "Cheapest material that passes every stack limit. 2–9× harder than the carbon vanes, so the cheap vane "
         "wears, not the ring. Expands like the steel rotor and shaft."],
        ["End plates (R3-03, R3-05)", "Gray iron ASTM A48 Class 40, continuous-cast bar; sealing faces lapped",
         "Sand-cast gray iron; ductile iron bar; bearing bronze",
         "Same as the ring. Loads are mostly compressive. Bar has no porosity at the lapped face that seals the "
         "main leak path; graphite helps it slide against the nitrided rotor."],
        ["Rotor (R3-06)", "AISI 4140, quenched and tempered, gas nitrided to AMS 2759/6",
         "Gray iron; 40CrMoV13-9 nitriding steel",
         "About 3× gray iron's fatigue strength for the 10<super>10</super> slot bending cycles. Expands like the "
         "iron stack. The common US nitriding steel."],
        ["Vanes (R3-07)", "Antimony-impregnated carbon-graphite",
         "Resin-impregnated carbon; carbon/resin; PEEK wear grade; M2 tool steel",
         "Light, so a low tip force. The strongest and hardest carbon. Runs without oil, and is softer than the "
         "ring, so it is the replaceable wear part."],
        ["Shaft (R3-08)", "17-4PH stainless (UNS S17400), H1025; HVOF WC-Co coating on the journals",
         "AISI 4140; AISI 416",
         "Strongest and toughest of the three, and does not rust if moisture gets in. A dear material on a small "
         "part."],
        ["Bushings (R3-09)", "Antimony-impregnated carbon-graphite, the vanes' material",
         "Resin-impregnated carbon; sintered silicon carbide; bronze C93200",
         "Self-lubricating in a liquid thinner than water, and several times tougher than silicon carbide. One material "
         "and one supplier with the vanes."],
        ["Housing (R3-01) and front cover (R3-02)", "Ductile iron ASTM A536 60-40-18, green-sand cast",
         "Gray iron; cast aluminium; cast steels",
         "Same price as gray iron with about 1.7× the yield strength and 2× the toughness. A crack leaks before it "
         "bursts; gray iron's doesn't."],
        ["Motor adapter (R3-13)", "Gray iron ASTM A48 Class 30, green-sand cast", "Aluminium A356.0-T6; ductile iron",
         "A stiffness part: about 1.5× stiffer than aluminium at a third of the price per volume, and expands like "
         "the housing it bolts to."],
    ]
    s.append(table(rows, [0.15, 0.25, 0.2, 0.4]))
    return s


def requirements():
    return [
        p("2. What every material must meet", H1),
        bullets([
            "<b>Liquid R-134a</b>, and POE oil if oil is added: no swelling, extraction or attack. Dry R-134a is clean "
            "and not corrosive to common metals, so corrosion resistance does not force stainless steel.",
            "<b>−20 °F to 150 °F</b>, including toughness at −20 °F.",
            "<b>Wear in a liquid thinner than water</b>, under boundary lubrication: vanes, ring, end plates and "
            "bushings.",
            "<b>Matched expansion</b> in the pumping stack (ring, rotor, end plates, shaft). Each 1 µstrain/°F of "
            "mismatch moves the 3.1 in rotor diameter about 0.0005 in over the 170 °F range, against running gaps "
            "of about 0.0006 in.",
            "<b>About 10<super>10</super> load cycles</b> in 50,000 h at 3,600 RPM, so cyclically loaded parts need a "
            "material with an endurance limit.",
            "<b>7,000 pumps a year</b>, so cost per part matters, and common grades that any shop can buy.",
        ]),
        p("3. Method", H1),
        p("Ashby's method, as built into Granta EduPack. For each group of parts the requirements became numeric "
          "<b>Limit</b> stages, and every Limit was set to pass a material only if its <b>whole</b> property range "
          "meets the limit (Granta's default passes a material if any part of its range does). No families were "
          "picked by hand. The survivors were ranked on property charts, and the finalists' datasheets were read. "
          "What Granta does not hold, such as compatibility with R-134a and wear in it, was judged by hand on the "
          "shortlist and checked against what real refrigerant pumps and compressors use (Section 12)."),
        table([
            ["Group", "Parts", "Granta project", "Ranked on"],
            ["A. Pumping stack", "Cam ring, end plates, rotor", "pump-stack",
             "Fatigue strength vs. price; hardness vs. price"],
            ["B. Vanes", "Vanes", "pump-vanes", "Fatigue strength vs. density"],
            ["C. Housing", "Housing, front cover, motor adapter", "pump-housing",
             "Yield strength vs. price (wall cost); toughness vs. yield (leak before break); stiffness vs. price"],
            ["D. Shaft", "Shaft", "pump-shaft", "Fatigue strength vs. price"],
            ["E. Bushings", "Bushings", "pump-bushings", "Hardness vs. expansion"],
        ], [0.18, 0.27, 0.15, 0.4]),
    ]


def stack():
    return [
        p("4. Pumping stack: cam ring, end plates and rotor", H1),
        p("These parts hold the running clearances that set leakage, so they are chosen together. The screen "
          "(project pump-stack):"),
        table([
            ["Stage", "Type", "Setting", "Pass"],
            ["1", "Limit", "Service temperature covers −20 °F to 150 °F", "2,866 of 4,392"],
            ["2", "Limit", "Price ≤ 1,500 USD/ft³; expansion ≤ 7.6 µstrain/°F (the steel shaft, about 6.5, runs "
             "through the rotor)", "458"],
            ["4", "Limit", "Fracture toughness ≥ 10 ksi·in<super>0.5</super> (removes ceramics, glasses and "
             "carbon)", "316"],
            ["5", "Limit", "Hardness ≥ 100 HV, a floor for any sliding surface", "305"],
            ["6", "Chart", "Fatigue strength at 10<super>7</super> cycles vs. price per volume", "—"],
            ["7", "Chart", "Hardness vs. price per volume, for the ring's vane track", "—"],
        ], [0.08, 0.1, 0.64, 0.18]),
        Spacer(1, 6),
        figure("stack-stage6-fatigue-vs-price.png",
               "Stage 6: fatigue strength vs. price per unit volume for the 305 survivors. Gray iron (GJL 250 = "
               "A48 Class 40, GJL 300 = Class 45) sits in the cheap corner; AISI 4140 buys about three times the "
               "fatigue strength for three to four times the price."),
        figure("stack-stage7-hardness-vs-price.png",
               "Stage 7: hardness vs. price per unit volume. The vane carbon (grey, it fails the stack's toughness "
               "limit) is far softer than the gray iron track, so the vanes wear and the ring does not."),
        p("Datasheet values", H2),
        table([
            ["Granta record", "Stands in for", "Strength (ksi)", "Hardness (HV)", "Fatigue at 10<super>7</super> "
             "(ksi)", "Toughness (ksi·in<super>0.5</super>)", "Expansion (µstrain/°F)", "Price (USD/ft³)",
             "Machining (sfm)"],
            ["Gray iron EN GJL 250 (UNS F12801)", "A48 Class 40: ring, end plates", "36.3–43.5 tensile", "152–285",
             "10.4–19.6", "14.6–18.2 *", "6.11–7.22", "75–86.9 *", "83"],
            ["Gray iron EN GJL 300 (UNS F13101)", "A48 Class 45", "43.5–58 tensile", "171–285", "12.3–22.9", "—",
             "—", "110–126 *", "90"],
            ["AISI 4140, oil quenched, tempered at 650 °C", "Rotor", "86.3–104 yield", "210–260", "47.3–55 *",
             "45.5–72.8 *", "6.39–7.5", "241–368 *", "70"],
            ["40CrMoV13-9, quenched and tempered", "EN nitriding steel", "109–117 yield", "270–303 *", "76.9",
             "19.1–142 *", "6.17–7.22", "297–428 *", "49.9"],
            ["Metal-impregnated carbon", "The vanes (for comparison)", "1.74–5.22 * tensile", "30–90", "2.44–2.85 *",
             "—", "1.11–2.78", "940–2,110 *", "—"],
        ], [0.16, 0.13, 0.1, 0.1, 0.09, 0.1, 0.1, 0.12, 0.1], chosen=(1, 3)),
        Spacer(1, 6),
        p("Why", H2),
        bullets([
            "<b>Cam ring and end plates: gray iron A48 Class 40 bar.</b> It is the cheapest material that passes "
            "every stack limit, by a factor of 2–4. Its track is 2–9× harder than the carbon vanes (152–285 against "
            "30–90 HV), so the vane is the part that wears, and the vane is the cheap, replaceable one. Granta rates "
            "its galling resistance Excellent: the graphite flakes help under boundary lubrication. Continuous-cast "
            "bar has no casting porosity at the honed bore or the lapped sealing faces, and one bar stock makes all "
            "three parts.",
            "<b>Not Class 45</b>: about 40% more per volume for strength the mostly compressive ring and plates do "
            "not need.",
            "<b>Rotor: 4140, nitrided.</b> Each vane slot is bent once per revolution, about 10<super>10</super> "
            "times in its life. 4140 has about three times gray iron's fatigue strength (47–55 against 10–20 ksi) and "
            "expands like the iron ring and plates (6.39–7.5 against 6.11–7.22 µstrain/°F), so the 0.0006 in side "
            "gap holds from −20 °F to 150 °F. Its galling resistance is only Acceptable, so it is gas nitrided for a "
            "hard, galling-resistant face against the iron plates and the vanes. The 650 °C temper is above the "
            "nitriding temperature, so the core keeps its strength.",
            "<b>Not 40CrMoV13-9</b>: stronger, but about 20% dearer, about 30% slower to machine, and a European "
            "grade not stocked like 4140 in the US.",
        ]),
    ]


def vanes():
    return [
        p("5. Vanes", H1),
        p("The vanes slide in the rotor slots and seal at their tips against the ring. Centrifugal force presses "
          "them out, so a lighter vane presses less and wears less. The screen (project pump-vanes) keeps the "
          "temperature limit, raises the price cap to 10,000 USD/ft³ (the vanes are small), drops the toughness and "
          "expansion limits, and ranks on <b>fatigue strength vs. density</b>."),
        figure("vanes-stage3-fatigue-vs-density.png",
               "Vane screen, Stage 3: fatigue strength vs. density. The three Granta carbons, M2 tool steel and the "
               "PEEK wear grade are labelled (the PEEK grade has no service-temperature rating in Granta, so it "
               "fails Stage 1 and shows grey)."),
        table([
            ["Granta record", "Density (lb/in³)", "Fatigue at 10<super>7</super> (ksi)", "Flexural strength (ksi)",
             "Hardness (HV)", "Price (USD/ft³)", "Max. service temp. (°F)", "Expansion (µstrain/°F)"],
            ["Metal-impregnated carbon", "0.0723–0.108", "2.44–2.85 *", "10.2–14.5", "30–90", "940–2,110 *",
             "171–266 *", "1.11–2.78"],
            ["Resin-impregnated carbon", "0.0614–0.0723", "2.03–2.37 *", "5.08–11.6", "36–75", "799–1,410 *",
             "230–428 *", "0.722–2.78"],
            ["Carbon/resin (carbon-fibre filled)", "0.0658–0.0679", "1.88–2.19 *", "7.61–8.34", "45.6–50.4",
             "855–1,330 *", "230–428 *", "2.51–2.72"],
            ["PEEK-modified, 25–35% carbon, wear grade", "0.0524–0.0535", "7.69–8.5 *", "30.5–31", "33–35 *",
             "3,060–3,260 *", "No data", "5.49–5.61"],
            ["Tool steel AISI M2", "0.292–0.298", "86.9–103 *", "289–343 *", "700–840", "1,930–2,210 *",
             "986–1,080 *", "5.56–5.78 *"],
        ], [0.22, 0.11, 0.1, 0.11, 0.1, 0.12, 0.12, 0.12], chosen=(1,)),
        Spacer(1, 6),
        p("Why antimony-impregnated carbon-graphite", H2),
        bullets([
            "<b>Light.</b> The carbons weigh 0.06–0.11 lb/in³ against 0.29 for M2 steel, so a carbon vane presses on "
            "the ring several times less hard for the same size. Our vane-pocket model shows the light vanes cut tip "
            "friction about threefold.",
            "<b>The strongest and hardest carbon.</b> Metal-impregnated carbon has the highest fatigue strength, "
            "flexural strength and hardness of the three carbons. Vanes are brittle and take bending where they leave "
            "the slot, so strength is what to rank carbons on. Antimony is the usual impregnating metal for carbon in "
            "liquid service; the grade comes from the carbon supplier.",
            "<b>Better against oil.</b> Granta rates its organic-solvent resistance Excellent, against Acceptable for "
            "the resin grades, which matters if POE oil is added.",
            "<b>Softer than the ring</b> (30–90 against 152–285 HV), so the vane, not the ring, is the wear part.",
            "<b>Not the PEEK wear grade</b>: lighter and stronger, but dearer per volume and with no "
            "service-temperature rating in Granta. <b>Not M2 steel</b>: by far the strongest, but the heaviest, and "
            "it needs oil and a hardened ring.",
            "<b>Still to check:</b> the supplier's grade and PV rating, the bending stress where the vane leaves the "
            "slot (carbon's fatigue strength is only about 2–3 ksi), and wear in liquid R-134a. Granta marks carbon "
            "not recyclable; the vanes are a small, replaceable part.",
        ]),
    ]


def housing():
    return [
        p("6. Housing and front cover", H1),
        p("The housing and front cover are the pressure boundary, designed for 300 psig (a pump standing idle at "
          "150 °F). They are the largest parts, sand cast. The screen (project pump-housing):"),
        table([
            ["Stage", "Type", "Setting", "Pass"],
            ["1", "Limit", "Service temperature covers −20 °F to 150 °F", "2,866 of 4,392"],
            ["2", "Limit", "Price ≤ 1,500 USD/ft³", "1,724"],
            ["3", "Limit", "Fracture toughness ≥ 10 ksi·in<super>0.5</super>", "793"],
            ["4", "Limit", "Metal casting rated Acceptable or Excellent", "129 (lead and magnesium then struck by "
             "hand: 96)"],
            ["5", "Chart", "Yield strength vs. price per volume, with a slope-1 <b>wall-cost</b> line", "3 above "
             "the line"],
            ["6", "Chart", "Fracture toughness vs. yield strength, with a slope-0.5 <b>leak-before-break</b> line",
             "41 above the line"],
        ], [0.08, 0.1, 0.6, 0.22]),
        Spacer(1, 6),
        p("For a wall sized by pressure, wall thickness t = pR/σ<sub>y</sub>, so the material cost of the wall scales "
          "with price per volume ÷ yield strength: a line of slope 1 on Stage 5. A crack leaks before it bursts the "
          "wall when K<sub>IC</sub>²/σ<sub>y</sub> is high: a line of slope 0.5 on Stage 6. Both lines "
          "go through the low-temperature ductile iron EN GJS 350-22-LT."),
        figure("housing-stage5-wall-cost-line.png",
               "Housing Stage 5: yield strength vs. price per unit volume, with the wall-cost line through ductile "
               "iron. Only three cast steels lie above it; gray iron, cast aluminium and every other castable metal "
               "fall below."),
        figure("housing-stage6-leak-before-break-line.png",
               "Housing Stage 6: fracture toughness vs. yield strength, with the leak-before-break line through "
               "ductile iron. Gray iron falls below it (a crack bursts rather than leaks); what lies clearly above is "
               "cast steel, which costs more, or metal too weak to use."),
        table([
            ["Granta record", "Yield strength (ksi)", "Toughness (ksi·in<super>0.5</super>)", "Expansion "
             "(µstrain/°F)", "Price (USD/ft³)", "Result"],
            ["Ductile iron EN GJS 350-22-LT (reference for A536 60-40-18)", "31.2–37.6", "30–49.1", "5.56–6.94",
             "74.2–85.8 *", "On both lines: the best castable metal short of cast steel"],
            ["Gray iron EN GJL 200", "18.9–20.7", "—", "6.11–7.22", "75.9–88.3 *",
             "Same price, about half the yield strength; fails leak-before-break"],
            ["Aluminium A390.0, permanent mould cast", "28.9–29", "—", "about 12", "229–253 *",
             "About 3× the price; expands twice as much as the iron cartridge inside it"],
            ["Martensitic stainless CA-15, cast, tempered at 315 °C", "about 150", "—", "—", "about 400",
             "Above both lines, but dearer to buy, pour and heat-treat"],
        ], [0.26, 0.11, 0.12, 0.11, 0.11, 0.29], chosen=(1,)),
        Spacer(1, 6),
        p("Why ductile iron ASTM A536 60-40-18", H2),
        bullets([
            "<b>Ductile iron costs the same as gray iron</b> per volume, with about 1.7× the yield strength and twice "
            "the toughness. It is beaten on wall cost only by cast steels, which cost more to pour and heat-treat. If "
            "the wall is set by the thinnest section a foundry can pour, rather than by pressure, the cheapest metal "
            "per volume wins, and that is still iron.",
            "<b>Leak before break.</b> A crack in ductile iron is likely to weep and be found; in gray iron it is more "
            "likely to burst. That is the main reason for ductile iron in the pressure shell.",
            "<b>Grade 60-40-18</b> is the common US ductile iron, the ferritic grade with the most elongation (60 ksi "
            "tensile, 40 ksi yield, 18% elongation minimum), above the LT grade's values at the same price. Granta "
            "has no A536 record; its closest are EN GJS 400-18 and 350-22-LT.",
            "<b>What it gives up:</b> A536 has no impact test, so toughness at −20 °F is not certified, and Granta's "
            "temperature data fails every ordinary ductile grade at −20 °F. Whether to order the castings with a "
            "Charpy test at −20 °F is an open question for the team (Q40).",
            "<b>Not aluminium</b>: about three times the price per volume, no true endurance limit, and it expands "
            "about twice as much as the iron cartridge it holds.",
        ]),
    ]


def adapter():
    return [
        p("7. Motor adapter", H1),
        p("The adapter bolts the NEMA 56C motor face to the housing and surrounds the outer magnet hub. It carries no "
          "pressure; it has to hold the motor's pilot in line with the pump (position within Ø0.004 in, faces "
          "parallel within 0.002 in). So it is ranked on <b>stiffness vs. price</b>, on the 129 castable metals of "
          "the housing screen."),
        figure("housing-stage7-stiffness-vs-price-adapter.png",
               "Housing Stage 7: Young's modulus vs. price per unit volume. Gray iron GJL 200 (A48 Class 30), "
               "aluminium A356.0-T6 and ductile iron GJS 400-18-LT (grey: fails Stage 1) are labelled."),
        table([
            ["Granta record", "Young's modulus (10<super>6</super> psi)", "Yield strength (ksi)",
             "Expansion (µstrain/°F)", "Damping (loss coefficient)", "Magnetic", "Machining (sfm)",
             "Price (USD/ft³)"],
            ["Gray iron EN GJL 200 (UNS F12101, A48 Class 30)", "14.9–17.4", "18.9–20.7", "6.11–7.22",
             "0.01–0.035", "Yes", "120", "75.9–88.3 *"],
            ["Aluminium A356.0, sand cast, T6", "10.4–10.8", "28.5–31", "11.5–12.4", "0.0258–0.0294 *", "No", "320",
             "207–236 *"],
        ], [0.25, 0.11, 0.1, 0.11, 0.12, 0.09, 0.1, 0.12], chosen=(1,)),
        Spacer(1, 6),
        p("Why gray iron A48 Class 30", H2),
        bullets([
            "<b>Stiffer and cheaper.</b> About 1.5× the stiffness of A356-T6 at about a third of the price per "
            "volume, so for the same shape it holds the motor in line better.",
            "<b>It expands like the housing it bolts to</b> (6.11–7.22 against 11.5–12.4 µstrain/°F for aluminium), "
            "so the pilot fit and the bolted face do not change with temperature.",
            "<b>The common material for cast motor brackets</b>, and easy to machine.",
            "<b>What it gives up:</b> it is brittle, which does not matter for a part with no pressure and low "
            "stress; it is about three times heavier than aluminium; and it is magnetic, so any drag on the outer "
            "magnet hub spinning inside it is to confirm with the coupling maker.",
            "<b>Not ductile iron</b>: one material with the housing, but its toughness is not needed here.",
        ]),
    ]


def shaft_and_bushings():
    return [
        p("8. Shaft", H1),
        p("The shaft carries the coupling torque and is bent once per revolution by the single-lobe side load, "
          "about 10<super>10</super> times. The screen (project pump-shaft) repeats the stack's temperature, "
          "expansion and toughness limits with a price cap of 2,000 USD/ft³ (a small part), then ranks on fatigue "
          "strength vs. price: 370 of 4,392 pass."),
        figure("shaft-stage4-fatigue-vs-price.png",
               "Shaft Stage 4: fatigue strength vs. price per unit volume, with 17-4PH H1025, AISI 416 and AISI 4140 "
               "labelled.", width=0.56),
        table([
            ["Granta record", "Yield strength (ksi)", "Hardness", "Fatigue at 10<super>7</super> (ksi)",
             "Toughness (ksi·in<super>0.5</super>)", "Fresh water", "Expansion (µstrain/°F)", "Price (USD/ft³)",
             "Machining (sfm)"],
            ["17-4PH stainless, H1025 (UNS S17400)", "145–160", "36–41 HRC", "52.8–78.6 *", "106–129", "Excellent",
             "6.94–7.3", "1,460–1,650 *", "44"],
            ["AISI 416 stainless, annealed", "39.9–54.4", "165–192 HV", "37.3–43.5 *", "77.8–93.7 *", "Acceptable",
             "5–6.11", "351–513 *", "130"],
            ["AISI 4140, tempered at 650 °C", "86.3–104", "210–260 HV", "47.3–55 *", "45.5–72.8 *", "not read",
             "6.39–7.5", "241–368 *", "70"],
        ], [0.2, 0.09, 0.1, 0.1, 0.1, 0.1, 0.1, 0.11, 0.1], chosen=(1,)),
        Spacer(1, 6),
        bullets([
            "<b>17-4PH H1025 is the strongest and toughest</b> of the three: about three times 416's yield strength, "
            "the highest fatigue strength, and toughness over 100 ksi·in<super>0.5</super>. The team's Goodman check "
            "gives a factor of 4.7.",
            "<b>It does not rust</b> if moisture gets into the refrigerant (Excellent in fresh water), under the "
            "bushings or the magnet hub. 4140 is close in fatigue strength at a quarter of the price, but would need "
            "a coating against moisture.",
            "<b>Its price hardly matters</b>: about four times 4140's per volume, but the shaft is 0.625 in at the "
            "bushings, so its material cost per pump stays small.",
            "<b>Not in Granta:</b> the HVOF tungsten carbide-cobalt coating on the journals, which gives the hard "
            "running surface the carbon bushings need.",
        ]),
        p("9. Bushings", H1),
        p("Two flanged sleeves pressed into the end plates, running on the shaft's coated journals in liquid R-134a. "
          "Ranked on <b>hardness vs. expansion</b>: a sleeve needs a hard, wear-resistant bore, and its running "
          "clearance on the steel shaft changes with the difference in expansion."),
        figure("bushings-stage2-hardness-vs-expansion.png",
               "Bushing Stage 2: hardness vs. expansion, with the bearing candidates and the 17-4PH shaft labelled. "
               "Bronze C93200 lacks hardness data in Granta and is not plotted.", width=0.56),
        table([
            ["Granta record", "Hardness (HV)", "Expansion (µstrain/°F)", "Flexural strength (ksi)",
             "Toughness (ksi·in<super>0.5</super>)", "Max. service temp. (°F)", "Price (USD/ft³)"],
            ["Metal-impregnated carbon", "30–90", "1.11–2.78", "10.2–14.5", "10.9–13.7 *", "171–266 *",
             "940–2,110 *"],
            ["Resin-impregnated carbon", "36–75", "0.722–2.78", "5.08–11.6", "—", "230–428 *", "799–1,410 *"],
            ["Silicon carbide, sintered", "2,380–2,630", "1.5–1.56", "53–58.5", "1.91–2.28", "2,670–2,800",
             "1,230–1,880 *"],
            ["Bronze C93200, sand cast", "no data", "9.78", "—", "—", "no data", "2,670–2,830 *"],
        ], [0.24, 0.11, 0.13, 0.13, 0.13, 0.13, 0.13], chosen=(1,)),
        Spacer(1, 6),
        bullets([
            "<b>Self-lubricating and forgiving.</b> Carbon runs under boundary lubrication and tolerates brief dry "
            "running, which a liquid thinner than water often gives.",
            "<b>Tougher than silicon carbide</b> (10.9–13.7 against 1.91–2.28 ksi·in<super>0.5</super>). SiC is about "
            "30 times harder and common in mag-drive pumps, but it cracks if knocked or pressed in unevenly and needs "
            "a hard sleeve on the shaft and liquid always present.",
            "<b>One material and one supplier with the vanes.</b>",
            "<b>Not bronze</b>: it expands more than the shaft, wants oil, and Granta lacks the data to rank it.",
            "<b>Still to check:</b> the supplier's PV rating against our estimate of about 80,000–85,000 psi·ft/min, "
            "and the running clearance at −20 °F and 150 °F.",
        ]),
    ]


def bought():
    return [
        p("10. Bought parts", H1),
        p("The maker sets these materials, so Granta is not used to choose them. What we specify when ordering: "
          "every part that sits in liquid R-134a must suit R-134a and POE oil; the containment can is rated for "
          "300 psig."),
        table([
            ["Item", "Part", "Material", "What we specify"],
            ["10, 11, 12", "Magnetic coupling: inner hub, containment can, outer hub (KTR MINEX-S SA 60/8 or equal)",
             "Maker's: inner rotor 1.4571 stainless (a titanium-stabilised 316) with Sm<sub>2</sub>Co<sub>17</sub> "
             "magnets; can 1.4571; outer rotor S355J2G3 steel with Sm<sub>2</sub>Co<sub>17</sub> magnets",
             "Can rated for 300 psig at 150 °F; magnets encapsulated where they sit in R-134a"],
            ["14", "Motor, WEG 00236ET3E56C-S", "Maker's", "Runs in air outside the housing, so no refrigerant-rated "
             "insulation"],
            ["19, 23", "O-rings", "HNBR or EPDM, to confirm with the O-ring supplier (Q37)",
             "Not FKM (Viton), commonly listed as not recommended for R-134a"],
            ["20, 21, 22", "Socket head cap screws", "Alloy steel ASTM A574, black oxide", "Outside the liquid; torques "
             "on the assembly drawing"],
            ["17, 18", "Dowel pins", "Hardened and ground alloy steel, ASME B18.8.2", "—"],
            ["15, 16", "Keys", "Key stock, material open (cold-drawn 1018 or 316 stainless)", "Sits in R-134a"],
            ["26", "Assembly oil", "POE refrigeration oil, ISO VG 32", "Thin coat at assembly only"],
        ], [0.1, 0.27, 0.35, 0.28]),
        p("11. Ruled out", H1),
        table([
            ["Material", "Where", "Why"],
            ["Aluminium", "Ring, rotor, end plates", "Expands about twice as much as the steel shaft (about 12 against "
             "6.5 µstrain/°F), opening clearances by about 0.003 in over the range. No true endurance limit."],
            ["Austenitic stainless", "Ring, rotor, end plates", "Expands about 9–10 µstrain/°F, too far from the "
             "steel shaft."],
            ["Ceramics and glasses", "All structural parts", "Too brittle: toughness below about 5 "
             "ksi·in<super>0.5</super>."],
            ["Ni-Resist", "Stack", "Costs more than most steels and has less fatigue strength."],
            ["Cast lead and magnesium", "Housing", "Lead is weak and toxic; magnesium corrodes and is kept away from "
             "halogenated refrigerants."],
        ], [0.2, 0.2, 0.6]),
        p("12. Check against real refrigerant machinery", H1),
        table([
            ["Part", "Liquid refrigerant pumps", "Rotary vane refrigerant compressors", "Our choice"],
            ["Ring / cylinder", "— (mostly centrifugal)", "Cast iron cylinder", "Gray iron (matches)"],
            ["End plates", "—", "Cast iron, matched to the rotor", "Gray iron (matches)"],
            ["Rotor", "Cast iron impeller", "Cast iron or steel rotor", "Nitrided 4140 steel (matches)"],
            ["Vanes", "—", "Tool steel (nitrided or coated), nodular iron", "Carbon-graphite, as in water vane pumps "
             "(e.g. Procon) that run without oil"],
            ["Casing", "Ductile iron (low-temperature grades) or cast steel", "Cast iron or aluminium",
             "Ductile iron (matches)"],
            ["Shaft", "304 stainless", "Hardened steel", "17-4PH stainless (matches)"],
        ], [0.15, 0.27, 0.28, 0.3]),
        Spacer(1, 8),
        p("Values are from the Granta EduPack 2026 R1 Level 3 datasheets, read between 2026-11-05 and 2026-12-03; a "
          "* marks a Granta estimate. Chart readings taken by hovering are about ±20%. The full record, with every "
          "stage setting, pass count and the decisions, is in the team repository (docs/materials.md and "
          "docs/decisions.md, D37–D44).", CAPTION),
    ]


def main():
    doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.8 * inch, title="Material comparison",
                            author="ME559 Team R3", subject="Sealless rotary vane pump for liquid R-134a")
    story = summary() + requirements() + stack() + vanes() + housing() + adapter() + shaft_and_bushings() + bought()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
