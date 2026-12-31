# NariRaksha API Documentation

## 1. Overview

NariRaksha provides REST API endpoints for hybrid message detection, incident correlation, graph analysis, user authentication, private incident management, evidence management and report generation.

**Base URL (Production):**

```text
https://nariraksha.onrender.com
```

**Local URL:**

```text
http://127.0.0.1:8000
```

**Interactive API Documentation:**

```text
/docs
```

**API Framework:** FastAPI

**Request Format:** JSON (where applicable)

---

## 2. General Endpoints

### GET `/api`

Returns basic API information.

**Example Response:**

```json
{
  "project": "NariRaksha",
  "message": "Backend is running successfully!"
}
```

### GET `/health`

Checks backend availability.

**Example Response:**

```json
{
  "status": "healthy",
  "system": "NariRaksha"
}
```

---

## 3. Hybrid Message Analysis

### POST `/analyze`

Analyses a message using Machine Learning and rule-based detection.

**Request Body:**

```json
{
  "message": "Someone is threatening me online"
}
```

**Processing:**

1. Validates the message.
2. Runs the rule-based detector.
3. Runs the ML classifier.
4. Uses ML categories when available.
5. Uses rule-based categories as fallback.
6. Assigns an experimental risk level.

**Response Structure:**

```json
{
  "message": "Example message",
  "analysis": {
    "detected": true,
    "categories": ["threat"],
    "risk_level": "high",
    "detection_method": "machine_learning",
    "rule_based": {},
    "machine_learning": {},
    "model": "Hybrid Rule-Based + TF-IDF Logistic Regression"
  }
}
```

**Validation:**
- Maximum message length: 5000 characters.
- Empty messages are rejected.

---

## 4. Model Evaluation

### GET `/model/evaluation`

Returns model evaluation metrics.

Evaluation includes:
- Accuracy
- Precision
- Recall
- F1-score
- Category-wise performance

Evaluation results are experimental and depend on the configured evaluation dataset.

---

## 5. Incident Management

### GET `/incidents`

Retrieves synthetic incident records.

### GET `/incidents/correlate`

Analyses relationships between incidents using shared identifiers.

### GET `/incidents/repeated-entities`

Identifies repeated actor and account identifiers.

### GET `/graph`

Returns the graph analysis summary.

### GET `/dashboard/summary`

Returns:
- Total incidents
- Risk analysis
- Total graph nodes
- Total graph edges
- Connected components

---

## 6. Authentication

Authentication endpoints support user registration, login, session verification and logout.

### POST `/auth/register`

Registers a new user.

**Request fields:** Refer to the current FastAPI schema in `/docs`.

### POST `/auth/login`

Authenticates an existing user.

**Request fields:** Refer to the current FastAPI schema in `/docs`.

Successful login returns an authentication token.

Use the returned token in protected endpoint requests.

**Authorization Header:**

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Never publish or share an actual access token.

### GET `/auth/me`

Returns information about the currently authenticated user.

**Authentication:** Required.

### POST `/auth/logout`

Ends the authenticated session.

**Authentication:** Required.

---

## 7. Private Incident Management

All `/my/` endpoints require valid authentication.

### POST `/my/analyze`

Analyses a message and optionally saves the result to the authenticated user's incident records.

The exact request fields are defined by the FastAPI schema in `/docs`.

### GET `/my/incidents`

Retrieves incidents belonging to the authenticated user.

### DELETE `/my/incidents/{incident_id}`

Deletes an incident belonging to the authenticated user.

### GET `/my/dashboard/summary`

Returns a summary of the authenticated user's saved incidents.

**Privacy:** User-specific ownership checks prevent access to another user's private incident records.

---

## 8. Evidence Management

Evidence endpoints are provided through the evidence router.

They support evidence upload, listing, downloading and integrity verification.

The exact endpoint paths and request fields should be checked in `/docs`.

### Security Measures

- File extension validation.
- MIME-type validation.
- File signature validation.
- File size restriction.
- SHA-256 integrity verification.
- User ownership verification.
- Protected evidence downloads.

Supported file types in the current implementation:

- JPG / JPEG
- PNG
- WEBP
- PDF
- DOC / DOCX
- TXT

Maximum upload size: 10 MB.

---

## 9. Report Generation

### GET `/reports/{event_id}`

Generates an individual incident report.

### GET `/reports/{event_id}/json`

Downloads the report in JSON format.

### GET `/reports/{event_id}/csv`

Downloads the report in CSV format.

### GET `/reports/{event_id}/pdf`

Downloads the report in PDF format.

Unknown event IDs return a 404 response.

---

## 10. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created |
| 400 | Invalid request |
| 401 | Authentication required or invalid |
| 403 | Access forbidden |
| 404 | Resource not found |
| 409 | Conflict or integrity validation failure |
| 413 | Request or file too large |
| 415 | Unsupported media type |
| 422 | Request validation failed |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

Actual status codes depend on the endpoint and validation conditions.

---

## 11. API Testing

Use FastAPI Swagger UI:

```text
https://nariraksha.onrender.com/docs
```

For local development:

```text
http://127.0.0.1:8000/docs
```

Swagger UI supports:
- Request execution.
- JSON request submission.
- Response inspection.
- Authentication through the Authorize interface.
- File upload and download where supported.

---

## 12. Security Notes

- Never expose authentication tokens.
- Do not commit private databases or uploaded evidence.
- Use synthetic or appropriately consented test data.
- Production deployment requires persistent database and file storage.
- Conduct an independent security assessment before real-world deployment.

---

## 13. Disclaimer

NariRaksha is an academic research prototype.

Detection results and risk classifications are experimental and must not be treated as definitive legal, emergency or safety assessments.

**Project:** NariRaksha  
**Repository:** https://github.com/mohinisharma-04/NariRaksha  
**Live API:** https://nariraksha.onrender.com  
**Documentation:** https://nariraksha.onrender.com/docs