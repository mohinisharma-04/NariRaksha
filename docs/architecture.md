# NariRaksha – System Architecture

## 1. Introduction

NariRaksha is a digital safety and threat intelligence system designed to analyse suspicious digital content, identify potential online threats, correlate related incidents, and visualize relationships between entities.

The current prototype implements a web-based architecture using a frontend dashboard and a FastAPI backend.

## 2. System Architecture

The system consists of the following major components:

### 2.1 Presentation Layer – Frontend Dashboard

The frontend provides an interactive interface for users or authorized reviewers.

Responsibilities:
- Display incident records and analytics.
- Visualize relationships through a graph.
- Display incident timelines and risk trends.
- Allow message analysis.
- Support searching, filtering, and CSV export.

Technology: HTML, CSS and JavaScript.

### 2.2 Processing Layer – Backend

The backend receives requests from the frontend, processes them through the relevant modules, and returns structured JSON responses.

Technology: Python and FastAPI.

### 2.3 Threat Detection Module

The module analyses submitted text using predefined keyword and pattern-matching rules.

Current capabilities:
- Detect potentially suspicious text patterns.
- Identify threat, harassment and blackmail categories.
- Return a detection result, risk level and experimental confidence value.

Note: The current implementation uses rule-based detection, not a trained AI model.

### 2.4 Incident Correlation Module

This module analyses multiple incident records to identify relationships and recurring patterns.

Current implementation considers:
- Number of incidents.
- Average confidence values.
- Diversity of incident categories.

It generates an experimental risk score for analytical purposes.

### 2.5 Graph Engine

The graph engine uses NetworkX to represent entities and their relationships.

Node types include:
- Victims.
- Actors.
- Accounts.
- Incidents or events.

Edges represent relationships between these entities.

### 2.6 Data Layer

The current prototype uses a fictional sample incident dataset stored in JSON format.

The dataset supports:
- Incident analysis.
- Correlation.
- Graph generation.
- Dashboard analytics.

No real personal or private user data is used in the demonstration dataset.

## 3. Frontend and Backend Communication

The frontend and backend communicate through REST APIs.

The backend provides JSON responses through endpoints such as:

- `/health`
- `/analyze`
- `/incidents`
- `/incidents/correlate`
- `/graph`
- `/dashboard/summary`

FastAPI handles API requests and responses.

## 4. System Workflow

1. A user or reviewer accesses the dashboard.
2. The frontend sends a request to the backend.
3. The backend processes the request using the relevant module.
4. The threat detection module analyses submitted text.
5. The incident correlation module analyses related incident records.
6. The graph engine represents entities and their relationships.
7. The backend returns structured results.
8. The frontend displays the results through dashboard visualizations.

## 5. Deployment Architecture

The current prototype is deployed as a web application using Render.

- Frontend: HTML, CSS and JavaScript.
- Backend: FastAPI.
- Runtime: Python with Uvicorn.
- Hosting: Render.
- Data: Fictional JSON sample records.

## 6. Current Implementation Status

Implemented:
- Rule-based text threat detection.
- Incident categorization.
- Incident correlation.
- Experimental risk scoring.
- Relationship graph generation.
- Interactive web dashboard.
- REST API integration.
- Cloud deployment.

Planned Future Enhancements:
- AI-based deepfake and manipulated-image detection.
- Fake account and impersonation analysis.
- Advanced machine-learning-based threat detection.
- Secure evidence management.
- Human-review and authorized reporting workflows.
- Dedicated mobile application.

## 7. Limitations

- Current detection relies on predefined patterns.
- Risk scores are experimental and not independently validated.
- Testing uses fictional sample data.
- Real-world detection accuracy has not yet been established.
- The prototype is not an emergency response or automatic reporting system.

## 8. Conclusion

The current NariRaksha prototype establishes a modular foundation for digital threat analysis and incident intelligence. Its architecture supports further research, testing and development toward a more comprehensive digital safety platform.

## 9. Architecture Flow Diagram
```mermaid
flowchart TD
    A["User / Reviewer"] --> B["Frontend Dashboard"]
    B <-->|"REST API - JSON"| C["FastAPI Backend"]

    C --> D["Threat Detection Module"]
    C --> E["Incident Correlation Module"]
    C --> F["Graph Engine"]

    G["Sample Incident Dataset"] --> E
    G --> F

    D --> H["Detection Results"]
    E --> I["Experimental Risk Score"]
    F --> J["Relationship Graph"]

    H --> K["Dashboard Visualizations"]
    I --> K
    J --> K

    L["Render Hosting"] -.-> B
    L -.-> C
```