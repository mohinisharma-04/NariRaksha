# Research-to-Implementation Mapping

## Project
NariRaksha – A Real-Time Cross-Platform Hybrid-Modal Threat Correlation Framework

## 1. Purpose

This document maps the seven architectural modules proposed in the research paper to their current implementation status in the NariRaksha prototype.

## 2. Module-wise Mapping

| Research Module | Proposed Function | Current Implementation | Pending Work |
|---|---|---|---|
| Input Ingestion | Collect text, images, videos, profiles and incident data | Sample incident data and text input API are implemented | Multi-platform and multi-modal ingestion |
| Multi-Modal Detection | Detect abusive text, image misuse, deepfakes, fake profiles and data leaks | Rule-based text detection for threats, harassment and blackmail | Image, video, deepfake, fake-profile and leak detection |
| Threat Correlation Engine | Connect related incidents using entities, relationships and time patterns | Basic correlation using victim ID, event count, confidence and categories | Advanced entity resolution, temporal analysis and behavioural correlation |
| Unified Dynamic Risk Graph | Represent victims, actors, accounts and incidents as connected entities | Basic graph using NetworkX with victim, actor, account and event nodes | Complete dynamic graph with typed relationships |
| Risk Scoring and Response | Calculate risk levels and support alerts and response recommendations | Experimental risk score and risk-level display | Research-based feature vector, trained scoring model and response workflow |
| Continuous Learning | Improve detection and scoring using confirmed incidents and feedback | Not implemented | Feedback pipeline, model updates and evaluation |
| Stakeholder Interface | Provide role-based information to users, institutions and other stakeholders | Single web dashboard prototype | Role-based access and stakeholder-specific interfaces |

## 3. Current Prototype Components

- Frontend: Interactive web dashboard
- Backend: FastAPI REST API
- Detection: Rule-based text detector
- Correlation: Basic incident correlation engine
- Graph: NetworkX-based relationship graph
- Data: Fictional sample incidents
- Deployment: Render

## 4. Current Verification

The following prototype functions have been tested:

- Dashboard loading and mobile access
- Incident listing and filtering
- Search and incident details
- CSV export
- Text analysis through API
- Incident correlation
- Graph generation
- Dashboard summary API
- Health-check endpoint

## 5. Research and Prototype Limitations

The current prototype is an early implementation of the proposed framework.

- It currently uses fictional sample incidents.
- Text detection is rule-based, not a trained AI model.
- Confidence values are experimental and not calibrated probabilities.
- The current risk score is not the complete research-paper scoring model.
- Image, video, deepfake and fake-profile detection are not implemented.
- Real-world effectiveness has not yet been established.

The performance metrics reported in the research paper are based on controlled simulation and must not be presented as measured performance of this deployed prototype.

## 6. Future Implementation Roadmap

1. Improve input ingestion.
2. Develop advanced multi-modal detection.
3. Implement entity resolution and temporal correlation.
4. Expand the unified dynamic risk graph.
5. Implement and evaluate the research-based risk-scoring model.
6. Add evidence-pack generation and human review.
7. Develop privacy-aware stakeholder interfaces.
8. Conduct ethical testing and validation using appropriate data.

## 7. Conclusion

The current NariRaksha prototype establishes the initial technical foundation for the proposed research framework. It demonstrates the basic workflow of text analysis, incident correlation, graph generation, risk visualization and dashboard-based monitoring.

Further development and validation are required before the system can be considered a complete real-world safety solution.