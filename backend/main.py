
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response
from pydantic import BaseModel

from detector import detect_threats
from correlation import correlate_incidents
from graph_engine import build_risk_graph, graph_summary

from report_engine import (
    generate_incident_report,
    generate_csv_report,
    generate_json_report,
    generate_pdf_report
)


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "sample_incidents.json"
FRONTEND_DIR = BASE_DIR / "frontend"


app = FastAPI(
    title="NariRaksha API",
    description="NariRaksha Online Safety Research Prototype",
    version="1.1.0"
)


class MessageInput(BaseModel):
    message: str


def load_incidents():
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            incidents = json.load(file)

        if not isinstance(incidents, list):
            raise ValueError("Incident data must be a list.")

        return incidents

    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load synthetic incidents: {error}"
        )


def find_incident(event_id, incidents):
    return next(
        (
            item for item in incidents
            if str(item.get("event_id")) == event_id
        ),
        None
    )


@app.get("/api")
def home():
    return {
        "project": "NariRaksha",
        "message": "Backend is running successfully!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "system": "NariRaksha"
    }


@app.post("/analyze")
def analyze_message(data: MessageInput):
    result = detect_threats(data.message)

    return {
        "message": data.message,
        "analysis": result
    }


@app.get("/incidents/correlate")
def incident_correlation():
    incidents = load_incidents()

    return {
        "total_incidents": len(incidents),
        "results": correlate_incidents(incidents)
    }


@app.get("/incidents/repeated-entities")
def repeated_entities():
    incidents = load_incidents()

    actor_counts = {}
    account_counts = {}

    for incident in incidents:
        actor = incident.get("actor_id")
        account = incident.get("account_id")

        if actor:
            actor_counts[actor] = actor_counts.get(actor, 0) + 1

        if account:
            account_counts[account] = account_counts.get(account, 0) + 1

    return {
        "repeated_actors": [
            {"actor_id": actor, "incident_count": count}
            for actor, count in actor_counts.items()
            if count > 1
        ],
        "repeated_accounts": [
            {"account_id": account, "incident_count": count}
            for account, count in account_counts.items()
            if count > 1
        ]
    }


@app.get("/incidents")
def get_incidents():
    incidents = load_incidents()

    sorted_incidents = sorted(
        incidents,
        key=lambda item: item.get("timestamp", "")
    )

    return {
        "total_incidents": len(sorted_incidents),
        "incidents": sorted_incidents
    }


@app.get("/graph")
def get_graph():
    incidents = load_incidents()
    graph = build_risk_graph(incidents)

    return graph_summary(graph)


@app.get("/dashboard/summary")
def dashboard_summary():
    incidents = load_incidents()

    correlations = correlate_incidents(incidents)
    graph = build_risk_graph(incidents)
    graph_data = graph_summary(graph)

    return {
        "total_incidents": len(incidents),
        "risk_analysis": correlations,
        "graph_summary": {
            "total_nodes": graph_data["total_nodes"],
            "total_edges": graph_data["total_edges"],
            "connected_components": graph_data["connected_components"]
        }
    }


# Incident report
@app.get("/reports/{event_id}")
def get_incident_report(event_id: str):
    incidents = load_incidents()
    incident = find_incident(event_id, incidents)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return generate_incident_report(incident, incidents)


# JSON report download
@app.get("/reports/{event_id}/json")
def download_json_report(event_id: str):
    incidents = load_incidents()
    incident = find_incident(event_id, incidents)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    report = generate_incident_report(incident, incidents)

    return Response(
        content=generate_json_report(report),
        media_type="application/json",
        headers={
            "Content-Disposition":
            f'attachment; filename="report_{event_id}.json"'
        }
    )


# CSV report download
@app.get("/reports/{event_id}/csv")
def download_csv_report(event_id: str):
    incidents = load_incidents()
    incident = find_incident(event_id, incidents)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    report = generate_incident_report(incident, incidents)

    return Response(
        content=generate_csv_report(report),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            f'attachment; filename="report_{event_id}.csv"'
        }
    )


# PDF report download
@app.get("/reports/{event_id}/pdf")
def download_pdf_report(event_id: str):
    incidents = load_incidents()
    incident = find_incident(event_id, incidents)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    report = generate_incident_report(incident, incidents)
    pdf_content = generate_pdf_report(report)

    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            f'attachment; filename="report_{event_id}.pdf"'
        }
    )


if not FRONTEND_DIR.is_dir():
    raise RuntimeError(
        f"Frontend folder not found: {FRONTEND_DIR}"
    )


app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)
