"""
Data Repositories Module
------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Implements the Data Access Object (DAO) pattern for:
1. Departments
2. Employees
3. Attendance
4. Recognition Audit Logs
"""

from typing import List, Optional, Dict, Any
from .db_manager import get_db, DatabaseManager


class DepartmentRepository:
    """Repository handling all database queries for the departments table."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db()

    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all departments ordered by department code."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "SELECT id, dept_code, dept_name, location, budget, created_at "
                "FROM departments ORDER BY dept_code ASC"
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, dept_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single department by primary key ID."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "SELECT * FROM departments WHERE id = ?", (dept_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_by_code(self, dept_code: str) -> Optional[Dict[str, Any]]:
        """Retrieve a department by its unique code (case-insensitive)."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "SELECT * FROM departments WHERE UPPER(dept_code) = UPPER(?)", (dept_code.strip(),)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(self, dept_code: str, dept_name: str, location: str = "Main Campus", budget: float = 0.0) -> int:
        """Insert a new department and return its generated ID."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO departments (dept_code, dept_name, location, budget)
                VALUES (?, ?, ?, ?)
                """,
                (dept_code.strip().upper(), dept_name.strip(), location.strip(), float(budget)),
            )
            return cursor.lastrowid

    def update(self, dept_id: int, dept_code: str, dept_name: str, location: str, budget: float) -> bool:
        """Update an existing department record."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                UPDATE departments
                SET dept_code = ?, dept_name = ?, location = ?, budget = ?
                WHERE id = ?
                """,
                (dept_code.strip().upper(), dept_name.strip(), location.strip(), float(budget), dept_id),
            )
            return cursor.rowcount > 0

    def delete(self, dept_id: int) -> bool:
        """Delete a department. Fails if employees are linked (RESTRICT constraint)."""
        with self.db.session() as conn:
            cursor = conn.execute("DELETE FROM departments WHERE id = ?", (dept_id,))
            return cursor.rowcount > 0

    def count_employees(self, dept_id: int) -> int:
        """Return the number of employees currently assigned to a department."""
        with self.db.session() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM employees WHERE department_id = ?", (dept_id,))
            return cursor.fetchone()[0]


class EmployeeRepository:
    """Repository handling all CRUD and search queries for the employees table."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db()

    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all employees joined with department details."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT e.id, e.emp_code, e.full_name, e.department_id, d.dept_name, d.dept_code,
                       e.position, e.email, e.phone, e.join_date, e.status, e.hourly_rate,
                       e.face_enrolled, e.created_at, e.updated_at
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                ORDER BY e.emp_code ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, emp_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve single employee by ID."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT e.*, d.dept_name, d.dept_code
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                WHERE e.id = ?
                """,
                (emp_id,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_by_code(self, emp_code: str) -> Optional[Dict[str, Any]]:
        """Retrieve single employee by Employee Code (e.g., EMP001)."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT e.*, d.dept_name, d.dept_code
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                WHERE UPPER(e.emp_code) = UPPER(?)
                """,
                (emp_code.strip(),),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieve employee by email."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "SELECT * FROM employees WHERE LOWER(email) = LOWER(?)", (email.strip(),)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def create(
        self,
        emp_code: str,
        full_name: str,
        department_id: int,
        position: str,
        email: str,
        phone: str,
        join_date: str,
        status: str = "Active",
        hourly_rate: float = 0.0,
        face_enrolled: int = 0,
    ) -> int:
        """Create new employee record."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO employees (
                    emp_code, full_name, department_id, position,
                    email, phone, join_date, status, hourly_rate, face_enrolled
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    emp_code.strip().upper(),
                    full_name.strip(),
                    int(department_id),
                    position.strip(),
                    email.strip().lower(),
                    phone.strip(),
                    join_date.strip(),
                    status.strip(),
                    float(hourly_rate),
                    int(face_enrolled),
                ),
            )
            return cursor.lastrowid

    def update(
        self,
        emp_id: int,
        emp_code: str,
        full_name: str,
        department_id: int,
        position: str,
        email: str,
        phone: str,
        join_date: str,
        status: str,
        hourly_rate: float,
    ) -> bool:
        """Update existing employee details."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                UPDATE employees
                SET emp_code = ?, full_name = ?, department_id = ?, position = ?,
                    email = ?, phone = ?, join_date = ?, status = ?, hourly_rate = ?,
                    updated_at = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (
                    emp_code.strip().upper(),
                    full_name.strip(),
                    int(department_id),
                    position.strip(),
                    email.strip().lower(),
                    phone.strip(),
                    join_date.strip(),
                    status.strip(),
                    float(hourly_rate),
                    emp_id,
                ),
            )
            return cursor.rowcount > 0

    def delete(self, emp_id: int) -> bool:
        """Delete employee record. Associated attendance records cascade-delete."""
        with self.db.session() as conn:
            cursor = conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            return cursor.rowcount > 0

    def update_face_enrolled(self, emp_id: int, enrolled: bool) -> bool:
        """Update face enrollment flag for an employee."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "UPDATE employees SET face_enrolled = ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
                (1 if enrolled else 0, emp_id),
            )
            return cursor.rowcount > 0

    def get_enrolled_employees(self) -> List[Dict[str, Any]]:
        """Retrieve all employees who have enrolled face references."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT id, emp_code, full_name, department_id, position
                FROM employees
                WHERE face_enrolled = 1 AND status = 'Active'
                ORDER BY emp_code ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def search(
        self,
        keyword: Optional[str] = None,
        department_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Multi-criteria search across employee code, name, email, department, and status."""
        query = """
            SELECT e.id, e.emp_code, e.full_name, e.department_id, d.dept_name, d.dept_code,
                   e.position, e.email, e.phone, e.join_date, e.status, e.hourly_rate,
                   e.face_enrolled, e.created_at
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            WHERE 1=1
        """
        params: List[Any] = []

        if keyword and keyword.strip():
            kw = f"%{keyword.strip()}%"
            query += " AND (e.emp_code LIKE ? OR e.full_name LIKE ? OR e.email LIKE ? OR e.position LIKE ?)"
            params.extend([kw, kw, kw, kw])

        if department_id and department_id > 0:
            query += " AND e.department_id = ?"
            params.append(department_id)

        if status and status != "All":
            query += " AND e.status = ?"
            params.append(status)

        query += " ORDER BY e.emp_code ASC"

        with self.db.session() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_summary_stats(self) -> Dict[str, int]:
        """Aggregate summary counts for dashboard KPI cards."""
        with self.db.session() as conn:
            total = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
            active = conn.execute("SELECT COUNT(*) FROM employees WHERE status = 'Active'").fetchone()[0]
            inactive = conn.execute("SELECT COUNT(*) FROM employees WHERE status = 'Inactive'").fetchone()[0]
            enrolled = conn.execute("SELECT COUNT(*) FROM employees WHERE face_enrolled = 1").fetchone()[0]
            departments = conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0]

            return {
                "total_employees": total,
                "active_employees": active,
                "inactive_employees": inactive,
                "enrolled_faces": enrolled,
                "total_departments": departments,
            }


class AttendanceRepository:
    """Repository handling all check-in/out and attendance reporting records."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db()

    def get_today_record(self, employee_id: int, date_str: str) -> Optional[Dict[str, Any]]:
        """Retrieve today's attendance record for a specific employee."""
        with self.db.session() as conn:
            cursor = conn.execute(
                "SELECT * FROM attendance WHERE employee_id = ? AND attendance_date = ?",
                (employee_id, date_str),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_last_record(self, employee_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve most recent attendance record for cooldown validation."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT * FROM attendance
                WHERE employee_id = ?
                ORDER BY id DESC LIMIT 1
                """,
                (employee_id,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def insert_check_in(
        self,
        employee_id: int,
        date_str: str,
        time_str: str,
        status: str,
        late_minutes: int,
        confidence: float,
        notes: str = "",
    ) -> int:
        """Create a new daily attendance record upon Check-In."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO attendance (
                    employee_id, attendance_date, check_in_time,
                    status, late_minutes, check_in_confidence, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (employee_id, date_str, time_str, status, late_minutes, round(confidence, 2), notes),
            )
            return cursor.lastrowid

    def update_check_out(
        self,
        record_id: int,
        time_str: str,
        status: str,
        work_hours: float,
        confidence: float,
        notes: str = "",
    ) -> bool:
        """Update an existing attendance record upon Check-Out."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                UPDATE attendance
                SET check_out_time = ?,
                    status = ?,
                    work_hours = ?,
                    check_out_confidence = ?,
                    notes = CASE WHEN notes = '' OR notes IS NULL THEN ? ELSE notes || ' | ' || ? END
                WHERE id = ?
                """,
                (time_str, status, round(work_hours, 2), round(confidence, 2), notes, notes, record_id),
            )
            return cursor.rowcount > 0

    def filter_records(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        department_id: Optional[int] = None,
        employee_id: Optional[int] = None,
        status: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Multi-criteria search across attendance history with employee and department joins."""
        query = """
            SELECT a.id, a.employee_id, e.emp_code, e.full_name, d.dept_name,
                   a.attendance_date, a.check_in_time, a.check_out_time,
                   a.status, a.work_hours, a.late_minutes,
                   a.check_in_confidence, a.check_out_confidence, a.notes
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            JOIN departments d ON e.department_id = d.id
            WHERE 1=1
        """
        params: List[Any] = []

        if start_date:
            query += " AND a.attendance_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND a.attendance_date <= ?"
            params.append(end_date)
        if department_id and department_id > 0:
            query += " AND e.department_id = ?"
            params.append(department_id)
        if employee_id and employee_id > 0:
            query += " AND a.employee_id = ?"
            params.append(employee_id)
        if status and status != "All":
            query += " AND a.status = ?"
            params.append(status)
        if keyword and keyword.strip():
            kw = f"%{keyword.strip()}%"
            query += " AND (e.emp_code LIKE ? OR e.full_name LIKE ? OR a.notes LIKE ?)"
            params.extend([kw, kw, kw])

        query += " ORDER BY a.attendance_date DESC, a.check_in_time DESC"

        with self.db.session() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_recent(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve most recent attendance transactions."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT a.id, e.emp_code, e.full_name, d.dept_name,
                       a.attendance_date, a.check_in_time, a.check_out_time,
                       a.status, a.work_hours, a.late_minutes, a.check_in_confidence
                FROM attendance a
                JOIN employees e ON a.employee_id = e.id
                JOIN departments d ON e.department_id = d.id
                ORDER BY a.id DESC LIMIT ?
                """,
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_kpis_today(self, date_str: str) -> Dict[str, Any]:
        """Compute live attendance KPIs for today's date."""
        with self.db.session() as conn:
            # Total active employees
            total_active = conn.execute("SELECT COUNT(*) FROM employees WHERE status = 'Active'").fetchone()[0]

            # Today's attendance counts
            present = conn.execute(
                "SELECT COUNT(*) FROM attendance WHERE attendance_date = ?", (date_str,)
            ).fetchone()[0]
            on_time = conn.execute(
                "SELECT COUNT(*) FROM attendance WHERE attendance_date = ? AND status = 'ON_TIME'", (date_str,)
            ).fetchone()[0]
            late = conn.execute(
                "SELECT COUNT(*) FROM attendance WHERE attendance_date = ? AND status = 'LATE'", (date_str,)
            ).fetchone()[0]

            attendance_rate = (present / total_active * 100.0) if total_active > 0 else 0.0

            return {
                "total_active": total_active,
                "present_today": present,
                "on_time_today": on_time,
                "late_today": late,
                "attendance_rate_pct": round(attendance_rate, 1),
            }


class RecognitionLogRepository:
    """Repository handling recognition attempts, failure diagnostics, and audit logs."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or get_db()

    def log(
        self,
        attempt_mode: str,
        employee_id: Optional[int],
        confidence_score: float,
        distance: float,
        status: str,
        failure_reason: str = "",
        snapshot_path: Optional[str] = None,
    ) -> int:
        """Record a facial recognition attempt (success or failure)."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO recognition_logs (
                    attempt_mode, employee_id, confidence_score,
                    distance, status, failure_reason, snapshot_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    attempt_mode,
                    employee_id,
                    round(confidence_score, 2),
                    round(distance, 2),
                    status,
                    failure_reason,
                    snapshot_path,
                ),
            )
            return cursor.lastrowid

    def get_recent(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve recent recognition audit logs."""
        with self.db.session() as conn:
            cursor = conn.execute(
                """
                SELECT l.id, l.timestamp, l.attempt_mode, l.employee_id,
                       e.emp_code, e.full_name, l.confidence_score, l.distance,
                       l.status, l.failure_reason, l.snapshot_path
                FROM recognition_logs l
                LEFT JOIN employees e ON l.employee_id = e.id
                ORDER BY l.id DESC LIMIT ?
                """,
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def filter_logs(
        self,
        status: Optional[str] = None,
        attempt_mode: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search recognition logs by status, mode, and date range."""
        query = """
            SELECT l.id, l.timestamp, l.attempt_mode, l.employee_id,
                   e.emp_code, e.full_name, l.confidence_score, l.distance,
                   l.status, l.failure_reason, l.snapshot_path
            FROM recognition_logs l
            LEFT JOIN employees e ON l.employee_id = e.id
            WHERE 1=1
        """
        params: List[Any] = []

        if status and status != "All":
            query += " AND l.status = ?"
            params.append(status)
        if attempt_mode and attempt_mode != "All":
            query += " AND l.attempt_mode = ?"
            params.append(attempt_mode)
        if start_date:
            query += " AND date(l.timestamp) >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date(l.timestamp) <= ?"
            params.append(end_date)

        query += " ORDER BY l.id DESC"

        with self.db.session() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_evaluation_metrics(self) -> Dict[str, Any]:
        """
        Summarize operational outcomes recorded in the recognition log.

        These counts have no ground-truth labels and do not measure model accuracy.
        """
        with self.db.session() as conn:
            total = conn.execute("SELECT COUNT(*) FROM recognition_logs").fetchone()[0]
            success = conn.execute(
                "SELECT COUNT(*) FROM recognition_logs WHERE status = 'SUCCESS'"
            ).fetchone()[0]
            unknown = conn.execute(
                "SELECT COUNT(*) FROM recognition_logs WHERE status = 'FAILED_UNKNOWN_FACE'"
            ).fetchone()[0]
            no_face = conn.execute(
                "SELECT COUNT(*) FROM recognition_logs WHERE status = 'FAILED_NO_FACE'"
            ).fetchone()[0]
            multiple = conn.execute(
                "SELECT COUNT(*) FROM recognition_logs WHERE status = 'FAILED_MULTIPLE_FACES'"
            ).fetchone()[0]
            cooldown = conn.execute(
                "SELECT COUNT(*) FROM recognition_logs WHERE status = 'COOLDOWN_BLOCKED'"
            ).fetchone()[0]

            avg_conf_row = conn.execute(
                "SELECT AVG(confidence_score) FROM recognition_logs WHERE status = 'SUCCESS'"
            ).fetchone()[0]

            non_success = total - success
            success_rate = round((success / total) * 100.0, 1) if total else 0.0
            non_success_rate = round((non_success / total) * 100.0, 1) if total else 0.0
            avg_match_score = round(float(avg_conf_row), 1) if avg_conf_row is not None else 0.0

            return {
                "total_attempts": total,
                "successful_attempts": success,
                "non_success_attempts": non_success,
                "failed_unknown": unknown,
                "failed_no_face": no_face,
                "failed_multiple": multiple,
                "cooldown_blocked": cooldown,
                "success_rate_pct": success_rate,
                "non_success_rate_pct": non_success_rate,
                "avg_success_match_score_pct": avg_match_score,
            }

    def clear_logs(self) -> int:
        """Clear all recognition logs (for testing or reset purposes)."""
        with self.db.session() as conn:
            cursor = conn.execute("DELETE FROM recognition_logs")
            return cursor.rowcount

