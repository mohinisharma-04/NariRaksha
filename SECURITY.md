# NariRaksha Security Documentation

## 1. Overview

NariRaksha is an academic research prototype that incorporates application-level security controls for authentication, private incident management and evidence handling.

This document describes the security mechanisms implemented in the current application and identifies areas requiring further improvement.

## 2. Authentication Security

NariRaksha implements user authentication using the following mechanisms:

- Password hashing using PBKDF2-HMAC-SHA256.
- 310,000 password-hashing iterations.
- Random 16-byte password salts.
- Constant-time password hash comparison.
- Bearer-token authentication.
- Hashed session-token storage.
- Session expiration after 12 hours.
- Explicit logout and session revocation.
- Login and registration rate limiting.

Plain-text passwords and raw session tokens are not intended to be stored in the database.

## 3. Session Management

Authenticated sessions are managed through the user session database.

Security controls include:

- Token hashing before storage.
- Expiration timestamp validation.
- Session deletion during logout.
- Rejection of invalid or expired sessions.
- Authentication requirements for protected endpoints.

## 4. Private Incident Data

NariRaksha supports private incident storage for authenticated users.

Ownership controls are implemented to ensure that:

- Users retrieve their own incident records.
- Users cannot access another user's private incident records.
- Incident deletion checks ownership.
- Private dashboard summaries are user-specific.

Private incident records are stored separately from the public synthetic incident dataset.

## 5. Evidence Security

The evidence management module includes:

### File Validation
- Extension validation.
- MIME-type validation.
- File signature verification.
- Maximum upload size of 10 MB.
- Restricted supported file formats.

### Integrity Protection
- SHA-256 file hashing.
- Integrity verification during download.
- Detection of modified evidence files.

### Access Control
- Authenticated evidence operations.
- User ownership verification.
- Protected evidence retrieval.

### Supported Formats

- JPG / JPEG
- PNG
- WEBP
- PDF
- DOC / DOCX
- TXT

## 6. Rate Limiting

Authentication registration and login endpoints use application-level rate limiting.

The current implementation limits repeated requests by client IP address.

The in-memory rate limiter is suitable for a research prototype but is not a distributed rate-limiting solution.

A persistent shared rate-limiting system should be considered for multi-instance deployment.

## 7. Database and File Protection

The project excludes private runtime data from Git version control.

The `.gitignore` file excludes:

```gitignore
*.db
*.sqlite
*.sqlite3
data/evidence/
.env
.env.*
```

This helps prevent accidental publication of private database and uploaded evidence files.

## 8. Deployment Security Considerations

The application is hosted on Render.

Current deployment limitations include:

- Free-instance inactivity and cold starts.
- No guaranteed persistence for local SQLite data.
- No guaranteed persistence for locally stored uploaded evidence.
- In-memory rate limiting does not provide shared state across instances.

Before relying on the hosted application for long-term user data retention, configure:

- Persistent managed database storage.
- Persistent object or file storage.
- Secure secret management.
- Regular backups.
- Production logging and monitoring.

## 9. Security Limitations

The current security implementation is not a substitute for a comprehensive independent security assessment.

Further work should consider:

- HTTPS and secure deployment configuration.
- CSRF protection where cookie-based authentication is introduced.
- Account recovery and password-reset workflows.
- Stronger abuse prevention.
- Distributed rate limiting.
- Database encryption and backup security.
- Security logging and monitoring.
- Dependency vulnerability scanning.
- Independent penetration testing.
- Data retention and deletion policies.

## 10. Responsible Data Handling

NariRaksha should be tested using synthetic or appropriately consented data.

Users should avoid uploading unnecessary sensitive personal information.

Access to private incident records and uploaded evidence should remain restricted to authorized users.

## 11. Security Reporting

Security issues should be reported responsibly to the project maintainers.

Do not publicly disclose authentication tokens, passwords, private evidence or personal incident records.

## 12. Disclaimer

NariRaksha is an academic research prototype.

Although application-level security mechanisms have been implemented, the project has not been represented as independently certified or fully production-hardened.

Real-world deployment requires additional security validation, privacy review, persistent storage and operational safeguards.

---

**Project:** NariRaksha  
**Repository:** https://github.com/mohinisharma-04/NariRaksha  
**Live Application:** https://nariraksha.onrender.com