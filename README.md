# NariRaksha

### A Hybrid Machine Learning and Rule-Based Framework for Online Safety Incident Detection, Correlation and Risk Graph Analysis

<p align="center">

**Research Prototype | FastAPI | Machine Learning | NetworkX**

[Live Application](https://nariraksha.onrender.com/) · [API Documentation](https://nariraksha.onrender.com/docs) · [GitHub Repository](https://github.com/mohinisharma-04/NariRaksha)

</p>

---

## Overview

NariRaksha is an academic research and software prototype designed to demonstrate a hybrid approach to identifying, analysing and correlating online harassment-related incidents.

The framework combines TF-IDF-based Machine Learning, Logistic Regression, rule-based pattern detection, incident correlation and graph-based relationship analysis.

It provides a unified web dashboard for message analysis, incident exploration, relationship visualization, report generation, user authentication and private incident management.

NariRaksha aims to demonstrate how multiple analytical signals and incident records can be organized into a structured framework for online safety research.

## Key Features

### 1. Hybrid Message Detection
- TF-IDF-based text feature extraction.
- Logistic Regression classification.
- Rule-based pattern matching.
- ML-first detection with rule-based fallback.
- Multi-category detection.
- Experimental risk-level classification.

### 2. Incident Management
- Incident listing and exploration.
- Incident search and filtering.
- Individual incident details.
- Synthetic incident dataset.
- Private user incident storage.
- User-specific incident retrieval and deletion.

### 3. User Authentication
- User registration and login.
- Password hashing using PBKDF2-HMAC-SHA256.
- Salt-based password storage.
- Bearer-token authentication.
- Hashed session-token storage.
- Session expiration and logout.
- Authentication rate limiting.
- User ownership checks for private incident records.

### 4. Evidence Management
- Evidence upload and retrieval.
- File-type and MIME validation.
- File signature validation.
- File size restrictions.
- SHA-256 integrity verification.
- User ownership validation.
- Protected evidence downloads.

### 5. Incident Correlation
- Correlation using shared identifiers.
- Repeated actor identification.
- Repeated account identification.
- Related incident analysis.

### 6. Unified Dynamic Risk Graph
- Graph construction using NetworkX.
- Relationship visualization.
- Nodes representing relevant entities and incidents.
- Graph summary and connected-component analysis.

### 7. Dashboard Analytics
- Incident statistics.
- Risk analysis summaries.
- Category-based visualization.
- Interactive incident exploration.
- User-specific dashboard summaries.

### 8. Report Generation
- Individual incident reports.
- JSON report export.
- CSV report export.
- PDF report generation.

### 9. Model Evaluation
- Model evaluation endpoint.
- Independent exploratory robustness testing.
- ML-only, rule-only and combined strategy comparison.
- Precision, recall, F1-score and accuracy analysis.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, SVG |
| Backend | Python, FastAPI, Uvicorn |
| Validation | Pydantic |
| Machine Learning | Scikit-learn, TF-IDF, Logistic Regression |
| Data Processing | Pandas, Joblib |
| Graph Analysis | NetworkX |
| Authentication | PBKDF2-HMAC-SHA256, SQLite |
| Evidence Security | SHA-256, MIME and file signature validation |
| Report Generation | ReportLab, JSON, CSV |
| Testing | Pytest, FastAPI TestClient |
| Version Control | Git, GitHub |
| Deployment | Render |

## Detection Architecture

NariRaksha uses a hybrid detection architecture.

1. User submits a message.
2. The message is processed by the Machine Learning classifier and rule-based detector.
3. If ML identifies one or more categories, those categories are used.
4. If ML returns no category, the rule-based detector acts as a fallback.
5. The system assigns an experimental risk level based on detected categories.
6. The API returns the analysis and individual detector outputs.

### Supported Categories

- Threat
- Harassment
- Blackmail
- Stalking
- Impersonation
- Privacy Violation
- Normal

### Machine Learning Methodology

The current classifier uses:

- TF-IDF character n-gram features.
- One-vs-Rest classification.
- Logistic Regression.
- Multi-label category prediction.

The training dataset contains 182 records, including 158 reconstructed original examples and 24 additional multi-label examples.

## Evaluation

The machine learning classifier was evaluated using a fixed test dataset containing 50 manually prepared samples across seven categories.

The model was trained using 182 training samples.

### Overall Evaluation Metrics

| Metric | Result |
|---|---:|
| Accuracy | 74.00% |
| Micro Precision | 82.35% |
| Micro Recall | 84.00% |
| Micro F1-score | 83.17% |

### Category-wise Recall

| Category | Recall |
|---|---:|
| Threat | 42.86% |
| Harassment | 85.71% |
| Blackmail | 85.71% |
| Stalking | 100.00% |
| Impersonation | 100.00% |
| Privacy Violation | 100.00% |
| Normal | 75.00% |

### Evaluation Limitations

The test dataset is separate from the training dataset, with zero exact duplicate messages found during comparison. However, semantic similarity and broader dataset independence have not been fully established.

These results are experimental findings on a small, manually prepared dataset. They do not establish real-world detection reliability or generalization.

The metrics describe the machine learning classifier, not a separate benchmark of the complete hybrid system.

### Evaluation Graphs

- `reports/detection_performance.png`
- `reports/category_wise_recall.png`

## API Endpoints

### General and Analysis

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api` | API information |
| GET | `/health` | Health check |
| POST | `/analyze` | Hybrid message analysis |
| GET | `/model/evaluation` | Model evaluation |

### Incident Analysis

| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents` | Retrieve synthetic incidents |
| GET | `/incidents/correlate` | Correlate incidents |
| GET | `/incidents/repeated-entities` | Identify repeated entities |
| GET | `/graph` | Graph summary |
| GET | `/dashboard/summary` | Dashboard analytics |

### Authentication and Private Incidents

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | User login |
| GET | `/auth/me` | Retrieve authenticated user |
| POST | `/auth/logout` | End authenticated session |
| POST | `/my/analyze` | Analyse and optionally save a private incident |
| GET | `/my/incidents` | Retrieve user's incidents |
| DELETE | `/my/incidents/{incident_id}` | Delete an owned incident |
| GET | `/my/dashboard/summary` | User-specific dashboard summary |

### Reports

| Method | Endpoint | Description |
|---|---|---|
| GET | `/reports/{event_id}` | Incident report |
| GET | `/reports/{event_id}/json` | JSON report |
| GET | `/reports/{event_id}/csv` | CSV report |
| GET | `/reports/{event_id}/pdf` | PDF report |

Evidence management routes are available through the interactive API documentation.

**Complete API reference:** `/docs`

## Project Structure

```text
NariRaksha/
│
├── backend/
│   ├── main.py
│   ├── auth.py
│   ├── evidence.py
│   ├── detector.py
│   ├── nlp_engine.py
│   ├── model_evaluation.py
│   ├── dataset_audit.py
│   ├── independent_robustness_test.py
│   ├── robustness_test.py
│   ├── correlation.py
│   ├── graph_engine.py
│   └── report_engine.py
│
├── frontend/
│   ├── index.html
│   ├── auth.html
│   └── user-dashboard.html
│
├── data/
│   ├── sample_incidents.json
│   ├── threat_training.csv
│   ├── independent_test.csv
│   ├── model_test.csv
│   └── robustness_test.csv
│
├── models/
│   ├── threat_model.joblib
│   └── threat_model_backup.joblib
│
├── reports/
│   ├── model_evaluation.json
│   ├── robustness_test.json
│   └── independent_robustness_test.json
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

Private runtime data, including the SQLite user database and uploaded evidence, is excluded from version control.

## Running Locally

### 1. Clone the Repository

```bash
git clone https://github.com/mohinisharma-04/NariRaksha.git
cd NariRaksha
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the Backend

```powershell
cd backend
python -m uvicorn main:app --reload
```

### 6. Open the Application

| Resource | Local URL |
|---|---|
| Dashboard | http://127.0.0.1:8000/ |
| API Information | http://127.0.0.1:8000/api |
| Health Check | http://127.0.0.1:8000/health |
| API Documentation | http://127.0.0.1:8000/docs |

## Testing

Run the API tests from the project root:

```bash
python -m pytest tests -v
```

The current API test suite contains seven tests, all of which passed during the latest local verification.

## Live Deployment

**Live Application:** https://nariraksha.onrender.com/

**Health Endpoint:** https://nariraksha.onrender.com/health

**API Documentation:** https://nariraksha.onrender.com/docs

**GitHub Repository:** https://github.com/mohinisharma-04/NariRaksha

The application is deployed on Render with automatic deployment from the GitHub `main` branch.

The current deployment uses a free instance, which may spin down after inactivity and cause delays on the next request.

**Data persistence note:** The current implementation uses SQLite and local file storage. Render's free instance does not provide guaranteed persistent local storage. A persistent database and persistent file-storage solution should be configured before relying on deployed user records or uploaded evidence for long-term retention.

## Security and Privacy

NariRaksha incorporates several application-level security measures:

- Password hashing with PBKDF2-HMAC-SHA256.
- Salt-based password storage.
- Hashed authentication tokens.
- Session expiration and logout.
- Authentication rate limiting.
- User-specific incident ownership checks.
- Evidence file validation.
- SHA-256 evidence integrity verification.
- Private database and evidence exclusions in `.gitignore`.

These controls are part of the research prototype and do not replace a complete production security audit.

## Limitations and Future Scope

- Larger and independently collected datasets.
- Improved multilingual detection.
- Better handling of contextual and ambiguous messages.
- Independent model validation.
- Persistent managed database integration.
- Durable evidence file storage.
- Further security assessment.
- Privacy-preserving data integration.
- Human-reviewed incident escalation workflows.
- Further mobile responsiveness improvements.

## Important Disclaimer

NariRaksha is an academic research prototype and is not a production-ready emergency response, legal assessment or surveillance system.

Its detection outputs and risk classifications are experimental and may contain false positives and false negatives.

Testing should use synthetic or appropriately consented data. Real-world deployment would require independent validation, security assessment, privacy safeguards, durable data storage and legal review.

## Authors

- Mohini Sharma
- Arshil Noor
- Javed Wasim

---

**NariRaksha — An Academic Research Prototype for Online Safety Analysis.**