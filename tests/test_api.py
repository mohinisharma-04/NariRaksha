
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_home():
    response = client.get("/api")
    assert response.status_code == 200
    assert response.json()["project"] == "NariRaksha"

def test_analyze_empty_message():
    response = client.post("/analyze", json={"message": ""})
    assert response.status_code == 200
    assert response.json()["analysis"]["detected"] is False

def test_analyze_threat_message():
    response = client.post(
        "/analyze",
        json={"message": "I will hurt you"}
    )
    assert response.status_code == 200
    assert response.json()["analysis"]["detected"] is True

def test_incidents():
    response = client.get("/incidents")
    assert response.status_code == 200
    assert response.json()["total_incidents"] >= 0

def test_graph():
    response = client.get("/graph")
    assert response.status_code == 200
    assert "total_nodes" in response.json()

def test_dashboard_summary():
    response = client.get("/dashboard/summary")
    assert response.status_code == 200
    assert "risk_analysis" in response.json()