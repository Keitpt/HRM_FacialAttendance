"""
Comprehensive Automated Test Suite
----------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Covers:
1. Normal Cases (valid inputs, expected state transitions)
2. Boundary Cases (min/max limits, edge timestamps, threshold boundaries)
3. Error Cases (duplicates, invalid formats, negative values, constraint violations)
"""

import sys
import unittest
import sqlite3
import tempfile
from pathlib import Path
from datetime import datetime, date

# Ensure project root is in sys.path
TEST_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TEST_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import config
import main as main_module
from database.db_manager import DatabaseManager
from database.repositories import (
    DepartmentRepository,
    EmployeeRepository,
    AttendanceRepository,
    RecognitionLogRepository,
)
from services.validator import DataValidator
from services.attendance_service import AttendanceService
from services.face_service import FaceService
from services.export_service import ExportService
from services.employee_csv_import_service import (
    EmployeeCsvImportError,
    EmployeeCsvImportService,
    InvalidImportFilenameError,
)
from services.demo_data import ensure_demo_attendance, ensure_demo_face_references
from main import reset_demo_data
from ui.enrolment_view import expand_profile_face_bbox, face_fits_capture_guide
from ui import attendance_view as attendance_view_module
from ui.attendance_view import attendance_success_message
from ui.report_view import format_attendance_time


class TestLiveScanGate(unittest.TestCase):
    def test_each_employee_is_processed_once_per_continuous_camera_presence(self):
        gate_class = getattr(attendance_view_module, "LiveScanGate", None)
        self.assertIsNotNone(gate_class, "LiveScanGate should prevent repeated live scans")
        gate = gate_class()
        start = datetime(2026, 10, 22, 8, 30)

        self.assertFalse(gate.should_process("EMP123", start, can_process=False))
        self.assertTrue(gate.should_process("EMP123", start, can_process=True))
        self.assertFalse(gate.should_process("EMP123", start.replace(second=1)))
        self.assertTrue(gate.should_process("EMP456", start.replace(second=1)))

    def test_live_scan_gate_rearms_after_departure_and_at_new_day(self):
        gate_class = getattr(attendance_view_module, "LiveScanGate", None)
        self.assertIsNotNone(gate_class, "LiveScanGate should reset when the scan day changes")
        gate = gate_class()
        start = datetime(2026, 10, 22, 8, 30)

        self.assertTrue(gate.should_process("EMP123", start))
        self.assertFalse(gate.should_process(None, start.replace(second=1)))
        self.assertFalse(gate.should_process("EMP123", start.replace(second=2)))
        self.assertFalse(gate.should_process(None, start.replace(second=3)))
        self.assertFalse(gate.should_process(None, start.replace(second=5)))
        self.assertTrue(gate.should_process("EMP123", start.replace(second=6)))
        self.assertTrue(gate.should_process("EMP123", datetime(2026, 10, 23, 8, 30)))


class TestDatabaseAndRelationalIntegrity(unittest.TestCase):
    """Test SQLite relational modeling, foreign keys, and constraints."""

    def setUp(self):
        """Create an isolated temporary database with the full schema."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.test_db_path = Path(self.temp_dir.name) / "test_temp.db"

        self.db = DatabaseManager(self.test_db_path)
        self.db.initialize_schema()
        self.dept_repo = DepartmentRepository(self.db)
        self.emp_repo = EmployeeRepository(self.db)
        self.att_repo = AttendanceRepository(self.db)

        # Seed 1 test department
        self.dept_id = self.dept_repo.create("ENG", "Software Engineering", "Tech Wing", 100000.0)

    def test_department_creation_and_retrieval(self):
        """Normal Case: Verify department insert and retrieval."""
        dept = self.dept_repo.get_by_code("ENG")
        self.assertIsNotNone(dept)
        self.assertEqual(dept["dept_name"], "Software Engineering")
        self.assertEqual(dept["budget"], 100000.0)

    def test_employee_creation_and_retrieval(self):
        """Normal Case: Verify employee insert with department relationship."""
        emp_id = self.emp_repo.create(
            emp_code="EMP900",
            full_name="Test Person",
            department_id=self.dept_id,
            position="QA Engineer",
            email="test.person@test.com",
            phone="+84-900-111-222",
            join_date="2026-01-01",
            status="Active",
            hourly_rate=35.0,
        )
        self.assertGreater(emp_id, 0)
        emp = self.emp_repo.get_by_code("EMP900")
        self.assertEqual(emp["full_name"], "Test Person")
        self.assertEqual(emp["dept_code"], "ENG")

    def test_duplicate_employee_code_constraint(self):
        """Error Case: Inserting duplicate employee code must raise IntegrityError."""
        self.emp_repo.create(
            emp_code="EMP901",
            full_name="First User",
            department_id=self.dept_id,
            position="Dev",
            email="first@test.com",
            phone="12345678",
            join_date="2026-01-01",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.emp_repo.create(
                emp_code="EMP901",  # Duplicate code
                full_name="Second User",
                department_id=self.dept_id,
                position="Dev",
                email="second@test.com",
                phone="87654321",
                join_date="2026-01-01",
            )

    def test_foreign_key_restricts_department_deletion(self):
        """Error Case: Cannot delete department while employees are linked to it."""
        self.emp_repo.create(
            emp_code="EMP902",
            full_name="Linked User",
            department_id=self.dept_id,
            position="Dev",
            email="linked@test.com",
            phone="12345678",
            join_date="2026-01-01",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.dept_repo.delete(self.dept_id)


class TestDataValidator(unittest.TestCase):
    """Test business validation rules, regular expressions, and boundary values."""

    def setUp(self):
        self.validator = DataValidator()

    def test_emp_code_normal(self):
        """Normal Case: Standard codes."""
        valid, _ = self.validator.validate_emp_code("EMP999")  # Unassigned code
        self.assertTrue(valid)
        valid, _ = self.validator.validate_emp_code("DEV_99")
        self.assertTrue(valid)

    def test_emp_code_boundaries(self):
        """Boundary Case: Minimum 3 chars, Maximum 12 chars."""
        valid, _ = self.validator.validate_emp_code("E01")  # 3 chars
        self.assertTrue(valid)
        valid, _ = self.validator.validate_emp_code("E12345678901")  # 12 chars
        self.assertTrue(valid)
        valid, _ = self.validator.validate_emp_code("AB")  # 2 chars -> Too short
        self.assertFalse(valid)
        valid, _ = self.validator.validate_emp_code("TOOLONG1234567")  # 14 chars -> Too long
        self.assertFalse(valid)

    def test_email_normal_and_errors(self):
        """Normal and Error Cases for Email format."""
        valid, _ = self.validator.validate_email("user.name@company.com")
        self.assertTrue(valid)
        valid, _ = self.validator.validate_email("invalid-email")
        self.assertFalse(valid)
        valid, _ = self.validator.validate_email("missing@tld")
        self.assertFalse(valid)
        valid, _ = self.validator.validate_email("")
        self.assertFalse(valid)

    def test_hourly_rate_boundaries_and_errors(self):
        """Boundary and Error Cases: Non-negative and upper bound."""
        valid, _ = self.validator.validate_hourly_rate(0.0)  # Min edge
        self.assertTrue(valid)
        valid, _ = self.validator.validate_hourly_rate("10000.0")  # Max edge
        self.assertTrue(valid)
        valid, _ = self.validator.validate_hourly_rate(-1.5)  # Negative
        self.assertFalse(valid)
        valid, _ = self.validator.validate_hourly_rate(10001.0)  # Over limit
        self.assertFalse(valid)
        valid, _ = self.validator.validate_hourly_rate("not-a-number")
        self.assertFalse(valid)

    def test_date_validation_boundaries(self):
        """Boundary and Error Cases for Date string."""
        valid, _ = self.validator.validate_date("2026-10-22")
        self.assertTrue(valid)
        valid, _ = self.validator.validate_date("1950-01-01")  # Min year boundary
        self.assertTrue(valid)
        valid, _ = self.validator.validate_date("2100-12-31")  # Max year boundary
        self.assertTrue(valid)
        valid, _ = self.validator.validate_date("2026-02-30")  # Nonexistent leap day
        self.assertFalse(valid)
        valid, _ = self.validator.validate_date("22-10-2026")  # Wrong format
        self.assertFalse(valid)


class TestAttendanceBusinessRules(unittest.TestCase):
    """Test punctuality logic, grace periods, late minute arithmetic, and cooldown."""

    def setUp(self):
        self.att_service = AttendanceService()

    def test_on_time_punctuality(self):
        """Normal Case: Check-in before standard shift start (08:30) is ON_TIME."""
        dt = datetime(2026, 10, 22, 8, 15, 0)
        status, late_mins = self.att_service.compute_late_minutes(dt)
        self.assertEqual(status, "ON_TIME")
        self.assertEqual(late_mins, 0)

    def test_grace_period_punctuality(self):
        """Boundary Case: Check-in exactly at grace cutoff (08:45) is ON_TIME."""
        dt_boundary = datetime(2026, 10, 22, 8, 45, 0)
        status, late_mins = self.att_service.compute_late_minutes(dt_boundary)
        self.assertEqual(status, "ON_TIME")
        self.assertEqual(late_mins, 0)

    def test_late_check_in_calculation(self):
        """Boundary & Normal Cases: Late check-in after grace cutoff."""
        # 1 minute past grace (08:46) -> 16 minutes late from scheduled 08:30
        dt_late_edge = datetime(2026, 10, 22, 8, 46, 0)
        status, late_mins = self.att_service.compute_late_minutes(dt_late_edge)
        self.assertEqual(status, "LATE")
        self.assertEqual(late_mins, 16)

        # 09:00 AM -> 30 minutes late
        dt_late_half_hour = datetime(2026, 10, 22, 9, 0, 0)
        status, late_mins = self.att_service.compute_late_minutes(dt_late_half_hour)
        self.assertEqual(status, "LATE")
        self.assertEqual(late_mins, 30)

    def test_work_hours_duration(self):
        """The standard shift records eight hours after the configured lunch break."""
        t1 = datetime(2026, 10, 22, 8, 30, 0)
        t2 = datetime(2026, 10, 22, 17, 30, 0)
        hours = self.att_service.calculate_work_hours(t1, t2)
        self.assertEqual(hours, 8.0)

        # 8 hours 15 minutes elapsed, less the one-hour lunch break.
        t3 = datetime(2026, 10, 22, 16, 45, 0)
        hours_fraction = self.att_service.calculate_work_hours(t1, t3)
        self.assertEqual(hours_fraction, 7.25)

    def test_work_hours_subtracts_only_actual_lunch_overlap(self):
        cases = (
            (datetime(2026, 10, 22, 11, 30), datetime(2026, 10, 22, 12, 30), 0.5),
            (datetime(2026, 10, 22, 12, 30), datetime(2026, 10, 22, 13, 30), 0.5),
            (datetime(2026, 10, 22, 8, 30), datetime(2026, 10, 22, 12, 0), 3.5),
            (datetime(2026, 10, 22, 13, 0), datetime(2026, 10, 22, 17, 30), 4.5),
            (datetime(2026, 10, 22, 11, 0), datetime(2026, 10, 22, 12, 0), 1.0),
            (datetime(2026, 10, 22, 13, 0), datetime(2026, 10, 22, 14, 0), 1.0),
            (datetime(2026, 10, 22, 12, 0), datetime(2026, 10, 22, 13, 0), 0.0),
            (datetime(2026, 10, 22, 14, 0), datetime(2026, 10, 22, 13, 0), 0.0),
        )
        for checkin, checkout, expected in cases:
            with self.subTest(checkin=checkin, checkout=checkout):
                self.assertEqual(
                    self.att_service.calculate_work_hours(checkin, checkout),
                    expected,
                )

    def test_work_hours_subtracts_lunch_on_each_day_of_multiday_interval(self):
        checkin = datetime(2026, 10, 22, 11, 30)
        checkout = datetime(2026, 10, 23, 13, 30)
        self.assertEqual(self.att_service.calculate_work_hours(checkin, checkout), 24.0)

    def test_cooldown_duplicate_check_in(self):
        """Boundary & Security Case: Prevent duplicate scans within 5-minute cooldown window."""
        from unittest.mock import MagicMock
        mock_att_repo = MagicMock()
        mock_att_repo.get_last_record.return_value = {
            "check_in_time": "2026-10-22 08:30:00",
            "check_out_time": None
        }
        service = AttendanceService(att_repo=mock_att_repo)
        
        # 2 minutes later -> blocked
        current_dt_blocked = datetime(2026, 10, 22, 8, 32, 0)
        is_blocked, reason = service.check_cooldown(employee_id=1, current_dt=current_dt_blocked)
        self.assertTrue(is_blocked)
        self.assertIn("Cooldown active", reason)

        # 6 minutes later -> allowed
        current_dt_allowed = datetime(2026, 10, 22, 8, 36, 0)
        is_blocked_allowed, _ = service.check_cooldown(employee_id=1, current_dt=current_dt_allowed)
        self.assertFalse(is_blocked_allowed)

    def test_check_out_modes_record_end_time_and_work_hours(self):
        """Check-Out and SMART_AUTO complete an existing same-day attendance record."""
        from unittest.mock import MagicMock

        checkin_time = "2026-10-22 08:30:00"
        checkout_dt = datetime(2026, 10, 22, 17, 30, 0)
        employee = {"id": 1, "full_name": "Test Employee", "emp_code": "EMP900", "status": "Active"}
        today_record = {
            "id": 7,
            "check_in_time": checkin_time,
            "check_out_time": None,
            "status": "ON_TIME",
        }

        for mode in ("CHECK_OUT_ONLY", "SMART_AUTO"):
            with self.subTest(mode=mode):
                att_repo = MagicMock()
                emp_repo = MagicMock()
                log_repo = MagicMock()
                emp_repo.get_by_id.return_value = employee
                att_repo.get_last_record.return_value = today_record
                att_repo.get_today_record.return_value = today_record
                service = AttendanceService(att_repo, emp_repo, log_repo)

                result = service.process_attendance_event(
                    employee_id=1,
                    confidence=90.0,
                    mode=mode,
                    timestamp=checkout_dt,
                )

                self.assertTrue(result["success"])
                self.assertEqual(result["action"], "CHECK_OUT")
                self.assertEqual(result["work_hours"], 8.0)
                att_repo.update_check_out.assert_called_once()
                self.assertEqual(att_repo.update_check_out.call_args.kwargs["time_str"], "2026-10-22 17:30:00")
                self.assertEqual(att_repo.update_check_out.call_args.kwargs["work_hours"], 8.0)
                log_repo.log.assert_called_once()


class TestFaceRecognitionPipeline(unittest.TestCase):
    """Test Computer Vision pipeline, Haar detection, and LBPH predictions."""

    @classmethod
    def setUpClass(cls):
        cls.face_service = FaceService()

    def test_haar_cascade_empty_frame(self):
        """Error Case: None or empty image frame returns empty detection."""
        res = self.face_service.process_frame(None)
        self.assertEqual(res["status"], "FAILED_NO_FACE")

    def test_blank_corrupted_image(self):
        """Error Case: Blank uniform image detected as FAILED_NO_FACE."""
        test_blank = config.SYNTHETIC_DIR / "test_blank_corrupted.png"
        if not test_blank.exists():
            self.skipTest("Optional blank benchmark image is not present.")
        import cv2
        img = cv2.imread(str(test_blank))
        res = self.face_service.process_frame(img)
        self.assertEqual(res["status"], "FAILED_NO_FACE")

    def test_multiple_faces_rejection(self):
        """Security Case: Composite image with 2 faces rejected as FAILED_MULTIPLE_FACES."""
        test_multi = config.SYNTHETIC_DIR / "test_multiple_faces.png"
        if not test_multi.exists():
            self.skipTest("Optional multi-face benchmark image is not present.")
        import cv2
        img = cv2.imread(str(test_multi))
        res = self.face_service.process_frame(img)
        self.assertEqual(res["status"], "FAILED_MULTIPLE_FACES")

    def test_enrolled_face_recognition(self):
        """Normal Case: Valid enrolled test benchmark face predicts correct employee."""
        test_emp1 = config.SYNTHETIC_DIR / "test_EMP001_valid.png"
        if not test_emp1.exists():
            self.skipTest("Optional enrolled benchmark image is not present.")
        import cv2
        img = cv2.imread(str(test_emp1))
        res = self.face_service.process_frame(img)
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["emp_code"], "EMP001")
        self.assertLessEqual(res["distance"], config.FACE_DISTANCE_THRESHOLD)

    def test_unregistered_intruder_rejection(self):
        """Security Case: Unregistered stranger face rejected as FAILED_UNKNOWN_FACE."""
        test_unk = config.SYNTHETIC_DIR / "test_unknown_intruder.png"
        if not test_unk.exists():
            self.skipTest("Optional unknown-face benchmark image is not present.")
        import cv2
        img = cv2.imread(str(test_unk))
        res = self.face_service.process_frame(img)
        self.assertEqual(res["status"], "FAILED_UNKNOWN_FACE")
        self.assertGreater(res["distance"], config.FACE_DISTANCE_THRESHOLD)


class TestGuidedEnrolmentSettings(unittest.TestCase):
    """Validate the guided capture plan used by the face enrolment screen."""

    def test_three_poses_capture_fifteen_samples(self):
        self.assertEqual(
            config.ENROLMENT_POSES,
            (
                "Look straight at the camera",
                "Turn your head slightly left",
                "Turn your head slightly right",
            ),
        )
        self.assertEqual(config.ENROLMENT_SAMPLES_PER_POSE, 5)
        self.assertEqual(config.ENROLMENT_SAMPLE_COUNT, 15)

    def test_default_it_departments_are_distinct(self):
        codes = [code for code, _, _ in config.DEFAULT_DEPARTMENTS]
        self.assertIn(("OPS", "IT Operations", "Head Office"), config.DEFAULT_DEPARTMENTS)
        self.assertIn(("ENG", "Software Engineering", "Engineering"), config.DEFAULT_DEPARTMENTS)
        self.assertEqual(len(codes), len(set(codes)))

    def test_default_department_setup_preserves_legacy_department_records(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        db = DatabaseManager(Path(temp_dir.name) / "legacy_department.db")
        db.initialize_schema()
        dept_repo = DepartmentRepository(db)
        legacy_id = dept_repo.create("GEN", "General", "Main Office", 2500.0)

        main_module.ensure_default_departments(dept_repo)

        legacy = dept_repo.get_by_code("GEN")
        self.assertIsNotNone(legacy)
        self.assertEqual(legacy["id"], legacy_id)
        self.assertEqual(legacy["dept_name"], "General")
        self.assertEqual(legacy["budget"], 2500.0)
        self.assertIsNotNone(dept_repo.get_by_code("OPS"))

    def test_face_capture_requires_centered_sufficiently_large_face(self):
        preview = (480, 360)
        self.assertTrue(face_fits_capture_guide((170, 80, 140, 180), (360, 480, 3), preview))
        self.assertFalse(face_fits_capture_guide((20, 80, 140, 180), (360, 480, 3), preview))
        self.assertFalse(face_fits_capture_guide((210, 140, 50, 60), (360, 480, 3), preview))
        self.assertFalse(face_fits_capture_guide((170, 80, 140, 180), (0, 480, 3), preview))

    def test_profile_capture_uses_wider_bounding_box_and_accepts_side_pose(self):
        frame_shape = (480, 640, 3)
        preview = (480, 360)
        profile_bbox = (300, 100, 60, 150)

        capture_bbox = expand_profile_face_bbox(profile_bbox, frame_shape)

        self.assertGreater(capture_bbox[2], profile_bbox[2])
        self.assertLessEqual(capture_bbox[0], profile_bbox[0])
        self.assertTrue(face_fits_capture_guide(capture_bbox, frame_shape, preview))

    def test_profile_capture_box_stays_inside_frame(self):
        frame_shape = (240, 320, 3)
        capture_bbox = expand_profile_face_bbox((4, 20, 42, 100), frame_shape)
        x, y, width, height = capture_bbox
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)
        self.assertLessEqual(x + width, frame_shape[1])
        self.assertLessEqual(y + height, frame_shape[0])

    def test_attendance_success_message_matches_completed_action(self):
        employee = {"full_name": "Test Employee", "emp_code": "EMP123"}
        check_in = attendance_success_message(
            {
                "success": True,
                "action": "CHECK_IN",
                "status": "LATE",
                "late_minutes": 8,
                "time": "2026-11-03 08:38:00",
                "employee": employee,
            }
        )
        self.assertIsNotNone(check_in)
        self.assertEqual(check_in[0], "Check-in successful")
        self.assertIn("08:38:00", check_in[1])
        self.assertIn("Late by 8 minute(s)", check_in[1])

        check_out = attendance_success_message(
            {
                "success": True,
                "action": "CHECK_OUT",
                "time": "2026-11-03 17:30:00",
                "work_hours": 8.5,
                "employee": employee,
            }
        )
        self.assertIsNotNone(check_out)
        self.assertEqual(check_out[0], "Check-out successful")
        self.assertIn("17:30:00", check_out[1])
        self.assertIn("8.50 hour(s)", check_out[1])

        self.assertIsNone(
            attendance_success_message(
                {"success": False, "action": "COOLDOWN", "employee": employee}
            )
        )
        self.assertIsNone(
            attendance_success_message(
                {"success": True, "action": "COMPLETED_TODAY", "employee": employee}
            )
        )

    def test_reset_demo_data_keeps_only_owner_profile(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        test_db_path = Path(temp_dir.name) / "demo_reset_test.db"

        db = DatabaseManager(test_db_path)
        db.initialize_schema()

        dept_repo = DepartmentRepository(db)
        emp_repo = EmployeeRepository(db)
        dept_id = dept_repo.create("DEMO", "Demo Department", "HQ")
        emp_repo.create(
            "EMP999",
            "Demo Employee",
            dept_id,
            "Intern",
            "demo@company.test",
            "123456789",
            "2026-01-01",
        )

        with db.session() as conn:
            conn.execute(
                "INSERT INTO attendance (employee_id, attendance_date, check_in_time, status, work_hours) VALUES (?, ?, ?, ?, ?)",
                (1, "2026-10-28", "2026-10-28 08:30:00", "LATE", 8.25),
            )
            conn.execute(
                "INSERT INTO recognition_logs (attempt_mode, employee_id, confidence_score, distance, status) VALUES (?, ?, ?, ?, ?)",
                ("LIVE_CAM", 1, 92.0, 10.0, "SUCCESS"),
            )

        reset_demo_data(db)

        self.assertEqual(len(emp_repo.get_all()), 0)

        emp_repo.create(
            "EMP001",
            "Phung Tuan Kiet",
            dept_id,
            "Project Owner",
            "phungtuankiet11@gmail.com",
            "0338455468",
            "2023-06-03",
            "Active",
            0.0,
        )
        self.assertEqual(len(emp_repo.get_all()), 1)
        self.assertEqual(emp_repo.get_by_code("EMP001")["full_name"], "Phung Tuan Kiet")

        with db.session() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0], 0)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM recognition_logs").fetchone()[0], 0)

    def test_application_bootstrap_preserves_employees_and_attendance(self):
        """Application restarts must not erase staff or same-day check-in records."""
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            db = DatabaseManager(temp_path / "bootstrap_test.db")
            db.initialize_schema()
            dept_repo = DepartmentRepository(db)
            emp_repo = EmployeeRepository(db)
            dept_id = dept_repo.create("OPS", "IT Operations", "HQ")
            owner_id = emp_repo.create(
                "EMP001",
                "Existing Owner Name",
                dept_id,
                "Existing Owner Role",
                "existing.owner@example.test",
                "0338000001",
                "2020-02-02",
                "Inactive",
                47.5,
            )
            emp_repo.create(
                "EMP002",
                "Second Employee",
                dept_id,
                "Engineer",
                "second.employee@company.test",
                "0338000000",
                "2026-01-01",
            )
            with db.session() as conn:
                conn.execute(
                    "INSERT INTO attendance (employee_id, attendance_date, check_in_time, status) VALUES (?, ?, ?, ?)",
                    (owner_id, "2026-10-29", "2026-10-29 08:30:00", "ON_TIME"),
                )
                conn.execute(
                    "INSERT INTO recognition_logs (attempt_mode, employee_id, confidence_score, distance, status) VALUES (?, ?, ?, ?, ?)",
                    ("LIVE_CAM", owner_id, 90.0, 10.0, "SUCCESS"),
                )

            model_path = temp_path / "model.yml"
            label_map_path = temp_path / "label_map.json"
            model_path.touch()
            label_map_path.touch()
            with (
                patch.object(main_module, "DatabaseManager", return_value=db),
                patch.object(main_module.config, "MODEL_PATH", model_path),
                patch.object(main_module.config, "LABEL_MAP_PATH", label_map_path),
                patch.object(main_module.config, "FACE_DATASET_DIR", temp_path / "face_dataset"),
            ):
                main_module.bootstrap_environment()

            employees = emp_repo.get_all()
            self.assertEqual(len(employees), 2 + len(config.DEMO_EMPLOYEES))
            preserved_owner = emp_repo.get_by_code("EMP001")
            self.assertEqual(preserved_owner["full_name"], "Existing Owner Name")
            self.assertEqual(preserved_owner["position"], "Existing Owner Role")
            self.assertEqual(preserved_owner["email"], "existing.owner@example.test")
            self.assertEqual(preserved_owner["phone"], "0338000001")
            self.assertEqual(preserved_owner["join_date"], "2020-02-02")
            self.assertEqual(preserved_owner["status"], "Inactive")
            self.assertEqual(preserved_owner["hourly_rate"], 47.5)
            demo_employees = [
                emp for emp in employees if emp["emp_code"].startswith("DEMO")
            ]
            self.assertEqual(len(demo_employees), 10)
            self.assertTrue(all(emp["face_enrolled"] == 0 for emp in demo_employees))
            self.assertTrue(all(emp["position"].startswith("Demo - ") for emp in demo_employees))

            with (
                patch.object(main_module, "DatabaseManager", return_value=db),
                patch.object(main_module.config, "MODEL_PATH", model_path),
                patch.object(main_module.config, "LABEL_MAP_PATH", label_map_path),
                patch.object(main_module.config, "FACE_DATASET_DIR", temp_path / "face_dataset"),
            ):
                main_module.bootstrap_environment()
            self.assertEqual(len(emp_repo.get_all()), 2 + len(config.DEMO_EMPLOYEES))

            with db.session() as conn:
                total_attendance = conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
                self.assertGreater(total_attendance, 1)
                demo_attendance = conn.execute(
                    """
                    SELECT COUNT(*)
                    FROM attendance a
                    JOIN employees e ON e.id = a.employee_id
                    WHERE e.emp_code LIKE 'DEMO%'
                      AND a.notes LIKE '[DEMO SAMPLE]%'
                    """
                ).fetchone()[0]
                self.assertGreater(demo_attendance, 0)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM recognition_logs").fetchone()[0], 1)

            with (
                patch.object(main_module, "DatabaseManager", return_value=db),
                patch.object(main_module.config, "MODEL_PATH", model_path),
                patch.object(main_module.config, "LABEL_MAP_PATH", label_map_path),
                patch.object(main_module.config, "FACE_DATASET_DIR", temp_path / "face_dataset"),
            ):
                main_module.bootstrap_environment()
            with db.session() as conn:
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0],
                    total_attendance,
                )

    def test_main_retrain_flag_is_forwarded_to_bootstrap(self):
        """The launcher can request model retraining before opening the GUI."""
        from unittest.mock import patch

        with (
            patch.object(main_module, "bootstrap_environment") as bootstrap,
            patch.object(main_module, "HRMAppWindow") as app_window,
        ):
            main_module.main(["--retrain-model"])

        bootstrap.assert_called_once_with(retrain_model=True)
        app_window.assert_called_once_with()
        app_window.return_value.mainloop.assert_called_once_with()

    def test_main_default_does_not_force_model_retraining(self):
        """The default launcher path preserves the existing no-retrain behavior."""
        from unittest.mock import patch

        with (
            patch.object(main_module, "bootstrap_environment") as bootstrap,
            patch.object(main_module, "HRMAppWindow") as app_window,
        ):
            main_module.main([])

        bootstrap.assert_called_once_with(retrain_model=False)
        app_window.assert_called_once_with()
        app_window.return_value.mainloop.assert_called_once_with()

    def test_synthetic_face_references_and_attendance_are_safe_and_idempotent(self):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            db = DatabaseManager(temp_path / "demo_data_test.db")
            db.initialize_schema()
            dept_repo = DepartmentRepository(db)
            emp_repo = EmployeeRepository(db)
            for dept_code, dept_name, location in config.DEFAULT_DEPARTMENTS:
                dept_repo.create(dept_code, dept_name, location)
            main_module.ensure_demo_employees(dept_repo, emp_repo)

            face_root = temp_path / "face_dataset"
            self.assertEqual(
                ensure_demo_face_references(face_root),
                len(config.DEMO_EMPLOYEES),
            )
            for profile in config.DEMO_EMPLOYEES:
                employee_folder = face_root / profile[0]
                avatar = employee_folder / "reference_portraits" / "synthetic_avatar.png"
                readme = employee_folder / "reference_portraits" / "README.txt"
                self.assertTrue(avatar.is_file())
                self.assertTrue(readme.is_file())
                self.assertEqual(list(employee_folder.glob("*.png")), [])
            self.assertEqual(ensure_demo_face_references(face_root), 0)

            att_repo = AttendanceRepository(db)
            today = date(2026, 11, 2)
            inserted = ensure_demo_attendance(att_repo, emp_repo, today=today, workdays=3)
            self.assertGreater(inserted, 0)
            self.assertEqual(
                ensure_demo_attendance(att_repo, emp_repo, today=today, workdays=3),
                0,
            )
            with db.session() as conn:
                sample_rows = conn.execute(
                    """
                    SELECT COUNT(*)
                    FROM attendance a
                    JOIN employees e ON e.id = a.employee_id
                    WHERE e.emp_code LIKE 'DEMO%'
                      AND a.notes LIKE '%[DEMO SAMPLE]%'
                      AND a.check_out_time IS NOT NULL
                    """
                ).fetchone()[0]
                self.assertEqual(sample_rows, inserted)
                sample = conn.execute(
                    """
                    SELECT check_in_time, check_out_time, work_hours
                    FROM attendance
                    WHERE notes LIKE '%[DEMO SAMPLE]%'
                    LIMIT 1
                    """
                ).fetchone()
                self.assertEqual(
                    sample["work_hours"],
                    AttendanceService().calculate_work_hours(
                        datetime.strptime(sample["check_in_time"], "%Y-%m-%d %H:%M:%S"),
                        datetime.strptime(sample["check_out_time"], "%Y-%m-%d %H:%M:%S"),
                    ),
                )

    def test_report_formats_pending_check_out(self):
        self.assertEqual(format_attendance_time(None, "In Progress"), "In Progress")
        self.assertEqual(format_attendance_time("", "In Progress"), "In Progress")
        self.assertEqual(
            format_attendance_time("2026-11-02 15:30:45", "N/A"),
            "15:30:45",
        )


class TestExportService(unittest.TestCase):
    """Test report generation and CSV formatted exports."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.export_service = ExportService()
        self.test_export_csv = Path(self.temp_dir.name) / "unit_test_attendance.csv"

    def test_export_attendance_csv_format(self):
        """Normal Case: CSV export generates academic header, data columns, and KPI footer."""
        sample_records = [
            {
                "id": 1,
                "emp_code": "EMP001",
                "full_name": "Alice Nguyen",
                "dept_name": "Software Engineering",
                "attendance_date": "2026-10-22",
                "check_in_time": "2026-10-22 08:25:00",
                "check_out_time": "2026-10-22 17:30:00",
                "status": "ON_TIME",
                "work_hours": 8.08,
                "late_minutes": 0,
                "check_in_confidence": 96.5,
                "check_out_confidence": 95.0,
                "notes": "Verified Attendance",
            }
        ]

        out_path = self.export_service.export_attendance_csv(sample_records, str(self.test_export_csv))
        self.assertTrue(Path(out_path).exists())

        with open(out_path, "r", encoding="utf-8-sig") as f:
            content = f.read()

        # Check Academic & Course Metadata
        self.assertIn("Programming with Python (IIT3241)", content)
        self.assertIn("Effective Work Duration (hours)", content)
        self.assertIn("Alice Nguyen", content)
        self.assertIn("--- SUMMARY KPI METRICS ---", content)

    def test_attendance_csv_derives_effective_hours_without_changing_source_record(self):
        record = {
            "id": 8,
            "emp_code": "DEMO001",
            "full_name": "Sample Employee",
            "dept_name": "IT Operations",
            "attendance_date": "2026-10-22",
            "check_in_time": "2026-10-22 08:30:00",
            "check_out_time": "2026-10-22 17:30:00",
            "status": "ON_TIME",
            "work_hours": 9.0,
            "late_minutes": 0,
            "check_in_confidence": None,
            "check_out_confidence": None,
            "notes": "[DEMO SAMPLE] Existing sample",
        }
        out_path = Path(self.temp_dir.name) / "effective_hours.csv"

        self.export_service.export_attendance_csv([record], str(out_path))

        content = out_path.read_text(encoding="utf-8-sig")
        self.assertIn(",8.00,", content)
        self.assertNotIn(",9.00,", content)
        self.assertEqual(record["work_hours"], 9.0)

    def test_recognition_metrics_and_csv_use_operational_outcome_labels(self):
        db = DatabaseManager(Path(self.temp_dir.name) / "recognition_metrics.db")
        db.initialize_schema()
        log_repo = RecognitionLogRepository(db)
        with db.session() as conn:
            conn.executemany(
                """
                INSERT INTO recognition_logs
                    (attempt_mode, confidence_score, distance, status)
                VALUES (?, ?, ?, ?)
                """,
                (
                    ("LIVE_CAM", 82.0, 20.0, "SUCCESS"),
                    ("LIVE_CAM", 0.0, 999.0, "FAILED_NO_FACE"),
                    ("LIVE_CAM", 85.0, 18.0, "COOLDOWN_BLOCKED"),
                ),
            )

        metrics = log_repo.get_evaluation_metrics()
        self.assertEqual(metrics["total_attempts"], 3)
        self.assertEqual(metrics["successful_attempts"], 1)
        self.assertEqual(metrics["non_success_attempts"], 2)
        self.assertEqual(metrics["success_rate_pct"], 33.3)
        self.assertEqual(metrics["non_success_rate_pct"], 66.7)
        self.assertEqual(metrics["avg_success_match_score_pct"], 82.0)
        self.assertNotIn("true_match_rate_pct", metrics)
        self.assertNotIn("failed_match_rate_pct", metrics)

        output = Path(self.temp_dir.name) / "recognition_diagnostics.csv"
        export_service = ExportService(log_repo=log_repo)
        export_service.export_recognition_logs_csv(log_repo.get_recent(), str(output))
        content = output.read_text(encoding="utf-8-sig")
        self.assertIn("Successful Scan Rate", content)
        self.assertIn("Non-Success Outcome Rate", content)
        self.assertIn("Operational log metrics, not model accuracy", content)
        self.assertNotIn("True Positive", content)
        self.assertNotIn("True Match Rate", content)


class TestEmployeeCsvImportService(unittest.TestCase):
    """Test employee CSV validation, insert/update behavior, and error handling."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(Path(self.temp_dir.name) / "hrm_import_test.db")
        self.db.initialize_schema()
        self.dept_repo = DepartmentRepository(self.db)
        self.emp_repo = EmployeeRepository(self.db)
        self.eng_department_id = self.dept_repo.create(
        "ENG", "Software Engineering", "Engineering"
        )
        self.dept_repo.create("OPS", "IT Operations", "Head Office")
        self.import_service = EmployeeCsvImportService(self.emp_repo, self.dept_repo)
        self.csv_path = Path(self.temp_dir.name) / "import.csv"

    def tearDown(self):
        self.temp_dir.cleanup()

    def _write_csv(self, content: str, filename: str = "import.csv") -> Path:
        path = self.csv_path.with_name(filename)
        path.write_text(content, encoding="utf-8-sig")
        return path

    def test_import_inserts_and_resolves_department_code_or_name(self):
        path = self._write_csv(
        "Emp Code,Full Name,Department,Position,Email,Phone,Join Date,Status,Hourly Rate\n"
        "CSV1001,Alex Sample,ENG,Software Engineer,alex.sample@example.com,"
        "0000000101,2025-01-15,Active,30.50\n"
        "CSV1002,Jamie Sample,IT Operations - Head Office,Support Engineer,"
        "jamie.sample@example.com,0000000102,2025-02-01,Inactive,25\n"
        )

        result = self.import_service.import_file(path)

        self.assertEqual(result.inserted, 2)
        self.assertEqual(result.updated, 0)
        self.assertEqual(result.imported_count, 2)
        self.assertEqual(result.skipped_rows, [])
        self.assertIsNotNone(result.first_employee_id)
        alex = self.emp_repo.get_by_code("CSV1001")
        self.assertEqual(alex["department_id"], self.eng_department_id)
        self.assertEqual(alex["status"], "Active")
        self.assertEqual(alex["hourly_rate"], 30.5)
        self.assertEqual(alex["face_enrolled"], 0)

    def test_existing_employee_is_updated_without_resetting_face_enrollment(self):
        employee_id = self.emp_repo.create(
        emp_code="CSV1003",
        full_name="Before Import",
        department_id=self.eng_department_id,
        position="Developer",
        email="existing@example.com",
        phone="0000000103",
        join_date="2025-01-01",
        )
        self.emp_repo.update_face_enrolled(employee_id, True)
        path = self._write_csv(
        "Emp Code,Full Name,Department,Position,Email,Phone,Join Date\n"
        "csv1003,After Import,ENG,Senior Developer,existing@example.com,"
        "0000000199,2025-03-01\n"
        )

        result = self.import_service.import_file(path)

        employee = self.emp_repo.get_by_code("CSV1003")
        self.assertEqual(result.inserted, 0)
        self.assertEqual(result.updated, 1)
        self.assertEqual(employee["full_name"], "After Import")
        self.assertEqual(employee["face_enrolled"], 1)

    def test_invalid_row_is_skipped_without_aborting_valid_rows(self):
        self.emp_repo.create(
        emp_code="CSV1004",
        full_name="Existing Person",
        department_id=self.eng_department_id,
        position="Developer",
        email="taken@example.com",
        phone="0000000104",
        join_date="2025-01-01",
        )
        path = self._write_csv(
        "Emp Code,Full Name,Department,Position,Email,Phone,Join Date\n"
        "CSV1005,Duplicate Email,ENG,Developer,taken@example.com,"
        "0000000105,2025-01-01\n"
        "CSV1006,Valid Person,ENG,Developer,valid@example.com,"
        "0000000106,2025-01-01\n"
        )

        result = self.import_service.import_file(path)

        self.assertEqual(result.inserted, 1)
        self.assertEqual(
            result.skipped_rows,
            [
                "Row 2: Email 'taken@example.com' is already registered to another employee."
            ],
        )
        self.assertIsNone(self.emp_repo.get_by_code("CSV1005"))
        self.assertIsNotNone(self.emp_repo.get_by_code("CSV1006"))

    def test_file_name_must_match_exactly(self):
        path = self._write_csv(
            "Emp Code,Full Name,Department,Position,Email,Phone,Join Date\n",
            filename="employees.csv",
        )

        with self.assertRaises(InvalidImportFilenameError):
            self.import_service.import_file(path)

    def test_missing_required_column_is_reported(self):
        path = self._write_csv(
            "Emp Code,Full Name,Department,Email,Phone,Join Date\n"
        )

        with self.assertRaisesRegex(EmployeeCsvImportError, "Position"):
            self.import_service.import_file(path)


def run_tests():
    """Run all test suites with verbose output."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTest(loader.loadTestsFromTestCase(TestDatabaseAndRelationalIntegrity))
    suite.addTest(loader.loadTestsFromTestCase(TestDataValidator))
    suite.addTest(loader.loadTestsFromTestCase(TestAttendanceBusinessRules))
    suite.addTest(loader.loadTestsFromTestCase(TestFaceRecognitionPipeline))
    suite.addTest(loader.loadTestsFromTestCase(TestGuidedEnrolmentSettings))
    suite.addTest(loader.loadTestsFromTestCase(TestExportService))
    suite.addTest(loader.loadTestsFromTestCase(TestEmployeeCsvImportService))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
