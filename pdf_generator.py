
from io import BytesIO
import os
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)

# Use Arial on Windows when available.
FONT = "Helvetica"
BOLD_FONT = "Helvetica-Bold"

font_paths = [
    (
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\arialbd.ttf"
    ),
    (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf"
    )
]

for regular_path, bold_path in font_paths:
    if os.path.isfile(regular_path) and os.path.isfile(bold_path):
        try:
            pdfmetrics.registerFont(
                TTFont("CareerAI-Regular", regular_path)
            )
            pdfmetrics.registerFont(
                TTFont("CareerAI-Bold", bold_path)
            )
            FONT = "CareerAI-Regular"
            BOLD_FONT = "CareerAI-Bold"
            break
        except Exception:
            pass


def clean_text(value):
    """Make text safe for PDF rendering."""
    value = str(value)

    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2192": "->",
        "\u2713": "Yes",
        "\u00a0": " "
    }

    for old, new in replacements.items():
        value = value.replace(old, new)

    if FONT == "Helvetica":
        value = value.encode("latin-1", "replace").decode("latin-1")

    return value


def format_inline(text):
    """Convert basic Markdown formatting into ReportLab markup."""
    text = escape(clean_text(text))

    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)

    return text


def create_career_pdf(profile, target_role, report):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="CareerAI Personalized Career Report",
        author="CareerAI"
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="Brand",
        fontName=BOLD_FONT,
        fontSize=13,
        textColor=colors.HexColor("#168C94"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="MainTitle",
        fontName=BOLD_FONT,
        fontSize=23,
        leading=29,
        textColor=colors.HexColor("#17243B"),
        alignment=TA_CENTER,
        spaceAfter=12
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        fontName=BOLD_FONT,
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#167F89"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SubHeading",
        fontName=BOLD_FONT,
        fontSize=12,
        leading=17,
        textColor=colors.HexColor("#263D5B"),
        spaceBefore=10,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="BodyCareer",
        fontName=FONT,
        fontSize=9.5,
        leading=15,
        textColor=colors.HexColor("#344258"),
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="Meta",
        fontName=FONT,
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#627087"),
        alignment=TA_CENTER
    ))

    story = []

    # Report heading
    story.append(Paragraph("CAREERAI", styles["Brand"]))
    story.append(Paragraph(
        "PERSONALIZED CAREER REPORT",
        styles["MainTitle"]
    ))

    story.append(Paragraph(
        f"Student: {escape(clean_text(profile['name']))}",
        styles["Meta"]
    ))

    story.append(Paragraph(
        f"Education: {escape(clean_text(profile['education']))}",
        styles["Meta"]
    ))

    story.append(Paragraph(
        f"Target Career: {escape(clean_text(target_role))}",
        styles["Meta"]
    ))

    story.append(Spacer(1, 12))
    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#39BFC0"),
        thickness=2
    ))
    story.append(Spacer(1, 15))

    # Student information
    story.append(Paragraph(
        "STUDENT INFORMATION",
        styles["SectionHeading"]
    ))

    for label, key in [
        ("Current Skills", "skills"),
        ("Interests", "interests"),
        ("Career Goal", "career_goal")
    ]:
        story.append(Paragraph(
            f"<b>{label}:</b> {format_inline(profile[key])}",
            styles["BodyCareer"]
        ))

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "PERSONALIZED CAREER ANALYSIS",
        styles["SectionHeading"]
    ))

    # Convert the AI Markdown report into PDF paragraphs
    for line in report.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 4))
            continue

        if line.startswith("# "):
            story.append(Paragraph(
                format_inline(line[2:]),
                styles["SectionHeading"]
            ))

        elif line.startswith("## "):
            story.append(Paragraph(
                format_inline(line[3:]),
                styles["SectionHeading"]
            ))

        elif line.startswith("### "):
            story.append(Paragraph(
                format_inline(line[4:]),
                styles["SubHeading"]
            ))

        elif line.startswith(("- ", "* ")):
            story.append(Paragraph(
                "- " + format_inline(line[2:]),
                styles["BodyCareer"]
            ))

        else:
            story.append(Paragraph(
                format_inline(line),
                styles["BodyCareer"]
            ))

    def add_footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D9E2E9"))
        canvas.line(20 * mm, 17 * mm, 190 * mm, 17 * mm)
        canvas.setFont(FONT, 8)
        canvas.setFillColor(colors.HexColor("#718096"))
        canvas.drawString(
            20 * mm, 11 * mm,
            "CareerAI - Personalized Career Guidance"
        )
        canvas.drawRightString(
            190 * mm, 11 * mm,
            f"Page {document.page}"
        )
        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    return buffer.getvalue()
