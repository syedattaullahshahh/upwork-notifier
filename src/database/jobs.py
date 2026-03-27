"""
SQLite Database for Job Storage

Handles deduplication and job history.
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class JobDatabase:
    """SQLite database for storing and deduplicating job postings."""

    def __init__(self, db_path: str = "data/jobs.db"):
        """
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_dir()
        self.conn = None
        self.cursor = None

    def _ensure_db_dir(self):
        """Ensure the database directory exists."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)

    def connect(self):
        """Connect to the database."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        logger.info(f"Connected to database: {self.db_path}")

    def close(self):
        """Close the database connection."""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

    def create_tables(self):
        """Create the jobs table if it doesn't exist."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE NOT NULL,
                job_url TEXT NOT NULL,
                job_title TEXT NOT NULL,
                posted_date TEXT,
                job_description TEXT,
                job_tags TEXT,
                job_proposals INTEGER DEFAULT 0,
                hourly_rate TEXT,
                budget TEXT,
                client_info TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notified BOOLEAN DEFAULT 0
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS scrape_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scrape_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                jobs_found INTEGER,
                new_jobs INTEGER,
                errors TEXT
            )
        """)
        
        self.conn.commit()
        logger.info("Database tables created/verified")

    def job_exists(self, job_id: str) -> bool:
        """Check if a job already exists in the database."""
        self.cursor.execute("SELECT COUNT(*) FROM jobs WHERE job_id = ?", (job_id,))
        return self.cursor.fetchone()[0] > 0

    def insert_job(self, job: Dict) -> bool:
        """
        Insert a new job into the database.
        
        Args:
            job: Job dictionary
            
        Returns:
            True if inserted, False if already exists
        """
        if self.job_exists(job.get("job_id", "")):
            return False

        try:
            self.cursor.execute("""
                INSERT INTO jobs (
                    job_id, job_url, job_title, posted_date, 
                    job_description, job_tags, job_proposals,
                    hourly_rate, budget, client_info
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job.get("job_id"),
                job.get("url"),
                job.get("title"),
                job.get("posted_date"),
                job.get("description"),
                ",".join(job.get("skills", [])) if job.get("skills") else None,
                job.get("proposals", 0),
                job.get("hourly_rate"),
                job.get("budget"),
                str(job.get("client_info", {}))
            ))
            self.conn.commit()
            logger.info(f"Inserted job: {job.get('title', 'Unknown')}")
            return True
        except sqlite3.IntegrityError:
            logger.debug(f"Job {job.get('job_id')} already exists")
            return False
        except Exception as e:
            logger.error(f"Failed to insert job: {e}")
            return False

    def get_unnotified_jobs(self) -> List[Dict]:
        """Get all jobs that haven't been notified yet."""
        self.cursor.execute("""
            SELECT * FROM jobs 
            WHERE notified = 0 
            ORDER BY created_at DESC
        """)
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def mark_notified(self, job_ids: List[str]):
        """Mark jobs as notified."""
        placeholders = ",".join("?" * len(job_ids))
        self.cursor.execute(f"""
            UPDATE jobs 
            SET notified = 1, updated_at = ? 
            WHERE job_id IN ({placeholders})
        """, [datetime.now()] + job_ids)
        self.conn.commit()
        logger.info(f"Marked {len(job_ids)} jobs as notified")

    def update_proposals(self, job_id: str, proposals: int):
        """Update the proposal count for a job."""
        self.cursor.execute("""
            UPDATE jobs 
            SET job_proposals = ?, updated_at = ?
            WHERE job_id = ?
        """, (proposals, datetime.now(), job_id))
        self.conn.commit()

    def record_scrape(self, jobs_found: int, new_jobs: int, errors: str = None):
        """Record a scrape operation in history."""
        self.cursor.execute("""
            INSERT INTO scrape_history (jobs_found, new_jobs, errors)
            VALUES (?, ?, ?)
        """, (jobs_found, new_jobs, errors))
        self.conn.commit()

    def get_recent_jobs(self, limit: int = 50) -> List[Dict]:
        """Get recent jobs for display."""
        self.cursor.execute("""
            SELECT * FROM jobs 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def __enter__(self):
        self.connect()
        self.create_tables()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def create_db(db_path: str = "data/jobs.db"):
    """Factory function to create database."""
    with JobDatabase(db_path) as db:
        db.create_tables()
