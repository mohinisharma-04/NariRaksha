
from datetime import datetime, timezone
import csv
import io
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_incident_report(incident, all_incidents):
    if not isinstance(incident, dict):
        raise ValueError("Invalid incident")

    victim_id = incident.get("victim_id")

    related = [
        item for item in all_incidents
        if isinstance(item, dict)
        and item.get("victim_id") == victim_id
    ]

    timeline = sorted(
        related,
        key=lambda item: str(item.get("timestamp", ""))
    )

    return {
        "report_id": f"REPORT-{incident.get('event_id', 'UNKNOWN')}",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "incident": incident,
        "related_incident_count": len(related),
        "related_entities": {
            "victim_id": victim_id,
            "actor_id": incident.get("actor_id"),
            "account_id": incident.get("account_id")
        },
        "timeline": [
            {
                "event_id": item.get("event_id"),
                "timestamp": item.get("timestamp"),
                "category": item.get("type"),
                "confidence": item.get("confidence")
            }
            for item in timeline
        ],
        "notice": (
            "Experimental report based on synthetic incident records. "
            "Not verified evidence or confirmed attribution."
        )
    }


def generate_csv_report(report):
    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=[
            "event_id",
            "timestamp",
            "category",
            "confidence"
        ]
    )

    writer.writeheader()
    writer.writerows(report.get("timeline", []))

    return output.getvalue()


def generate_json_report(report):
    return json.dumps(report, indent=4, ensure_ascii=False)


def generate_pdf_report(report):
    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(
        "NariRaksha Incident Report",
        styles["Title"]
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        f"Report ID: {report.get('report_id', 'N/A')}",
        styles["Normal"]
    ))
    story.append(Paragraph(
        f"Generated At: {report.get('generated_at', 'N/A')}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 16))

    incident = report.get("incident", {})

    story.append(Paragraph("Incident Details", styles["Heading2"]))

    incident_data = [
        ["Field", "Value"],
        ["Event ID", str(incident.get("event_id", "N/A"))],
        ["Victim ID", str(incident.get("victim_id", "N/A"))],
        ["Actor ID", str(incident.get("actor_id", "N/A"))],
        ["Account ID", str(incident.get("account_id", "N/A"))],
        ["Category", str(incident.get("type", "N/A"))],
        ["Timestamp", str(incident.get("timestamp", "N/A"))],
        ["Confidence", str(incident.get("confidence", "N/A"))]
    ]

    incident_table = Table(
        incident_data,
        colWidths=[45 * mm, 115 * mm]
    )

    incident_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#26354A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(incident_table)
    story.append(Spacer(1, 18))

    story.append(Paragraph(
        "Related Incident Timeline",
        styles["Heading2"]
    ))

    timeline_data = [
        ["Event ID", "Timestamp", "Category", "Confidence"]
    ]

    for item in report.get("timeline", []):
        timeline_data.append([
            str(item.get("event_id", "N/A")),
            str(item.get("timestamp", "N/A")),
            str(item.get("category", "N/A")),
            str(item.get("confidence", "N/A"))
        ])

    timeline_table = Table(
        timeline_data,
        repeatRows=1,
        colWidths=[25 * mm, 65 * mm, 40 * mm, 25 * mm]
    )

    timeline_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#26354A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(timeline_table)
    story.append(Spacer(1, 18))

    story.append(Paragraph("Important Notice", styles["Heading2"]))
    story.append(Paragraph(
        report.get("notice", ""),
        styles["Normal"]
    ))

    document.build(story)

    return buffer.getvalue()
