# NariRaksha
### A Real-Time Cross-Platform Hybrid-Modal Threat Correlation Framework with a Unified Dynamic Risk Graph for Online Women Safety

## Overview

NariRaksha is an academic research and software prototype designed to demonstrate an approach for identifying and correlating online harassment-related incidents.

The system combines keyword-based message analysis, incident correlation, experimental risk scoring and graph-based visualization through a web dashboard.

Its goal is to demonstrate how multiple incident records can be organized and reviewed through a unified interface.

## Key Features

- **Message Threat Analysis:** Identifies selected threat-related keywords and patterns.
- **Incident Management:** Displays, searches and filters incident records.
- **Incident Details:** Provides detailed information for individual records.
- **Incident Correlation:** Groups related incidents using shared identifiers.
- **Unified Risk Graph:** Visualizes relationships among victims, actors, accounts and events.
- **Risk Trend Visualization:** Displays an illustrative trend based on incident categories.
- **Dashboard Analytics:** Shows incident statistics and experimental risk metrics.
- **CSV Export:** Allows incident records to be exported for analysis.

## Technology Stack

**Frontend**
- HTML
- CSS
- JavaScript
- SVG visualizations

**Backend**
- Python
- FastAPI
- Uvicorn

**Data Processing and Visualization**
- NetworkX
- Pandas
- Scikit-learn

## Project Structure

```text
NariRaksha/
│
├── backend/
│   ├── main.py
│   ├── detector.py
│   ├── correlation.py
│   └── graph_engine.py
│
├── frontend/
│   └── index.html
│
├── data/
│   └── sample_incidents.json
│
├── docs/
├── tests/
├── requirements.txt
└── README.md
```

## Running the Project Locally

1. Install Python and the required dependencies.
2. Open the project directory in VS Code.
3. Activate the project's virtual environment.
4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Navigate to the backend directory:

```bash
cd backend
```

6. Start the FastAPI server:

```bash
python -m uvicorn main:app --reload
```

7. Open the dashboard in a browser:

```text
http://127.0.0.1:8000/
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Current Implementation Status

The current prototype demonstrates:

- Working web dashboard and backend APIs.
- Keyword-based message detection.
- Synthetic incident records and correlation.
- Graph-based relationship visualization.
- Incident filtering, details and CSV export.
- Experimental risk analytics.

## Research and Evaluation

The current implementation uses synthetic incident records for controlled demonstration and simulation.

The risk scores and category mappings are experimental. They should not be interpreted as validated real-world threat predictions or legal severity classifications.

## Limitations and Future Scope

Future development may include:

- Secure database integration.
- Authentication and role-based access control.
- Improved and independently validated detection models.
- Privacy-preserving and consent-based data integration.
- Secure cloud deployment.
- Responsive mobile interface and a dedicated mobile application.
- Human-reviewed incident escalation workflows.

## Important Disclaimer

NariRaksha is currently an academic research prototype. It is not a production-ready emergency response or surveillance system.

Testing should use synthetic or appropriately consented data. Any real-world deployment would require security, privacy, legal and independent validation reviews.

## Authors

- Mohini Sharma
- Arshil Noor
- Javed Wasim