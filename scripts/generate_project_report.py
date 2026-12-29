
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak
)
import re

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCE = BASE_DIR / "docs" / "NariRaksha_Project_Report.md"
OUTPUT = BASE_DIR / "reports" / "NariRaksha_Project_Report.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    alignment=TA_CENTER, fontSize=20, leading=26,
    spaceAfter=18
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading2"],
    fontSize=13, leading=17, spaceBefore=12, spaceAfter=7
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=9, leading=13, spaceAfter=6
))

def clean(text):
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.*?)`", r"<font name='Courier'>\1</font>", text)
    return text

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(
        A4[0] / 2, 0.45 * inch,
        f"NariRaksha | Page {doc.page}"
    )
    canvas.restoreState()

if not SOURCE.exists():
    raise FileNotFoundError(f"Report not found: {SOURCE}")

OUTPUT.parent.mkdir(exist_ok=True)

story = []
lines = SOURCE.read_text(encoding="utf-8").splitlines()

table_rows = []

def flush_table():
    global table_rows
    if not table_rows:
        return

    parsed = []
    for row in table_rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        parsed.append(cells)

    if parsed:
        data = [
            [Paragraph(clean(cell), styles["BodyCustom"]) for cell in row]
            for row in parsed
        ]
        col_count = max(len(row) for row in data)
        for row in data:
            row.extend([""] * (col_count - len(row)))

        table = Table(data, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
        story.append(Spacer(1, 8))

    table_rows = []

for line in lines:
    stripped = line.strip()

    if stripped.startswith("|"):
        table_rows.append(stripped)
        continue
    else:
        flush_table()

    if not stripped or stripped == "---":
        story.append(Spacer(1, 5))
    elif stripped.startswith("# "):
        story.append(Paragraph(clean(stripped[2:]), styles["ReportTitle"]))
    elif stripped.startswith("## "):
        story.append(Paragraph(clean(stripped[3:]), styles["Section"]))
    elif stripped.startswith("### "):
        story.append(Paragraph(clean(stripped[4:]), styles["Heading3"]))
    elif stripped.startswith("- ") or re.match(r"^\d+\.\s", stripped):
        item = re.sub(r"^-\s|^\d+\.\s", "", stripped)
        story.append(Paragraph("• " + clean(item), styles["BodyCustom"]))
    else:
        story.append(Paragraph(clean(stripped), styles["BodyCustom"]))

flush_table()

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=0.65 * inch,
    leftMargin=0.65 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.75 * inch,
    title="NariRaksha Project Report",
    author="NariRaksha Project Team",
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF generated successfully:")
print(OUTPUT)
