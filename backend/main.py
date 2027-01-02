import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel, field_validator

from model_evaluation import evaluate_model
from detector import detect_threats
from nlp_engine import predict_message
from correlation import correlate_incidents
from graph_engine import build_risk_graph, graph_summary
from auth import router as auth_router, init_auth_db
from evidence import router as evidence_router, init_evidence_db
from url_analyzer import analyze_urls

from report_engine import (
    generate_incident_report,
    generate_csv_report,
    generate_json_report,
    generate_pdf_report
)

from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "sample_incidents.json"
FRONTEND_DIR = BASE_DIR / "frontend"

MAX_MESSAGE_LENGTH = 5000


app = FastAPI(
    title="NariRaksha API",
    description="NariRaksha Online Safety Research Prototype",
    version="1.3.1"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://nariraksha-women-safety.netlify.app",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_auth_db()
app.include_router(auth_router)

init_evidence_db()
app.include_router(evidence_router)


class MessageInput(BaseModel):
    message: str

    @field_validator("message")
    @classmethod
    def validate_message(cls, value):

        if len(value) > MAX_MESSAGE_LENGTH:
            raise ValueError(
                "Message cannot exceed 5000 characters."
            )

        return value


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    for error in exc.errors():

        if (
            error.get("loc") == ("body", "message")
            and error.get("type") == "value_error"
        ):
            error_message = str(
                error.get("ctx", {}).get("error", "")
            )

            if "5000 characters" in error_message:
                return JSONResponse(
                    status_code=413,
                    content={
                        "detail": (
                            "Message cannot exceed "
                            "5000 characters."
                        )
                    }
                )

    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid request data."
        }
    )


def load_incidents():
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            incidents = json.load(file)

        if not isinstance(incidents, list):
            raise ValueError("Incident data must be a list.")

        return incidents

    except (OSError, json.JSONDecodeError, ValueError):
        raise HTTPException(
            status_code=500,
            detail="Could not load incident data."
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


# Hybrid Rule-Based + Machine Learning Analysis
@app.post("/analyze")
def analyze_message(data: MessageInput):

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    rule_result = detect_threats(message)
    ml_result = predict_message(message)
    url_result = analyze_urls(message)

    rule_categories = rule_result.get("categories", [])
    ml_categories = ml_result.get("categories", [])

    # ML-first strategy with rule-based fallback
    if ml_categories:
        combined_categories = list(
            dict.fromkeys(ml_categories)
        )
        detection_method = "machine_learning"

    elif rule_categories:
        combined_categories = list(
            dict.fromkeys(rule_categories)
        )
        detection_method = "rule_based_fallback"

    else:
        combined_categories = []
        detection_method = "none"

        high_risk = {
        "threat",
        "blackmail",
        "privacy_violation"
    }

    medium_risk = {
        "harassment",
        "stalking",
        "impersonation",
        "scam_fraud"
    }

    # URL risk assessment
    suspicious_url_count = url_result.get(
        "suspicious_urls", 0
    )

    if suspicious_url_count > 0:
        url_risk_level = "caution"
    else:
        url_risk_level = "low"

    # Combined risk assessment
    if high_risk.intersection(combined_categories):
        risk_level = "high"

    elif (
        medium_risk.intersection(combined_categories)
        or suspicious_url_count > 0
    ):
        risk_level = "medium"

    else:
        risk_level = "low"

    hybrid_result = {
        "detected": bool(combined_categories),
        "categories": combined_categories,
        "risk_level": risk_level,
        "url_risk_level": url_risk_level,
        "detection_method": detection_method,
        "rule_based": rule_result,
        "machine_learning": ml_result,
        "url_analysis": url_result,
        "model": "Hybrid Rule-Based + TF-IDF Logistic Regression"
    }

    return {
        "message": message,
        "analysis": hybrid_result
    }


@app.get("/model/evaluation")
def model_evaluation():
    try:
        return evaluate_model()

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Model evaluation is temporarily unavailable."
        )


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
            actor_counts[actor] = (
                actor_counts.get(actor, 0) + 1
            )

        if account:
            account_counts[account] = (
                account_counts.get(account, 0) + 1
            )

    return {
        "repeated_actors": [
            {
                "actor_id": actor,
                "incident_count": count
            }
            for actor, count in actor_counts.items()
            if count > 1
        ],
        "repeated_accounts": [
            {
                "account_id": account,
                "incident_count": count
            }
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
            "connected_components": (
                graph_data["connected_components"]
            )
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