"""A short Excel table of the tolerance stacks S1-S8, for the report and slides.

Reads the team's workbook (notes/tolerance-analysis-2026-11-30.xlsx) through calcs/tolerance_stacks.py, works each
stack out there (worst case, RSS, Monte Carlo), and writes docs/tolerance-stacks.xlsx: one sheet, a summary row per
stack on top, then one small block per stack listing each contributor, its drawing callout, how it acts on the gap
and its worst-case share. The team's stacks as written; where the locked CAD differs is in docs/manufacturing.md.

Values only, no formulas, so the table pastes cleanly into a report or slide. Run this script again after the team's
workbook changes.

    uv run calcs/tolerance_sheet.py [workbook.xlsx] [out.xlsx]
"""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from tolerance_stacks import N, WORKBOOK, read, solve

OUT = Path(__file__).resolve().parent.parent / "docs" / "tolerance-stacks.xlsx"

FONT = "Arial"
PLAIN = Font(name=FONT, size=10)
BOLD = Font(name=FONT, size=10, bold=True)
TITLE = Font(name=FONT, size=12, bold=True)
NOTE = Font(name=FONT, size=9, italic=True, color="555555")
HEAD_FILL = PatternFill("solid", start_color="D9D9D9")
THIN = Side(style="thin", color="BFBFBF")
GRID = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
TOP_LEFT = Alignment(vertical="top", wrap_text=True)


def num(x, places=None):
    """Inches to the nearest 0.00001 below 0.01 in, else 0.0001, without trailing zeros."""
    places = places or (5 if abs(x) < 0.01 else 4)
    return f"{x:.{places}f}".rstrip("0").rstrip(".")


def span(lo, hi):
    return f"{num(lo)} – {num(hi)}"


def short(text):
    """A title without its bracketed gloss."""
    return text.split(" (")[0]


def callout(text):
    """The team's callout without its change-log notes."""
    text = str(text or "")
    for tag in ("CHANGE: ", "NEW: "):
        text = text.replace(tag, "")
    text = text.split(" (was")[0]
    return text[:1].upper() + text[1:]


def effect(row):
    """How the contributor acts on the gap: + opens it, − closes it, ± either way; ½ for a diameter on a radius."""
    if row.mid == 0:
        sign = "±"
    else:
        sign = "+" if row.direction > 0 else "−"
    return sign + (" ½" if abs(row.sensitivity) == 0.5 else "")


def write_row(ws, r, values, font=PLAIN, fill=None):
    for col, value in enumerate(values, 1):
        c = ws.cell(r, col, value)
        c.font, c.border, c.alignment = font, GRID, TOP_LEFT
        if fill:
            c.fill = fill


def main(src, out):
    stacks, _ = read(src)
    wb = Workbook()
    ws = wb.active
    ws.title = "Tolerance stacks"

    ws["A1"] = "R3 Vane Pump · Tolerance stacks S1–S8"
    ws["A1"].font = TITLE
    ws["A2"] = (f"Inches; a gap is positive when there is clearance. Worst case: every part at its limit at once. "
                f"RSS: the shares added as root sum of squares. Monte Carlo: {N:,} random builds.")
    ws["A2"].font = NOTE

    r = 4
    write_row(ws, r, ["Stack", "What must hold", "Required", "Nominal gap", "Worst case", "RSS",
                      "Monte Carlo, out of spec", "Result"], BOLD, HEAD_FILL)
    for s in stacks:
        r += 1
        res = solve(s)
        required = f"≥ {num(s.req_min)}" if s.req_max is None else span(s.req_min, s.req_max)
        result = "Pass, all three" if set(res["results"]) == {"PASS"} else " / ".join(res["results"])
        write_row(ws, r, [s.tag, short(s.title), required, num(res["mean"]), span(res["wc_min"], res["wc_max"]),
                          span(res["rss_min"], res["rss_max"]), f"{res['ppm']:,.0f} ppm", result])

    r += 2
    ws.cell(r, 1, "Effect: + opens the gap as the size grows, − closes it, ± a position, runout or float error that "
                  "can go either way; ½ is a diameter acting on a radius. Share: its ± in the gap at worst case.").font = NOTE
    for s in stacks:
        r += 2
        ws.cell(r, 1, f"{s.tag} · {short(s.title)}").font = BOLD
        r += 1
        write_row(ws, r, ["#", "Contributor", "Part", "Drawing callout", "Effect", "Share (±)"], BOLD, HEAD_FILL)
        for row in s.rows:
            r += 1
            write_row(ws, r, [row.letter, short(row.name) if "PROPOSED" in row.name else row.name, row.part,
                              callout(row.callout), effect(row), num(abs(row.sensitivity) * row.half, 6)])

    r += 2
    ws.cell(r, 1, f"From the team's workbook of 2026-11-30 ({src.name}), worked out by calcs/tolerance_stacks.py "
                  f"and written by calcs/tolerance_sheet.py.").font = NOTE

    for col, width in zip("ABCDEFGH", (7, 46, 17, 34, 17, 17, 14, 15)):
        ws.column_dimensions[col].width = width
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"Wrote {out}: {len(stacks)} stacks, {sum(len(s.rows) for s in stacks)} contributors.")


if __name__ == "__main__":
    args = [Path(a) for a in sys.argv[1:]]
    main(args[0] if args else WORKBOOK, args[1] if len(args) > 1 else OUT)
