import sqlite3
import uuid
from pathlib import Path
from typing import Optional, List
from datetime import datetime, timezone
from backend.storage.interface import StorageInterface
from backend.models.case import CaseModel, CaseStatusEnum, CategoryEnum, PriorityEnum
from backend.config import settings

class LocalStorage(StorageInterface):
    """
    Local Development Storage Implementation.
    - Images: Stored in uploads/ directory on disk.
    - Cases: Stored in SQLite database (backend/database/civicfix.db).
    Works 100% offline without AWS credentials.
    """

    def __init__(self, db_path: Optional[Path] = None, uploads_dir: Optional[Path] = None):
        self.db_path = db_path or settings.SQLITE_DB_PATH
        self.uploads_dir = uploads_dir or settings.UPLOADS_DIR
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    location TEXT NOT NULL,
                    image_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reason TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def save_image(self, file_bytes: bytes, filename: str, content_type: str = "image/jpeg") -> str:
        # Generate clean unique filename preserving extension
        ext = Path(filename).suffix.lower() if filename else ".jpg"
        if ext not in settings.ALLOWED_EXTENSIONS:
            ext = ".jpg"
        unique_name = f"{uuid.uuid4().hex[:12]}{ext}"
        destination = self.uploads_dir / unique_name
        with open(destination, "wb") as f:
            f.write(file_bytes)
        # Returns relative URL path that FastAPI serves
        return f"/uploads/{unique_name}"

    def save_case(self, case: CaseModel) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO cases (
                    case_id, title, description, category, priority, location,
                    image_path, status, reason, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                case.case_id,
                case.title,
                case.description,
                case.category.value if hasattr(case.category, "value") else str(case.category),
                case.priority.value if hasattr(case.priority, "value") else str(case.priority),
                case.location,
                case.image_path,
                case.status.value if hasattr(case.status, "value") else str(case.status),
                case.reason or "",
                case.created_at,
                case.updated_at
            ))
            conn.commit()
            return True

    def get_case(self, case_id: str) -> Optional[CaseModel]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cases WHERE case_id = ?", (case_id.strip(),))
            row = cursor.fetchone()
            if not row:
                return None
            return self._row_to_model(row)

    def list_cases(self, limit: int = 20) -> List[CaseModel]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cases ORDER BY created_at DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [self._row_to_model(row) for row in rows]

    def update_case_status(self, case_id: str, new_status: CaseStatusEnum) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute("""
                UPDATE cases 
                SET status = ?, updated_at = ? 
                WHERE case_id = ?
            """, (
                new_status.value if hasattr(new_status, "value") else str(new_status),
                now,
                case_id.strip()
            ))
            conn.commit()
            return cursor.rowcount > 0

    def get_mode_name(self) -> str:
        return "Local Development Mode (SQLite + Local Storage)"

    def _row_to_model(self, row: sqlite3.Row) -> CaseModel:
        return CaseModel(
            case_id=row["case_id"],
            title=row["title"],
            description=row["description"],
            category=CategoryEnum(row["category"]),
            priority=PriorityEnum(row["priority"]),
            location=row["location"],
            image_path=row["image_path"],
            status=CaseStatusEnum(row["status"]),
            reason=row["reason"],
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )
