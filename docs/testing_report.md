# NariRaksha – Testing & Validation Report

## 1. Dashboard Testing

| Test | Expected Result | Actual Result |
|---|---|---|
| Dashboard loading | Dashboard opens successfully | Passed |
| Incident records | 5 sample incidents displayed | Passed |
| Graph visualization | Nodes and edges displayed | Passed |
| Mobile accessibility | Dashboard opens on mobile | Passed |
| Search and filters | Relevant records filtered | Passed |
| CSV export | Incident data exported | Passed |

## 2. Backend API Testing

| Endpoint / Test | Actual Result | Status |
|---|---|---|
| `/health` | `{"status":"healthy"}` | Passed |
| `/docs` | API documentation opened | Passed |
| `/incidents` | 5 sample records returned | Passed |
| `/graph` | 12 nodes and 14 edges returned | Passed |
| `/dashboard/summary` | Dashboard summary returned | Passed |
| Normal message analysis | `detected: false`, risk level low | Passed |

## 3. Local Message Detection Testing

- Normal test message: No suspicious pattern detected.
- Simulated harassment/threat message: Suspicious pattern detected.

Note: The harassment test was performed on the local prototype. The live deployment's normal-message test was also performed successfully.

## 4. Validation Limitations

- Testing used fictional sample incident records.
- Detection is based on predefined keyword patterns.
- Confidence scores are not calibrated probabilities.
- Risk scores are experimental and not independently validated.
- Real-world effectiveness has not yet been established.

## 5. Conclusion

The NariRaksha prototype has been deployed successfully as a web application. Its dashboard, backend APIs, incident correlation and graph visualization have been tested using sample data.