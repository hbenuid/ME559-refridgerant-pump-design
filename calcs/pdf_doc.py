"""Shared layout for the supporting-documentation PDFs (material comparison, cost, design calculations).

Letter pages, Arial (macOS system font, for the °, µ, −, ≤ and σ glyphs), small grid tables, figures with captions
and a footer naming the document. Each document script builds its story from these helpers and calls build().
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
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "docs" / "figures"

FONTS = Path("/System/Library/Fonts/Supplemental")
pdfmetrics.registerFont(TTFont("Arial", str(FONTS / "Arial.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONTS / "Arial Bold.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Italic", str(FONTS / "Arial Italic.ttf")))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic",
                              boldItalic="Arial-Bold")

INK = colors.HexColor("#1f2933")
MUTED = colors.HexColor("#52606d")
ACCENT = colors.HexColor("#1d4e89")
RULE = colors.HexColor("#c9d1da")
CHOSEN = colors.HexColor("#e3eefb")
HEAD = colors.HexColor("#eef1f4")

BODY = ParagraphStyle("body", fontName="Arial", fontSize=9.5, leading=12.5, textColor=INK, spaceAfter=5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=7.8, leading=9.6, spaceAfter=0)
SMALL_B = ParagraphStyle("smallb", parent=SMALL, fontName="Arial-Bold")
CAPTION = ParagraphStyle("caption", parent=BODY, fontName="Arial-Italic", fontSize=8.2, leading=10.5,
                         textColor=MUTED, spaceAfter=8)
H1 = ParagraphStyle("h1", parent=BODY, fontName="Arial-Bold", fontSize=14, leading=17, textColor=ACCENT,
                    spaceBefore=10, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Arial-Bold", fontSize=10.5, leading=13, textColor=INK,
                    spaceBefore=6, spaceAfter=3, keepWithNext=1)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Arial-Bold", fontSize=22, leading=26, textColor=ACCENT,
                       alignment=TA_LEFT, spaceAfter=4)
SUB = ParagraphStyle("sub", parent=BODY, fontSize=11.5, leading=15, textColor=INK, spaceAfter=2)

MARGIN = 0.7 * inch
WIDTH = letter[0] - 2 * MARGIN


def p(text, style=BODY):
    return Paragraph(text, style)


def bullets(items):
    return ListFlowable([ListItem(p(t), leftIndent=12, value="•") for t in items], bulletType="bullet",
                        start="•", leftIndent=12, bulletFontName="Arial", bulletFontSize=9)


def table(rows, widths, chosen=(), head=True, bold_last=False):
    """rows: lists of strings, the first the header. widths: fractions of the text width. chosen: row indices to
    shade (the chosen material, or a total)."""
    cells = [[p(c, SMALL_B if (head and i == 0) or (bold_last and i == len(rows) - 1) else SMALL) for c in row]
             for i, row in enumerate(rows)]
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


def figure(image, caption, width=0.62, crop=None):
    """A PNG (path or PIL image), optionally cropped (left, top, right, bottom in pixels), scaled to a fraction of
    the text width, with its caption kept on the same page."""
    img = image if isinstance(image, PILImage.Image) else PILImage.open(image)
    if crop:
        img = img.crop(crop)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    w = width * WIDTH
    h = w * img.size[1] / img.size[0]
    return KeepTogether([Image(buf, width=w, height=h), Spacer(1, 3), p(caption, CAPTION)])


def title_block(title, subtitle, date):
    return [
        p(title, TITLE),
        p(subtitle, SUB),
        p(f"ME559 Team R3  ·  Supporting documentation  ·  Initial release, {date}", SUB),
        Spacer(1, 10),
    ]


def build(out, name, date, story, subject):
    """Write the story to out, with a footer naming the document on every page."""
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Arial", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN, 0.45 * inch, f"ME559 Team R3  ·  {name}  ·  Initial release {date}")
        canvas.drawRightString(letter[0] - MARGIN, 0.45 * inch, f"Page {doc.page}")
        canvas.setStrokeColor(RULE)
        canvas.line(MARGIN, 0.6 * inch, letter[0] - MARGIN, 0.6 * inch)
        canvas.restoreState()

    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN,
                            bottomMargin=0.8 * inch, title=name, author="ME559 Team R3", subject=subject)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
