"""
Application Main Entry Point
----------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Initializes environment, validates database schema, and launches the graphical interface.
"""

import argparse
import sys
from typing import Any
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import config
from database.db_manager import DatabaseManager
from database.repositories import DepartmentRepository, EmployeeRepository
from database.repositories import AttendanceRepository
from services.demo_data import ensure_demo_attendance, ensure_demo_face_references
from ui.app_window import HRMAppWindow


def ensure_default_departments(
    dept_repo: DepartmentRepository,
) -> dict[str, Any]:
    """Create missing IT-company departments without rewriting existing records."""
    for dept_code, dept_name, location in config.DEFAULT_DEPARTMENTS:
        if not dept_repo.get_by_code(dept_code):
            dept_repo.create(dept_code, dept_name, location)

    operations = dept_repo.get_by_code("OPS")
    if operations is None:
        raise RuntimeError("Default IT Operations department could not be initialized.")
    return operations


def ensure_demo_employees(
    dept_repo: DepartmentRepository,
    emp_repo: EmployeeRepository,
) -> None:
    """Create missing synthetic HR examples without biometric or attendance data."""
    for emp_code, full_name, dept_code, position, email, phone, join_date in config.DEMO_EMPLOYEES:
        if emp_repo.get_by_code(emp_code):
            continue

        department = dept_repo.get_by_code(dept_code)
        if department is None:
            raise RuntimeError(f"Demo employee department {dept_code} is not initialized.")
        emp_repo.create(
            emp_code=emp_code,
            full_name=full_name,
            department_id=department["id"],
            position=f"Demo - {position}",
            email=email,
            phone=phone,
            join_date=join_date,
            status="Active",
            hourly_rate=30.0,
            face_enrolled=0,
        )


def reset_demo_data(db: DatabaseManager, owner_emp_code: str = "EMP001") -> None:
    """Remove stale demo attendance, recognition logs, and non-owner employee rows."""
    with db.session() as conn:
        conn.execute("DELETE FROM recognition_logs")
        conn.execute("DELETE FROM attendance")

        owner = conn.execute(
            "SELECT id FROM employees WHERE UPPER(emp_code) = UPPER(?)",
            (owner_emp_code,),
        ).fetchone()
        if owner is not None:
            conn.execute(
                "DELETE FROM employees WHERE UPPER(emp_code) != UPPER(?)",
                (owner_emp_code,),
            )
        else:
            conn.execute("DELETE FROM employees")

        conn.execute(
            "DELETE FROM sqlite_sequence WHERE name IN ('departments', 'employees', 'attendance', 'recognition_logs')"
        )


def bootstrap_environment(retrain_model: bool = False) -> None:
    """Initialize missing defaults while preserving existing HR and biometric records."""
    print("=" * 70)
    print(f"Launching {config.APP_TITLE}")
    print(f"Course: {config.COURSE_NAME} | Exam Code: {config.EXAM_CODE}")
    print(f"Topic: {config.PROJECT_TOPIC}")
    print("=" * 70)

    # 1. Initialize SQLite schema
    db = DatabaseManager()
    db.initialize_schema()
    print(f"[OK] Database initialized at: {config.DB_PATH}")

    # 2. Preserve existing department and employee records across application restarts.
    dept_repo = DepartmentRepository(db)
    emp_repo = EmployeeRepository(db)
    operations_department = ensure_default_departments(dept_repo)
    department_id = operations_department["id"]

    owner = emp_repo.get_by_code("EMP001")
    if owner is None:
        emp_repo.create(
            emp_code="EMP001",
            full_name="Phung Tuan Kiet",
            department_id=department_id,
            position="Project Owner",
            email="phungtuankiet11@gmail.com",
            phone="0338455468",
            join_date="2023-06-03",
            status="Active",
            hourly_rate=0.0,
        )
        print("[OK] Created the project owner profile.")
    else:
        print("[OK] Existing project owner profile preserved.")

    ensure_demo_employees(dept_repo, emp_repo)
    avatar_count = ensure_demo_face_references(config.FACE_DATASET_DIR)
    attendance_count = ensure_demo_attendance(
        AttendanceRepository(db),
        emp_repo,
    )
    print(
        f"[OK] Synthetic demo references ready: "
        f"{len(config.DEMO_EMPLOYEES)} profiles, {avatar_count} new avatar(s), "
        f"{attendance_count} new attendance row(s)."
    )
    print(f"[OK] Found {len(dept_repo.get_all())} departments in the database.")

    model_exists = config.MODEL_PATH.exists() and config.LABEL_MAP_PATH.exists()
    if retrain_model or not model_exists:
        from services.face_service import FaceService

        success, message, _ = FaceService(emp_repo).train_model()
        if success:
            print(f"[OK] {message}")
        else:
            print(f"[NOTICE] Face model is not ready: {message}")
    else:
        print("[OK] Facial recognition model is active.")


def main(argv: list[str] | None = None) -> None:
    """Run GUI event loop, optionally retraining the face recognition model."""
    parser = argparse.ArgumentParser(description="Run the HRM facial attendance system.")
    parser.add_argument(
        "--retrain-model",
        action="store_true",
        help="Retrain the face recognition model before opening the application.",
    )
    args = parser.parse_args(argv)

    try:
        bootstrap_environment(retrain_model=args.retrain_model)
        app = HRMAppWindow()
        app.mainloop()
    except Exception as e:
        import traceback
        traceback.print_exc()
        try:
            import tkinter.messagebox as mb
            mb.showerror("Fatal Application Error", f"Unhandled exception occurred:\n\n{str(e)}")
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
