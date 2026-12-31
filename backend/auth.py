"""NariRaksha authentication and private incident storage."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import uuid

from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field


# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_FILE = DATA_DIR / "nariraksha_users.db"

router = APIRouter()
bearer = HTTPBearer(auto_error=False)

PASSWORD_ITERATIONS = 310_000
SESSION_HOURS = 12
MAX_MESSAGE_LENGTH = 5000

RATE_LIMIT_WINDOW = 60
MAX_LOGIN_ATTEMPTS = 5
MAX_REGISTER_ATTEMPTS = 5

_rate_lock = Lock()
_rate_attempts = defaultdict(deque)


# =========================================================
# DATABASE
# =========================================================

def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(str(DB_FILE), timeout=15)
    db.row_factory = sqlite3.Row

    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 15000")

    return db


def init_auth_db():

    with _connect() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL DEFAULT '',
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        user_columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        if "password_salt" not in user_columns:
            db.execute("""
                ALTER TABLE users
                ADD COLUMN password_salt TEXT NOT NULL DEFAULT ''
            """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        session_columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(user_sessions)"
            ).fetchall()
        }

        if "id" not in session_columns:

            db.execute("""
                ALTER TABLE user_sessions
                ADD COLUMN id TEXT
            """)

            old_sessions = db.execute("""
                SELECT rowid
                FROM user_sessions
                WHERE id IS NULL
            """).fetchall()

            for session in old_sessions:
                db.execute(
                    """
                    UPDATE user_sessions
                    SET id = ?
                    WHERE rowid = ?
                    """,
                    (
                        str(uuid.uuid4()),
                        session["rowid"],
                    ),
                )

        db.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_sessions_id
            ON user_sessions(id)
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS user_incidents (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                message TEXT NOT NULL,
                categories TEXT NOT NULL DEFAULT '',
                categories_json TEXT NOT NULL DEFAULT '[]',
                risk_level TEXT NOT NULL DEFAULT 'low',
                detection_method TEXT NOT NULL DEFAULT 'unknown',
                created_at TEXT NOT NULL DEFAULT '',
                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        existing_columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(user_incidents)"
            ).fetchall()
        }

        required_columns = {
            "categories": "TEXT NOT NULL DEFAULT ''",
            "categories_json": "TEXT NOT NULL DEFAULT '[]'",
            "risk_level": "TEXT NOT NULL DEFAULT 'low'",
            "detection_method": "TEXT NOT NULL DEFAULT 'unknown'",
            "created_at": "TEXT NOT NULL DEFAULT ''",
        }

        for column, definition in required_columns.items():

            if column not in existing_columns:
                db.execute(
                    f"ALTER TABLE user_incidents "
                    f"ADD COLUMN {column} {definition}"
                )

        db.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_sessions_token
            ON user_sessions(token_hash)
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_sessions_user
            ON user_sessions(user_id)
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_incidents_user
            ON user_incidents(user_id)
        """)

        db.commit()


# =========================================================
# TIME
# =========================================================

def _now():
    return datetime.now(timezone.utc)


# =========================================================
# PASSWORD SECURITY
# =========================================================

def _hash_password(
    password: str,
    salt: bytes | None = None
):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )

    return salt.hex(), password_hash.hex()


def _verify_password(
    password: str,
    stored_hash: str,
    stored_salt: str = "",
):
    try:

        if stored_salt:
            salt = bytes.fromhex(stored_salt)
            expected_hash = stored_hash

        elif ":" in stored_hash:
            salt_hex, expected_hash = stored_hash.split(":", 1)
            salt = bytes.fromhex(salt_hex)

        else:
            return False

        if len(salt) != 16:
            return False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS,
        ).hex()

        return hmac.compare_digest(
            actual_hash,
            expected_hash,
        )

    except (ValueError, TypeError):
        return False


# =========================================================
# SESSION MANAGEMENT
# =========================================================

def _issue_session(user_id: str):

    session_id = str(uuid.uuid4())
    raw_token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    created_at = _now()
    expires_at = created_at + timedelta(hours=SESSION_HOURS)

    with _connect() as db:

        db.execute("""
            INSERT INTO user_sessions (
                id,
                user_id,
                token_hash,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            session_id,
            user_id,
            token_hash,
            created_at.isoformat(),
            expires_at.isoformat(),
        ))

        db.commit()

    return {
        "access_token": raw_token,
        "token_type": "bearer",
        "expires_at": expires_at.isoformat(),
    }


# =========================================================
# RATE LIMITING
# =========================================================

def _check_rate_limit(
    request: Request,
    action: str,
    maximum: int
):
    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    key = f"{action}:{client_ip}"
    now = _now().timestamp()

    with _rate_lock:

        attempts = _rate_attempts[key]

        while attempts and now - attempts[0] > RATE_LIMIT_WINDOW:
            attempts.popleft()

        if len(attempts) >= maximum:
            raise HTTPException(
                status_code=429,
                detail="Too many attempts. Please try again later.",
            )

        attempts.append(now)


# =========================================================
# INPUT MODELS
# =========================================================

class RegisterInput(BaseModel):
    display_name: str = Field(min_length=2, max_length=60)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginInput(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class MyAnalyzeInput(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH
    )
    save_result: bool = False


# =========================================================
# VALIDATION
# =========================================================

def _normalise_email(email: str):

    email = email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid email address.",
        )

    return email


def _validate_password(password: str):

    if len(password) < 8:
        raise HTTPException(
            status_code=422,
            detail="Password must contain at least 8 characters.",
        )

    if not re.search(r"[A-Za-z]", password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain at least one letter.",
        )

    if not re.search(r"\d", password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain at least one number.",
        )


# =========================================================
# AUTHENTICATION
# =========================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Please log in to continue.",
        )

    raw_token = credentials.credentials

    if not raw_token or len(raw_token) > 200:
        raise HTTPException(
            status_code=401,
            detail="Session is invalid. Please log in again.",
        )

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    with _connect() as db:

        row = db.execute("""
            SELECT
                u.id,
                u.display_name,
                u.email,
                u.created_at,
                s.expires_at
            FROM user_sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ?
        """, (token_hash,)).fetchone()

        if row is None:
            raise HTTPException(
                status_code=401,
                detail="Session is invalid. Please log in again.",
            )

        if row["expires_at"] <= _now().isoformat():

            db.execute(
                "DELETE FROM user_sessions WHERE token_hash = ?",
                (token_hash,),
            )

            db.commit()

            raise HTTPException(
                status_code=401,
                detail="Session expired. Please log in again.",
            )

        return {
            "id": row["id"],
            "display_name": row["display_name"],
            "email": row["email"],
            "created_at": row["created_at"],
        }


# =========================================================
# REGISTER
# =========================================================

@router.post("/auth/register", status_code=201)
def register(payload: RegisterInput, request: Request):

    _check_rate_limit(
        request,
        "register",
        MAX_REGISTER_ATTEMPTS,
    )

    display_name = payload.display_name.strip()
    email = _normalise_email(payload.email)

    if len(display_name) < 2:
        raise HTTPException(
            status_code=422,
            detail="Name must contain at least 2 characters.",
        )

    _validate_password(payload.password)

    user_id = str(uuid.uuid4())
    created_at = _now().isoformat()

    password_salt, password_hash = _hash_password(
        payload.password
    )

    try:

        with _connect() as db:

            db.execute("""
                INSERT INTO users (
                    id,
                    display_name,
                    email,
                    password_salt,
                    password_hash,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                display_name,
                email,
                password_salt,
                password_hash,
                created_at,
            ))

            db.commit()

    except sqlite3.IntegrityError:

        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    return {
        "message": "Account created successfully.",
        **_issue_session(user_id),
        "user": {
            "id": user_id,
            "display_name": display_name,
            "email": email,
            "created_at": created_at,
        },
    }


# =========================================================
# LOGIN
# =========================================================

@router.post("/auth/login")
def login(payload: LoginInput, request: Request):

    _check_rate_limit(
        request,
        "login",
        MAX_LOGIN_ATTEMPTS,
    )

    email = _normalise_email(payload.email)

    with _connect() as db:

        user = db.execute("""
            SELECT
                id,
                display_name,
                email,
                password_salt,
                password_hash,
                created_at
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if user is None or not _verify_password(
        payload.password,
        user["password_hash"] if user else "",
        user["password_salt"] if user else "",
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    return {
        "message": "Login successful.",
        **_issue_session(user["id"]),
        "user": {
            "id": user["id"],
            "display_name": user["display_name"],
            "email": user["email"],
            "created_at": user["created_at"],
        },
    }


# =========================================================
# CURRENT USER
# =========================================================

@router.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}


# =========================================================
# LOGOUT
# =========================================================

@router.post("/auth/logout")
def logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="No valid session was provided.",
        )

    raw_token = credentials.credentials

    if not raw_token or len(raw_token) > 200:
        raise HTTPException(
            status_code=401,
            detail="Session is invalid.",
        )

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    with _connect() as db:

        cursor = db.execute(
            "DELETE FROM user_sessions WHERE token_hash = ?",
            (token_hash,),
        )

        db.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=401,
                detail="Session is invalid or already logged out.",
            )

    return {"message": "Logged out successfully."}


# =========================================================
# INCIDENT ANALYSIS
# =========================================================

@router.post("/my/analyze")
def analyze_my_message(
    payload: MyAnalyzeInput,
    current_user: dict = Depends(get_current_user),
):

    message = payload.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="Message cannot be empty.",
        )

    try:
        from detector import detect_threats
        from nlp_engine import predict_message

        rule_result = detect_threats(message)
        ml_result = predict_message(message)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="The incident detection service is temporarily unavailable.",
        ) from exc

    rule_categories = (
        rule_result.get("categories", [])
        if isinstance(rule_result, dict)
        else []
    )

    ml_categories = (
        ml_result.get("categories", [])
        if isinstance(ml_result, dict)
        else []
    )

    categories = list(dict.fromkeys(
        list(ml_categories) + list(rule_categories)
    ))

    if ml_categories:
        detection_method = "machine_learning"
    elif rule_categories:
        detection_method = "rule_based_fallback"
    else:
        detection_method = "hybrid"

    high_risk = {
        "threat",
        "blackmail",
        "privacy_violation",
    }

    medium_risk = {
        "harassment",
        "stalking",
        "impersonation",
    }

    if any(c in high_risk for c in categories):
        risk_level = "high"
    elif any(c in medium_risk for c in categories):
        risk_level = "medium"
    else:
        risk_level = "low"

    incident_id = str(uuid.uuid4())
    created_at = _now().isoformat()

    incident = {
        "id": incident_id,
        "message": message,
        "categories": categories,
        "risk_level": risk_level,
        "detection_method": detection_method,
        "created_at": created_at,
    }

    if payload.save_result:

        try:
            with _connect() as db:

                columns = {
                    row["name"]
                    for row in db.execute(
                        "PRAGMA table_info(user_incidents)"
                    ).fetchall()
                }

                values = {
                    "id": incident_id,
                    "user_id": current_user["id"],
                    "message": message,
                    "categories": ",".join(categories),
                    "categories_json": json.dumps(categories),
                    "risk_level": risk_level,
                    "detection_method": detection_method,
                    "created_at": created_at,
                }

                insert_columns = [
                    column
                    for column in values
                    if column in columns
                ]

                if not insert_columns:
                    raise sqlite3.DatabaseError(
                        "Incident table has no compatible columns."
                    )

                column_sql = ", ".join(insert_columns)

                placeholders = ", ".join(
                    ["?"] * len(insert_columns)
                )

                db.execute(
                    f"""
                    INSERT INTO user_incidents ({column_sql})
                    VALUES ({placeholders})
                    """,
                    tuple(
                        values[column]
                        for column in insert_columns
                    ),
                )

                db.commit()

        except sqlite3.Error as exc:
            raise HTTPException(
                status_code=500,
                detail="Incident could not be saved. Please try again.",
            ) from exc

    incident["saved"] = payload.save_result

    return incident


# =========================================================
# PERSONAL INCIDENT HISTORY
# =========================================================

@router.get("/my/incidents")
def get_my_incidents(
    current_user: dict = Depends(get_current_user),
):

    with _connect() as db:

        rows = db.execute("""
            SELECT *
            FROM user_incidents
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 200
        """, (current_user["id"],)).fetchall()

    incidents = []

    for row in rows:

        row_data = dict(row)
        categories = []

        if row_data.get("categories_json"):

            try:
                parsed = json.loads(row_data["categories_json"])

                if isinstance(parsed, list):
                    categories = parsed

            except (ValueError, TypeError):
                categories = []

        if not categories and row_data.get("categories"):
            categories = [
                item
                for item in row_data["categories"].split(",")
                if item
            ]

        incidents.append({
            "id": row_data["id"],
            "message": row_data["message"],
            "categories": categories,
            "risk_level": row_data.get("risk_level", "low"),
            "detection_method": row_data.get(
                "detection_method",
                "unknown",
            ),
            "created_at": row_data.get("created_at", ""),
        })

    return {
        "total": len(incidents),
        "incidents": incidents,
    }


# =========================================================
# DELETE PERSONAL INCIDENT
# =========================================================

@router.delete("/my/incidents/{incident_id}")
def delete_my_incident(
    incident_id: str,
    current_user: dict = Depends(get_current_user),
):
    from evidence import _safe_path

    with _connect() as db:

        incident = db.execute(
            """
            SELECT id FROM user_incidents
            WHERE id = ? AND user_id = ?
            """,
            (incident_id, current_user["id"]),
        ).fetchone()

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found.",
            )

        evidence_rows = db.execute(
            """
            SELECT stored_name
            FROM incident_evidence
            WHERE incident_id = ? AND user_id = ?
            """,
            (incident_id, current_user["id"]),
        ).fetchall()

        db.execute(
            """
            DELETE FROM user_incidents
            WHERE id = ? AND user_id = ?
            """,
            (incident_id, current_user["id"]),
        )

        db.commit()

    for row in evidence_rows:
        try:
            path = _safe_path(row["stored_name"])
            path.unlink(missing_ok=True)
        except OSError:
            pass

    return {
        "success": True,
        "message": "Incident and associated evidence deleted successfully.",
    }


# =========================================================
# DASHBOARD SUMMARY
# =========================================================

@router.get("/my/dashboard/summary")
def my_dashboard_summary(
    current_user: dict = Depends(get_current_user),
):

    with _connect() as db:

        row = db.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(
                    CASE WHEN risk_level = 'high'
                    THEN 1 ELSE 0 END
                ) AS high,
                SUM(
                    CASE WHEN risk_level = 'medium'
                    THEN 1 ELSE 0 END
                ) AS medium,
                SUM(
                    CASE WHEN risk_level = 'low'
                    THEN 1 ELSE 0 END
                ) AS low
            FROM user_incidents
            WHERE user_id = ?
        """, (current_user["id"],)).fetchone()

    return {
        "total": row["total"] or 0,
        "high": row["high"] or 0,
        "medium": row["medium"] or 0,
        "low": row["low"] or 0,
    }
