
# NariRaksha – System Architecture

## Architecture Diagram

```mermaid
flowchart TD
    A["User"] --> B["Web Dashboard"]
    B --> C["FastAPI Backend"]

    C --> D["Text Analysis API"]
    D --> E["ML Detection Engine"]
    D --> F["Rule-Based Detection Engine"]

    E --> G["Detection Decision Logic"]
    F --> G

    G --> H["Category and Risk Assessment"]
    H --> I["Analysis Result"]

    C --> J["Incident Management"]
    J --> K["Incident Correlation"]
    K --> L["Repeated Entity Detection"]
    L --> M["NetworkX Risk Graph"]

    C --> N["Model Evaluation"]
    N --> O["Evaluation Metrics"]

    C --> P["Report Generation"]
    P --> Q["JSON / CSV / PDF Reports"]

    I --> B
    M --> B
    O --> B
    Q --> B

    R["Training Dataset"] --> E
    S["Trained ML Model"] --> E
    T["Incident Dataset"] --> J
```

## Architecture Components

1. **Frontend:** Displays the dashboard, analysis results, incident information and graph visualizations.
2. **FastAPI Backend:** Handles API requests and connects the system modules.
3. **ML Detection Engine:** Uses TF-IDF and Logistic Regression for text classification.
4. **Rule-Based Detection:** Uses predefined patterns to identify threat-related messages when ML does not detect a category.
5. **Risk Assessment:** Assigns risk levels based on detected categories.
6. **Incident Correlation:** Identifies relationships and repeated entities across incident records.
7. **Dynamic Risk Graph:** Uses NetworkX to represent connected entities and incidents.
8. **Model Evaluation:** Displays experimental model evaluation results.
9. **Report Generation:** Supports JSON, CSV and PDF report exports.

## Architecture Note

NariRaksha is an academic research prototype. Its detection and risk-scoring outputs are experimental and should not be treated as verified real-world threat assessments.
