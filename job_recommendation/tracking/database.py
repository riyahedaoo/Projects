import sqlite3
import os
from pathlib import Path
from datetime import datetime
from typing import Optional
from .models import Application, ApplicationStatus


class ApplicationTracker:
    """SQLite-based application tracking database."""
    
    def __init__(self, db_path: str = None):
        self.db_path = Path(db_path or os.path.expanduser("~/.job_recommender/applications.db"))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_title TEXT NOT NULL,
                    company TEXT NOT NULL,
                    job_url TEXT NOT NULL UNIQUE,
                    portal_type TEXT NOT NULL,
                    status TEXT DEFAULT 'queued',
                    applied_at TIMESTAMP,
                    error_message TEXT,
                    resume_version TEXT,
                    location TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
    
    def add_application(self, app: Application) -> int:
        """Add a new application to track. Returns the application ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT OR IGNORE INTO applications 
                (job_title, company, job_url, portal_type, status, resume_version, location)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                app.job_title,
                app.company,
                app.job_url,
                app.portal_type,
                app.status.value,
                app.resume_version,
                app.location
            ))
            conn.commit()
            return cursor.lastrowid
    
    def update_status(self, job_url: str, status: ApplicationStatus, error_message: str = None):
        """Update application status by job URL."""
        with sqlite3.connect(self.db_path) as conn:
            applied_at = datetime.now() if status == ApplicationStatus.SUBMITTED else None
            conn.execute("""
                UPDATE applications 
                SET status = ?, error_message = ?, applied_at = COALESCE(?, applied_at)
                WHERE job_url = ?
            """, (status.value, error_message, applied_at, job_url))
            conn.commit()
    
    def get_application(self, job_url: str) -> Optional[Application]:
        """Get application by job URL."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM applications WHERE job_url = ?", (job_url,)
            )
            row = cursor.fetchone()
            if row:
                return self._row_to_application(row)
        return None
    
    def get_all_applications(self, status: ApplicationStatus = None) -> list[Application]:
        """Get all applications, optionally filtered by status."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            if status:
                cursor = conn.execute(
                    "SELECT * FROM applications WHERE status = ? ORDER BY created_at DESC",
                    (status.value,)
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM applications ORDER BY created_at DESC"
                )
            return [self._row_to_application(row) for row in cursor.fetchall()]
    
    def get_stats(self) -> dict:
        """Get application statistics."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'submitted' THEN 1 ELSE 0 END) as submitted,
                    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                    SUM(CASE WHEN status = 'queued' THEN 1 ELSE 0 END) as queued,
                    SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress
                FROM applications
            """)
            row = cursor.fetchone()
            return {
                "total": row[0] or 0,
                "submitted": row[1] or 0,
                "failed": row[2] or 0,
                "queued": row[3] or 0,
                "in_progress": row[4] or 0
            }
    
    def is_already_applied(self, job_url: str) -> bool:
        """Check if already applied to this job."""
        app = self.get_application(job_url)
        return app is not None and app.status == ApplicationStatus.SUBMITTED
    
    def delete_application(self, job_url: str) -> bool:
        """Delete an application record."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM applications WHERE job_url = ?", (job_url,))
            conn.commit()
            return cursor.rowcount > 0
    
    def _row_to_application(self, row: sqlite3.Row) -> Application:
        """Convert database row to Application object."""
        return Application(
            id=row["id"],
            job_title=row["job_title"],
            company=row["company"],
            job_url=row["job_url"],
            portal_type=row["portal_type"],
            status=ApplicationStatus(row["status"]),
            applied_at=datetime.fromisoformat(row["applied_at"]) if row["applied_at"] else None,
            error_message=row["error_message"],
            resume_version=row["resume_version"],
            location=row["location"]
        )
