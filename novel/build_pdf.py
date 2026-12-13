#!/usr/bin/env python3
"""Build formatted PDF for The Fifth Officer from chapter markdown files."""
import os
import re
import glob
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib import colors

NOVEL_DIR = Path(__file__).parent
CHAPTERS_DIR = NOVEL_DIR / "chapters"
OUTPUT_PDF = NOVEL_DIR / "The-Fifth-Officer.pdf"

TITLE = "THE FIFTH OFFICER"
SUBTITLE = "A Titanic Novel in Twenty Chapters"
AUTHOR_LINE = "Adult Historical Fiction  •  18+ / Mature"

# Colors - muted, period-appropriate
NAVY = HexColor("#1a2a3a")
GOLD = HexColor("#8a6d3b")
GREY = HexColor("#555555")
LIGHT_GREY = HexColor("#f5f2eb")

def clean_markdown(text):
    """Convert simple markdown to reportlab paragraph text."""
    # Escape & < >
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # Bold **text** -> <b>text</b>
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    # Italic *text* -> <i>text</i>
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    # Em dash handling already fine
    return text

def parse_chapter_file(path):
    content = Path(path).read_text(encoding="utf-8")
    lines = content.split("\n")
    title = None
    paragraphs = []
    current = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and title is None:
            title = stripped[2:].strip()
            continue
        if stripped.startswith("## "):
            # subheading - flush current
            if current:
                paragraphs.append(("p", " ".join(current)))
                current = []
            paragraphs.append(("h2", stripped[3:].strip()))
            continue
        if stripped == "" or stripped == "---":
            if current:
                paragraphs.append(("p", " ".join(current)))
                current = []
            continue
        # accumulate paragraph
        current.append(stripped)
    if current:
        paragraphs.append(("p", " ".join(current)))
    return title or Path(path).stem, paragraphs

def header_footer(canvas, doc):
    canvas.saveState()
    # Footer page number
    canvas.setFont("Times-Roman", 9)
    canvas.setFillColor(GREY)
    canvas.drawCentredString(LETTER[0]/2, 0.6*inch, f"— {doc.page} —")
    # Header on non-title pages
    if doc.page > 1:
        canvas.setFont("Times-Italic", 8)
        canvas.setFillColor(GREY)
        canvas.drawString(0.85*inch, 10.4*inch, "THE FIFTH OFFICER")
        canvas.drawRightString(LETTER[0]-0.85*inch, 10.4*inch, "A Titanic Novel")
        canvas.setStrokeColor(HexColor("#cccccc"))
        canvas.setLineWidth(0.5)
        canvas.line(0.85*inch, 10.3*inch, LETTER[0]-0.85*inch, 10.3*inch)
    canvas.restoreState()

def title_page_footer(canvas, doc):
    # Only footer, no header for title page - handled in header_footer via page check
    header_footer(canvas, doc)

def build():
    styles = getSampleStyleSheet()

    sTitle = ParagraphStyle(
        "CustomTitle", parent=styles["Title"],
        fontName="Times-Bold", fontSize=36, leading=40,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=12
    )
    sSubtitle = ParagraphStyle(
        "Subtitle", parent=styles["Normal"],
        fontName="Times-Italic", fontSize=14, leading=18,
        textColor=GOLD, alignment=TA_CENTER, spaceAfter=8
    )
    sAuthor = ParagraphStyle(
        "AuthorLine", parent=styles["Normal"],
        fontName="Times-Roman", fontSize=10, leading=14,
        textColor=GREY, alignment=TA_CENTER, spaceAfter=6
    )
    sChapterTitle = ParagraphStyle(
        "ChapterTitle", parent=styles["Heading1"],
        fontName="Times-Bold", fontSize=18, leading=22,
        textColor=NAVY, alignment=TA_CENTER,
        spaceBefore=0, spaceAfter=18, keepWithNext=True
    )
    sH2 = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontName="Times-Bold", fontSize=13, leading=16,
        textColor=NAVY, alignment=TA_LEFT,
        spaceBefore=18, spaceAfter=8
    )
    sBody = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontName="Times-Roman", fontSize=11, leading=16.5,
        textColor=HexColor("#222222"), alignment=TA_JUSTIFY,
        spaceBefore=0, spaceAfter=8,
        firstLineIndent=18
    )
    sBodyFirst = ParagraphStyle(
        "BodyFirst", parent=sBody,
        firstLineIndent=0
    )
    sTOC = ParagraphStyle(
        "TOC", parent=styles["Normal"],
        fontName="Times-Roman", fontSize=11, leading=18,
        textColor=HexColor("#222222"), alignment=TA_LEFT
    )
    sTOCHeading = ParagraphStyle(
        "TOCHeading", parent=styles["Heading1"],
        fontName="Times-Bold", fontSize=16, leading=20,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=18
    )

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=LETTER,
        leftMargin=0.85*inch, rightMargin=0.85*inch,
        topMargin=0.9*inch, bottomMargin=0.85*inch,
        title=TITLE, author="The Fifth Officer"
    )

    story = []

    # --- Title Page ---
    story.append(Spacer(1, 1.8*inch))
    story.append(Paragraph(TITLE, sTitle))
    story.append(Spacer(1, 0.15*inch))
    story.append(HRFlowable(width="30%", thickness=1.5, color=GOLD, spaceAfter=14, spaceBefore=6, hAlign="CENTER"))
    story.append(Paragraph(SUBTITLE, sSubtitle))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("April 12th, 1912", ParagraphStyle("date", parent=sSubtitle, fontSize=12, textColor=GREY)))
    story.append(Spacer(1, 0.8*inch))
    story.append(Paragraph(AUTHOR_LINE, sAuthor))
    story.append(Spacer(1, 0.4*inch))
    story.append(Paragraph(
        "Hafren Binner, twenty-nine, travelling first class to New York,<br/>"
        "comes face to face with Harold Lowe — the man she once loved,<br/>"
        "now Fifth Officer aboard the RMS <i>Titanic</i>.",
        ParagraphStyle("blurb", parent=sAuthor, fontSize=10, leading=15, alignment=TA_CENTER)
    ))
    story.append(PageBreak())

    # --- Contents ---
    chapter_files = sorted(glob.glob(str(CHAPTERS_DIR / "chapter-*.md")))
    chapters = []
    for cf in chapter_files:
        title, paras = parse_chapter_file(cf)
        chapters.append((cf, title, paras))

    story.append(Paragraph("Contents", sTOCHeading))
    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#cccccc"), spaceAfter=14, spaceBefore=4))
    toc_data = []
    for i, (cf, title, paras) in enumerate(chapters, start=1):
        # Extract chapter number and title
        toc_data.append([Paragraph(f"{title}", sTOC), Paragraph(f"{i}", ParagraphStyle("pagenum", parent=sTOC, alignment=TA_LEFT))])
    # Add placeholder for remaining chapters
    total_planned = 20
    for i in range(len(chapters)+1, total_planned+1):
        toc_data.append([Paragraph(f"Chapter {i} — <i>forthcoming</i>", ParagraphStyle("tocfuture", parent=sTOC, textColor=GREY)), Paragraph("", sTOC)])

    toc_table = Table(toc_data, colWidths=[6.0*inch, 0.5*inch])
    toc_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LINEBELOW", (0,0), (-1,-2), 0.25, HexColor("#eeeeee")),
    ]))
    story.append(toc_table)
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        f"<i>{len(chapters)} of 20 chapters drafted in this edition. Remaining chapters forthcoming.</i>",
        ParagraphStyle("note", parent=sAuthor, fontSize=9, alignment=TA_CENTER)
    ))
    story.append(PageBreak())

    # --- Chapters ---
    for idx, (cf, title, paras) in enumerate(chapters):
        story.append(Paragraph(clean_markdown(title), sChapterTitle))
        story.append(HRFlowable(width="20%", thickness=1, color=GOLD, spaceAfter=16, spaceBefore=2, hAlign="CENTER"))
        first_para = True
        for kind, text in paras:
            if kind == "h2":
                story.append(Paragraph(clean_markdown(text), sH2))
                first_para = True
            else:
                style = sBodyFirst if first_para else sBody
                # Handle dialogue paragraphs - keep as body
                story.append(Paragraph(clean_markdown(text), style))
                first_para = False
        if idx < len(chapters) - 1:
            story.append(PageBreak())
        else:
            # End mark
            story.append(Spacer(1, 0.4*inch))
            story.append(Paragraph("— End of Part One —", ParagraphStyle("endmark", parent=sAuthor, fontSize=11, alignment=TA_CENTER)))
            story.append(Paragraph(
                "<i>To be continued. Chapters 4–20 forthcoming.</i>",
                ParagraphStyle("tbc", parent=sAuthor, fontSize=10, alignment=TA_CENTER)
            ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Built {OUTPUT_PDF} with {len(chapters)} chapters")

    # Also build manuscript.md
    md_path = NOVEL_DIR / "manuscript.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# {TITLE}\n\n## {SUBTITLE}\n\n---\n\n")
        for cf, title, paras in chapters:
            f.write(f"# {title}\n\n")
            for kind, text in paras:
                if kind == "h2":
                    f.write(f"## {text}\n\n")
                else:
                    f.write(f"{text}\n\n")
            f.write("\n---\n\n")
    print(f"Wrote {md_path}")

if __name__ == "__main__":
    build()
