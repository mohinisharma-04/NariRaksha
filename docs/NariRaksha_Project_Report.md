# NariRaksha
## A Hybrid Machine Learning and Rule-Based Framework for Online Women Safety Incident Detection and Correlation

**Project Report**

**Authors:** Mohini Sharma, Arshil Noor, Javed Wasim  
**Institution:** Mangalayatan University, Aligarh  
**Project Type:** Academic Research and Software Prototype

---

## Abstract

NariRaksha is an academic research and software prototype designed to demonstrate an approach for detecting and correlating online harassment-related incidents.

The system combines machine learning-based text classification, rule-based pattern detection, experimental risk assessment, incident correlation, and graph-based visualization. It uses TF-IDF feature extraction and Logistic Regression through a One-vs-Rest classification approach to identify multiple categories of potentially harmful messages.

A FastAPI backend provides analysis and incident-management APIs, while a web dashboard presents detection results, incident information, and graph-based relationships.

The prototype also includes exploratory model evaluation and JSON, CSV, and PDF report generation. Its purpose is to demonstrate a technical framework for research and experimentation, rather than provide a production-ready safety or emergency response service.

## 1. Introduction

The increasing use of digital communication platforms has created new challenges related to online harassment, threats, impersonation, stalking, blackmail, and privacy violations.

Identifying potentially harmful messages and understanding connections between multiple incidents can be technically challenging.

NariRaksha explores a hybrid approach that combines machine learning and rule-based detection with graph-based incident correlation.

The system is designed to analyze text inputs, classify relevant categories, assign experimental risk levels, and represent relationships between reported incidents and entities.

## 2. Problem Statement

Traditional keyword-based detection systems may fail to identify variations in language, context, and indirect expressions.

Additionally, analyzing individual messages separately may not reveal relationships between multiple incidents involving repeated entities.

The project explores the following challenges:

- Identifying multiple categories of online harassment-related messages.
- Combining machine learning and rule-based detection.
- Assigning experimental risk levels to detected categories.
- Identifying repeated entities across incident records.
- Visualizing relationships through graph structures.
- Presenting analysis results through a unified dashboard.

## 3. Objectives

1. Develop a hybrid text-detection framework.
2. Implement machine learning-based text classification.
3. Integrate rule-based fallback detection.
4. Support multiple detection categories.
5. Implement experimental risk assessment.
6. Correlate incident records and repeated entities.
7. Visualize incident relationships using NetworkX.
8. Provide dashboard-based analysis and report exports.
9. Evaluate system behaviour using exploratory test data.

## 4. Proposed System

NariRaksha consists of the following major modules:

### 4.1 Frontend Dashboard

The web interface provides access to message analysis, incident information, graph visualization, dashboard statistics, and report exports.

### 4.2 FastAPI Backend

The backend handles API requests and connects the detection, incident correlation, graph, evaluation, and reporting modules.

### 4.3 Machine Learning Detection

The machine learning component uses:

- TF-IDF vectorization.
- Character n-gram features.
- One-vs-Rest classification.
- Logistic Regression.

The model predicts categories from the supported classification labels.

### 4.4 Rule-Based Detection

A rule-based engine uses predefined regular-expression patterns to identify potentially harmful language.

It acts as a fallback when the machine learning component does not return a detected category.

### 4.5 Risk Assessment

The system assigns experimental risk levels based on detected categories:

- High: threat, blackmail, privacy violation.
- Medium: harassment, stalking, impersonation.
- Low: no detected category or other cases.

These levels are prototype classifications, not verified real-world threat assessments.

### 4.6 Incident Correlation

Incident records are processed to identify relationships and repeated entities.

### 4.7 Graph Visualization

NetworkX is used to represent relationships between incident records and associated entities.

### 4.8 Report Generation

The backend supports JSON, CSV, and PDF report generation.

## 5. System Architecture

The system follows a modular architecture:

1. User interacts with the web dashboard.
2. Dashboard sends requests to the FastAPI backend.
3. Backend forwards text to the detection modules.
4. ML and rule-based components produce detection outputs.
5. Decision logic selects the resulting categories.
6. Risk assessment assigns an experimental risk level.
7. Incident-management modules correlate incident records.
8. NetworkX generates graph-based relationships.
9. Results are returned to the dashboard.
10. Reports can be exported in supported formats.

Refer to `architecture.md` for the system architecture diagram.

## 6. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, SVG |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| Machine Learning | Scikit-learn |
| Feature Extraction | TF-IDF |
| Classification | Logistic Regression |
| Graph Processing | NetworkX |
| Data Processing | Pandas |
| PDF Reports | ReportLab |
| Testing | Pytest |
| Deployment | Render |
| Version Control | Git and GitHub |

## 7. Detection Categories

The prototype supports seven categories:

1. Threat
2. Harassment
3. Blackmail
4. Stalking
5. Impersonation
6. Privacy Violation
7. Normal

The model supports multi-label classification, allowing more than one category to be returned for a message.

## 8. Dataset and Methodology

The training dataset contains 182 records.

It includes 158 reconstructed original examples and 24 additional multi-label examples.

The dataset is used for experimental model development and classification.

The evaluation also uses 50 manually prepared samples. These samples were used during development and tuning, so the results should not be interpreted as an untouched independent benchmark.

### Machine Learning Workflow

1. Load the training dataset.
2. Extract text and category labels.
3. Convert text into TF-IDF features.
4. Train the One-vs-Rest Logistic Regression classifier.
5. Save the trained model.
6. Load the model during prediction.
7. Generate category scores.
8. Apply the configured classification threshold.


## 9. Experimental Evaluation

The NariRaksha machine learning classifier was evaluated using a fixed test dataset containing 50 manually prepared samples. The model was trained using 182 training samples.

### Overall Evaluation Metrics

| Metric | Result |
|---|---:|
| Accuracy (subset accuracy) | 74.00% |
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

The results show variation in classification performance across categories. Threat detection requires further improvement, while stalking and impersonation achieved 100% recall on this test dataset.

### Evaluation Methodology and Limitations

The evaluation used a fixed CSV test dataset containing 50 samples, separate from the 182 training records. An exact text-duplicate check found zero matching messages between the two files.

However, this check does not establish semantic independence or eliminate possible similarities in wording and patterns. The dataset is small and manually prepared; therefore, these results should be treated as experimental findings rather than evidence of real-world detection reliability or generalization.

The evaluation metrics describe the machine learning classifier and should not be interpreted as a separate benchmark of the complete hybrid detection system.

### Evaluation Graphs

The following graphs illustrate the evaluation results:

- `reports/detection_performance.png`
- `reports/category_wise_recall.png`


## 10. API Implementation

The backend provides the following major endpoints:

| Endpoint | Purpose |
|---|---|
| `/health` | Health status |
| `/api` | API information |
| `/analyze` | Message analysis |
| `/model/evaluation` | Evaluation results |
| `/incidents` | Incident records |
| `/incidents/correlate` | Incident correlation |
| `/incidents/repeated-entities` | Repeated entity analysis |
| `/graph` | Graph information |
| `/dashboard/summary` | Dashboard statistics |
| `/reports/{event_id}` | Report information |
| `/reports/{event_id}/json` | JSON export |
| `/reports/{event_id}/csv` | CSV export |
| `/reports/{event_id}/pdf` | PDF export |

## 11. Testing and Deployment

The project includes automated backend tests using Pytest.

During the documented development stage:

- 7 automated tests passed.
- Four additional local API scenarios were checked.
- Three live API scenarios were checked successfully.
- The application was deployed using Render.

These checks demonstrate that the tested prototype functions worked in the tested scenarios. They do not establish production-level reliability.

**Live Application:** https://nariraksha.onrender.com  
**API Documentation:** https://nariraksha.onrender.com/docs

## 12. Limitations

The current prototype has several limitations:

- The training and evaluation datasets are limited in size.
- The evaluation samples are manually prepared and not representative of real-world usage.
- Model scores are not calibrated probabilities.
- Rule-based patterns may miss language variations and context.
- Detection may produce false positives and false negatives.
- Risk levels are experimental classifications.
- The prototype does not provide verified emergency response or real-time monitoring across external platforms.
- Further privacy, security, fairness, and reliability testing is required.

## 13. Future Scope

Possible future improvements include:

1. Expanding and independently validating multilingual datasets.
2. Improving contextual language understanding.
3. Evaluating additional classification algorithms.
4. Adding carefully validated image and other modality analysis.
5. Improving incident correlation.
6. Introducing stronger privacy and access controls.
7. Conducting independent performance and robustness testing.
8. Improving dashboard accessibility and usability.

## 14. Conclusion

NariRaksha demonstrates a modular approach to online safety incident analysis by combining machine learning, rule-based detection, experimental risk assessment, incident correlation, and graph visualization.

The exploratory results show that the hybrid approach performed better than the individual ML-only and rule-based approaches on the manually prepared evaluation samples used during development.

The project provides a foundation for further academic research and experimentation. Additional independent evaluation, broader datasets, and extensive safety and reliability testing are necessary before any real-world deployment.

## 15. References

1. Scikit-learn Documentation — https://scikit-learn.org/
2. FastAPI Documentation — https://fastapi.tiangolo.com/
3. NetworkX Documentation — https://networkx.org/documentation/stable/
4. Pandas Documentation — https://pandas.pydata.org/docs/
5. Matplotlib Documentation — https://matplotlib.org/stable/
6. Python Documentation — https://docs.python.org/3/

---

**Project:** NariRaksha  
**Authors:** Mohini Sharma, Arshil Noor, Javed Wasim  
**Institution:** Mangalayatan University, Aligarh
