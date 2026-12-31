# NariRaksha Deployment Guide

## 1. Overview

This guide explains how to run NariRaksha locally and deploy the application using GitHub and Render.

**Project Repository:** https://github.com/mohinisharma-04/NariRaksha

**Live Application:** https://nariraksha.onrender.com

**Health Check:** https://nariraksha.onrender.com/health

**API Documentation:** https://nariraksha.onrender.com/docs

## 2. Prerequisites

Install the following software:

- Python 3.10 or later (use a version compatible with the installed dependencies).
- Git.
- A code editor such as Visual Studio Code.
- A GitHub account.
- A Render account for cloud deployment.

## 3. Local Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/mohinisharma-04/NariRaksha.git
cd NariRaksha
```

### Step 2: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start the Backend

```powershell
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Step 5: Open the Application

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## 4. Environment Configuration

If the application requires environment variables, configure them through the deployment environment.

Do not commit `.env` files, passwords, secret keys, authentication tokens or other credentials to GitHub.

Use Render environment settings for deployment secrets.

Refer to the application code for the exact environment variable names required by the current version.

## 5. GitHub Deployment Workflow

After making code changes:

```bash
git status
git add .
git commit -m "Describe your changes"
git push origin main
```

Pushing changes to the connected GitHub branch can trigger an automatic Render deployment.

Before staging files, verify that private databases, uploaded evidence, environment files and other sensitive data are excluded.

## 6. Render Deployment

### Deployment Configuration

Configure the Render Web Service with:

| Setting | Value |
|---|---|
| Runtime | Python |
| Branch | main |
| Root Directory | backend |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

Ensure the Render service uses a Python version compatible with the project dependencies.

### Deployment Steps

1. Sign in to Render.
2. Connect the NariRaksha GitHub repository.
3. Create a Web Service.
4. Configure the deployment settings above.
5. Add required environment variables.
6. Start deployment.
7. Check the deployment logs for errors.
8. Verify the health endpoint.

## 7. Deployment Verification

Open:

https://nariraksha.onrender.com/health

Expected response:

```json
{
  "status": "healthy",
  "system": "NariRaksha"
}
```

Also verify that the Swagger documentation is accessible:

https://nariraksha.onrender.com/docs

## 8. Storage and Persistence Considerations

The current deployment uses local application storage for SQLite databases and uploaded evidence.

Render free instances do not guarantee persistence of local files across service replacement or other lifecycle events.

For reliable long-term storage, configure:

- A persistent managed database.
- Persistent object or file storage for uploaded evidence.
- Regular backups.
- A recovery and retention strategy.

Do not rely on the current free deployment as permanent storage for user incidents or evidence.

## 9. Troubleshooting

| Issue | Suggested Action |
|---|---|
| Application fails to start | Review Render deployment logs. |
| Dependency installation fails | Check `requirements.txt` and Python compatibility. |
| Health endpoint unavailable | Check service status and application logs. |
| API returns an error | Inspect the response in Swagger documentation. |
| Deployment does not update | Verify GitHub branch and latest commit. |
| Local server cannot start | Activate the virtual environment and install dependencies. |

## 10. Important Links

- GitHub Repository: https://github.com/mohinisharma-04/NariRaksha
- Live Application: https://nariraksha.onrender.com
- API Documentation: https://nariraksha.onrender.com/docs
- Health Check: https://nariraksha.onrender.com/health

## 11. Project Status

NariRaksha is an academic research prototype combining machine learning, rule-based detection, incident correlation, graph analysis, authentication and evidence management.

The hosted application is deployed and its health endpoint has been verified.

Further production deployment should include persistent storage, monitoring, backups and additional security validation.

---

**Project Name:** NariRaksha  
**Deployment Platform:** Render  
**Source Control:** GitHub  
**Project Type:** Academic Research and Software Prototype