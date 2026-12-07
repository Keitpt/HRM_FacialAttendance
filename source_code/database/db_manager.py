"""
Database Manager Module
-----------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Handles SQLite connection lifecycle, transactions, and schema migrations.
Ensures relational integrity with Foreign Keys enabled.
"""

import sqlite3
from contextlib import contextmanager
from typing import Generator
from config import DB_PATH


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

-- 1. Departments Table
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_code TEXT UNIQUE NOT NULL,
    dept_name TEXT NOT NULL,
    location TEXT DEFAULT 'Main Campus',
    budget REAL DEFAULT 0.0 CHECK(budget >= 0),
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);

-- 2. Employees Table
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_code TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    position TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    join_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active', 'Inactive')),
    hourly_rate REAL NOT NULL DEFAULT 0.0 CHECK(hourly_rate >= 0),
    face_enrolled INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

-- 3. Attendance Records Table
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL, -- Format: YYYY-MM-DD
    check_in_time TEXT,            -- Format: YYYY-MM-DD HH:MM:SS
    check_out_time TEXT,           -- Format: YYYY-MM-DD HH:MM:SS
    status TEXT NOT NULL CHECK(status IN ('ON_TIME', 'LATE', 'EARLY_DEPARTURE', 'HALF_DAY', 'INCOMPLETE')),
    work_hours REAL DEFAULT 0.0,
    late_minutes INTEGER DEFAULT 0,
    check_in_confidence REAL,
    check_out_confidence REAL,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    UNIQUE(employee_id, attendance_date)
);

-- 4. Facial Recognition Audit & Error Logs Table
CREATE TABLE IF NOT EXISTS recognition_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT DEFAULT (datetime('now', 'localtime')),
    attempt_mode TEXT NOT NULL CHECK(attempt_mode IN ('LIVE_CAM', 'STATIC_IMAGE')),
    employee_id INTEGER,
    confidence_score REAL,
    distance REAL,
    status TEXT NOT NULL CHECK(status IN ('SUCCESS', 'FAILED_UNKNOWN_FACE', 'FAILED_NO_FACE', 'FAILED_MULTIPLE_FACES', 'FAILED_POOR_QUALITY', 'COOLDOWN_BLOCKED')),
    failure_reason TEXT,
    snapshot_path TEXT,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
);

-- 5. Performance Indices
CREATE INDEX IF NOT EXISTS idx_emp_dept ON employees(department_id);
CREATE INDEX IF NOT EXISTS idx_att_date ON attendance(attendance_date);
CREATE INDEX IF NOT EXISTS idx_att_emp ON attendance(employee_id);
CREATE INDEX IF NOT EXISTS idx_rec_status ON recognition_logs(status);
CREATE INDEX IF NOT EXISTS idx_rec_timestamp ON recognition_logs(timestamp);
"""


class DatabaseManager:
    """Manages SQLite database connections and table lifecycle."""

    def __init__(self, db_path=None):
        self.db_path = str(db_path or DB_PATH)

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a configured connection with Foreign Key enforcement."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def session(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Transactional context manager.
        Automatically commits on successful block exit, or rolls back on exception.
        """
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_schema(self) -> None:
        """Execute database schema creation DDL."""
        with self.session() as conn:
            conn.executescript(SCHEMA_SQL)


# Module-level singleton
db_manager = DatabaseManager()


def get_db() -> DatabaseManager:
    """Helper to access singleton database manager."""
    return db_manager

