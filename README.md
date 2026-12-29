# NariRaksha

### A Hybrid Machine Learning and Rule-Based Framework for Online Safety Incident Detection, Correlation and Risk Graph Analysis

## Overview

NariRaksha is an academic research and software prototype designed to demonstrate a hybrid approach to identifying, analysing and correlating online harassment-related incidents.

The system combines TF-IDF-based Machine Learning, Logistic Regression, rule-based pattern detection, incident correlation and graph-based relationship analysis.

It provides a unified web dashboard for message analysis, incident exploration, relationship visualization and report generation.

NariRaksha aims to demonstrate how multiple signals and incident records can be organized into a structured analytical framework for online safety research.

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

### 3. Incident Correlation
- Correlation using shared identifiers.
- Repeated actor identification.
- Repeated account identification.
- Related incident analysis.

### 4. Unified Dynamic Risk Graph
- Graph construction using NetworkX.
- Relationship visualization.
- Nodes representing relevant entities and incidents.
- Graph summary and connected-component analysis.

### 5. Dashboard Analytics
- Incident statistics.
- Risk analysis summaries.
- Category-based visualization.
- Interactive incident exploration.

### 6. Report Generation
- Individual incident reports.
- JSON report export.
- CSV report export.
- PDF report generation.

### 7. Model Evaluation
- Model evaluation endpoint.
- Independent exploratory robustness testing.
- ML-only, rule-only and combined strategy comparison.
- Precision, recall, F1-score and accuracy analysis.

## Technology Stack

**Frontend**
- HTML5
- CSS3
- JavaScript
- SVG visualizations

**Backend**
- Python
- FastAPI
- Uvicorn
- Pydantic

**Machine Learning and Data Processing**
- Scikit-learn
- TF-IDF Vectorizer
- Logistic Regression
- Pandas
- Joblib

**Graph Analysis**
- NetworkX

**Report Generation**
- ReportLab
- JSON
- CSV

**Testing and Deployment**
- Pytest
- FastAPI TestClient
- Git
- GitHub
- Render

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

The machine learning classifier was evaluated using a fixed test dataset containing 50 manually prepared samples across seven categories. The model was trained using 182 training samples.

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

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api` | API information |
| GET | `/health` | Health check |
| POST | `/analyze` | Hybrid message analysis |
| GET | `/model/evaluation` | Model evaluation |
| GET | `/incidents` | Retrieve incidents |
| GET | `/incidents/correlate` | Correlate incidents |
| GET | `/incidents/repeated-entities` | Identify repeated entities |
| GET | `/graph` | Graph summary |
| GET | `/dashboard/summary` | Dashboard analytics |
| GET | `/reports/{event_id}` | Incident report |
| GET | `/reports/{event_id}/json` | JSON report |
| GET | `/reports/{event_id}/csv` | CSV report |
| GET | `/reports/{event_id}/pdf` | PDF report |

## Project Structure

```text
NariRaksha/
│
├── backend/
│   ├── main.py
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
│   └── index.html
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
├── requirements.txt
└── README.md
```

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

Dashboard:

```text
http://127.0.0.1:8000/
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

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

## Limitations and Future Scope

- Larger and independently collected datasets.
- Improved multilingual detection.
- Better handling of contextual and ambiguous messages.
- Independent model validation.
- Secure database integration.
- Authentication and role-based access control.
- Privacy-preserving data integration.
- Human-reviewed incident escalation workflows.
- Further mobile responsiveness improvements.

## Important Disclaimer

NariRaksha is an academic research prototype and is not a production-ready emergency response, legal assessment or surveillance system.

Its detection outputs and risk classifications are experimental and may contain false positives and false negatives.

Testing should use synthetic or appropriately consented data. Real-world deployment would require independent validation, security assessment, privacy safeguards and legal review.

## Authors

- Mohini Sharma
- Arshil Noor
- Javed Wasim
