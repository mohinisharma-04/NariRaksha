from __future__ import annotations

import hashlib
import uuid

from datetime import datetime, timezone
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from fastapi.responses import FileResponse

from auth import _connect, get_current_user


router = APIRouter(prefix="/evidence", tags=["Evidence Management"])

BASE_DIR = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = BASE_DIR / "data" / "evidence"

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
    ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
}

CHUNK_SIZE = 1024 * 1024


def _valid_file_signature(extension: str, header: bytes) -> bool:
    signatures = {
        ".jpg": header.startswith(b"\xff\xd8\xff"),
        ".jpeg": header.startswith(b"\xff\xd8\xff"),
        ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".webp": (
            header.startswith(b"RIFF")
            and header[8:12] == b"WEBP"
        ),
        ".pdf": header.startswith(b"%PDF-"),
        ".doc": header.startswith(
            b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
        ),
        ".docx": header.startswith(b"PK\x03\x04"),
        ".txt": b"\x00" not in header,
    }

    return signatures.get(extension, False)


def init_evidence_db():
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    with _connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS incident_evidence (
                id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                content_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                sha256 TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
                    ON DELETE CASCADE,
                FOREIGN KEY(incident_id) REFERENCES user_incidents(id)
                    ON DELETE CASCADE
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_evidence_incident
            ON incident_evidence(incident_id, user_id)
        """)

        db.commit()


def _get_owned_incident(db, incident_id: str, user_id: str):
    return db.execute(
        """
        SELECT id FROM user_incidents
        WHERE id = ? AND user_id = ?
        """,
        (incident_id, user_id),
    ).fetchone()


def _get_evidence(db, evidence_id: str, user_id: str):
    return db.execute(
        """
        SELECT * FROM incident_evidence
        WHERE id = ? AND user_id = ?
        """,
        (evidence_id, user_id),
    ).fetchone()


def _safe_path(stored_name: str) -> Path:
    path = (EVIDENCE_DIR / stored_name).resolve()

    if path.parent != EVIDENCE_DIR.resolve():
        raise HTTPException(
            status_code=400,
            detail="Invalid evidence file path.",
        )

    return path



@router.post("/upload", status_code=201)
async def upload_evidence(
    incident_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    destination = None

    try:
        original_name = Path(file.filename or "").name.strip()

        if not original_name or len(original_name) > 255:
            raise HTTPException(400, "Invalid filename.")

        extension = Path(original_name).suffix.lower()

        if extension not in ALLOWED_TYPES:
            raise HTTPException(
                415,
                "Unsupported file type. Allowed: JPG, PNG, WEBP, PDF, DOC, DOCX and TXT.",
            )

        expected_type = ALLOWED_TYPES[extension]

        if file.content_type and file.content_type != expected_type:
            raise HTTPException(
                415,
                "File content type does not match its extension.",
            )

        header = await file.read(16)
        await file.seek(0)

        if not _valid_file_signature(extension, header):
            raise HTTPException(
                status_code=415,
                detail="File content does not match the selected file type.",
            )

        EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

        evidence_id = uuid.uuid4().hex
        stored_name = f"{evidence_id}{extension}"
        destination = _safe_path(stored_name)

        size = 0
        digest = hashlib.sha256()

        with _connect() as db:
            incident = _get_owned_incident(
                db, incident_id, current_user["id"]
            )

            if incident is None:
                raise HTTPException(
                    404,
                    "Incident not found in your account.",
                )

            with destination.open("xb") as output:
                while True:
                    chunk = await file.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    size += len(chunk)

                    if size > MAX_FILE_SIZE:
                        raise HTTPException(
                            413,
                            "File exceeds the 10 MB limit.",
                        )

                    digest.update(chunk)
                    output.write(chunk)

            if size == 0:
                raise HTTPException(
                    400,
                    "Empty files are not allowed.",
                )

            created_at = datetime.now(timezone.utc).isoformat()

            db.execute(
                """
                INSERT INTO incident_evidence (
                    id, incident_id, user_id,
                    original_name, stored_name,
                    content_type, file_size, sha256, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    evidence_id,
                    incident_id,
                    current_user["id"],
                    original_name,
                    stored_name,
                    expected_type,
                    size,
                    digest.hexdigest(),
                    created_at,
                ),
            )

            db.commit()

        return {
            "success": True,
            "message": "Evidence uploaded successfully.",
            "evidence": {
                "id": evidence_id,
                "incident_id": incident_id,
                "filename": original_name,
                "content_type": expected_type,
                "file_size": size,
                "created_at": created_at,
            },
        }

    except Exception:
        if destination is not None:
            destination.unlink(missing_ok=True)
        raise

    finally:
        await file.close()


@router.get("/incident/{incident_id}")
def list_evidence(
    incident_id: str,
    current_user: dict = Depends(get_current_user),
):
    with _connect() as db:
        incident = _get_owned_incident(
            db, incident_id, current_user["id"]
        )

        if incident is None:
            raise HTTPException(404, "Incident not found.")

        rows = db.execute(
            """
            SELECT id, incident_id, original_name,
                   content_type, file_size, sha256, created_at
            FROM incident_evidence
            WHERE incident_id = ? AND user_id = ?
            ORDER BY created_at DESC
            """,
            (incident_id, current_user["id"]),
        ).fetchall()

    return {
        "success": True,
        "total": len(rows),
        "evidence": [dict(row) for row in rows],
    }



@router.get("/{evidence_id}/download")
def download_evidence(
    evidence_id: str,
    current_user: dict = Depends(get_current_user),
):
    with _connect() as db:
        row = _get_evidence(
            db, evidence_id, current_user["id"]
        )

        if row is None:
            raise HTTPException(404, "Evidence not found.")

        path = _safe_path(row["stored_name"])

        if not path.is_file():
            raise HTTPException(404, "Evidence file is missing.")

        # Verify stored evidence integrity using SHA-256.
        digest = hashlib.sha256()

        try:
            with path.open("rb") as stored_file:
                while True:
                    chunk = stored_file.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    digest.update(chunk)

        except OSError:
            raise HTTPException(
                status_code=500,
                detail="Unable to verify evidence file integrity.",
            )

        actual_hash = digest.hexdigest()
        expected_hash = row["sha256"]

        if actual_hash != expected_hash:
            raise HTTPException(
                status_code=409,
                detail="Evidence integrity verification failed. File may have been modified or corrupted.",
            )

        return FileResponse(
            path=str(path),
            media_type=row["content_type"],
            filename=row["original_name"],
            content_disposition_type="attachment",
            headers={"X-Content-Type-Options": "nosniff"},
        )


@router.delete("/{evidence_id}")
def delete_evidence(
    evidence_id: str,
    current_user: dict = Depends(get_current_user),
):
    with _connect() as db:
        row = _get_evidence(
            db, evidence_id, current_user["id"]
        )

        if row is None:
            raise HTTPException(404, "Evidence not found.")

        path = _safe_path(row["stored_name"])

        db.execute(
            """
            DELETE FROM incident_evidence
            WHERE id = ? AND user_id = ?
            """,
            (evidence_id, current_user["id"]),
        )

        db.commit()

        path.unlink(missing_ok=True)

    return {
        "success": True,
        "message": "Evidence deleted successfully.",
        "evidence_id": evidence_id,
    }
