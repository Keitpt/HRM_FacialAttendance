"""
Attendance Business Rules Service
---------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Encapsulates shift rules, grace periods, cooldown constraints,
late minute calculations, working hour metrics, and state transitions.
"""

from datetime import datetime, timedelta, time
from typing import Dict, Any, Tuple, Optional
import config
from database.repositories import AttendanceRepository, EmployeeRepository, RecognitionLogRepository


def parse_attendance_timestamp(time_str: str) -> datetime:
    """Parse a stored attendance timestamp into a datetime object."""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unable to parse timestamp: {time_str}")


def calculate_work_hours(checkin_dt: datetime, checkout_dt: datetime) -> float:
    """Calculate elapsed hours minus the configured lunch-break overlap."""
    if checkout_dt <= checkin_dt:
        return 0.0

    break_start_hour, break_start_minute = map(int, config.LUNCH_BREAK_START.split(":"))
    break_end_hour, break_end_minute = map(int, config.LUNCH_BREAK_END.split(":"))
    break_start_time = time(break_start_hour, break_start_minute)
    break_end_time = time(break_end_hour, break_end_minute)
    if break_end_time <= break_start_time:
        raise ValueError("LUNCH_BREAK_END must be later than LUNCH_BREAK_START.")

    break_seconds = 0.0
    current_day = checkin_dt.date()
    final_day = checkout_dt.date()
    while current_day <= final_day:
        break_start = datetime.combine(current_day, break_start_time)
        break_end = datetime.combine(current_day, break_end_time)
        overlap_start = max(checkin_dt, break_start)
        overlap_end = min(checkout_dt, break_end)
        if overlap_end > overlap_start:
            break_seconds += (overlap_end - overlap_start).total_seconds()
        if current_day == final_day:
            break
        current_day += timedelta(days=1)

    elapsed_seconds = (checkout_dt - checkin_dt).total_seconds()
    return round(max(0.0, elapsed_seconds - break_seconds) / 3600.0, 2)


def effective_work_hours(record: Dict[str, Any]) -> float:
    """Derive effective hours from saved timestamps without changing the record."""
    checkin = record.get("check_in_time")
    checkout = record.get("check_out_time")
    if checkin and checkout:
        return calculate_work_hours(
            parse_attendance_timestamp(checkin),
            parse_attendance_timestamp(checkout),
        )
    return max(0.0, float(record.get("work_hours") or 0.0))


class AttendanceService:
    """Service handling attendance check-in/out logic, rules, and cooldown validation."""

    def __init__(
        self,
        att_repo: Optional[AttendanceRepository] = None,
        emp_repo: Optional[EmployeeRepository] = None,
        log_repo: Optional[RecognitionLogRepository] = None,
    ):
        self.att_repo = att_repo or AttendanceRepository()
        self.emp_repo = emp_repo or EmployeeRepository()
        self.log_repo = log_repo or RecognitionLogRepository()

        # Parse shift configuration
        self.shift_start_hour, self.shift_start_min = map(int, config.STANDARD_SHIFT_START.split(":"))
        self.shift_end_hour, self.shift_end_min = map(int, config.STANDARD_SHIFT_END.split(":"))
        self.grace_minutes = config.GRACE_PERIOD_MINUTES
        self.cooldown_minutes = config.ATTENDANCE_COOLDOWN_MINUTES

    def parse_time_obj(self, time_str: str) -> datetime:
        """Parse ISO/standard timestamp into datetime object."""
        return parse_attendance_timestamp(time_str)

    def compute_late_minutes(self, checkin_dt: datetime) -> Tuple[str, int]:
        """
        Evaluate punctuality based on standard shift start and grace period.
        
        Rules:
        - Shift starts at e.g. 08:30 AM
        - Grace period is 15 minutes (cutoff is 08:45 AM)
        - If check-in <= 08:45 AM: Status = 'ON_TIME', late_minutes = 0
        - If check-in > 08:45 AM: Status = 'LATE',
          late_minutes = difference in minutes between check-in and shift start (08:30)
        """
        shift_start_today = datetime.combine(
            checkin_dt.date(),
            time(self.shift_start_hour, self.shift_start_min)
        )
        grace_cutoff = shift_start_today + timedelta(minutes=self.grace_minutes)

        if checkin_dt <= grace_cutoff:
            return "ON_TIME", 0

        # Late: calculate difference from scheduled shift start
        late_delta = checkin_dt - shift_start_today
        late_mins = int(late_delta.total_seconds() // 60)
        return "LATE", max(0, late_mins)

    def calculate_work_hours(self, checkin_dt: datetime, checkout_dt: datetime) -> float:
        """Calculate effective decimal work hours after the configured lunch break."""
        return calculate_work_hours(checkin_dt, checkout_dt)

    def check_cooldown(self, employee_id: int, current_dt: datetime) -> Tuple[bool, Optional[str]]:
        """
        Prevent duplicate scans within ATTENDANCE_COOLDOWN_MINUTES.
        Returns: (is_blocked, reason_message)
        """
        last_record = self.att_repo.get_last_record(employee_id)
        if not last_record:
            return False, None

        # Check latest timestamp from last record (either check_out or check_in)
        latest_ts_str = last_record.get("check_out_time") or last_record.get("check_in_time")
        if not latest_ts_str:
            return False, None

        try:
            last_dt = self.parse_time_obj(latest_ts_str)
        except Exception:
            return False, None

        elapsed = (current_dt - last_dt).total_seconds() / 60.0
        if elapsed < self.cooldown_minutes:
            remaining = int(self.cooldown_minutes - elapsed) + 1
            return True, f"Cooldown active: please wait {remaining} minute(s) before scanning again."

        return False, None

    def process_attendance_event(
        self,
        employee_id: int,
        confidence: float,
        mode: str = "SMART_AUTO",  # 'SMART_AUTO', 'CHECK_IN_ONLY', 'CHECK_OUT_ONLY'
        timestamp: Optional[datetime] = None,
        source: str = "LIVE_CAM",   # 'LIVE_CAM' or 'STATIC_IMAGE'
    ) -> Dict[str, Any]:
        """
        Core attendance transaction processing method.
        
        Evaluates employee status, checks cooldown, logs audit trails,
        and registers check-in or check-out according to business rules.
        """
        now = timestamp or datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")

        emp = self.emp_repo.get_by_id(employee_id)
        if not emp:
            return {
                "success": False,
                "action": "ERROR",
                "message": f"Employee ID {employee_id} does not exist.",
            }

        if emp.get("status") != "Active":
            return {
                "success": False,
                "action": "BLOCKED",
                "message": f"Employee {emp['full_name']} is currently Inactive.",
            }

        # 1. Check Cooldown
        is_blocked, cooldown_msg = self.check_cooldown(employee_id, now)
        if is_blocked:
            self.log_repo.log(
                attempt_mode=source,
                employee_id=employee_id,
                confidence_score=confidence,
                distance=0.0,
                status="COOLDOWN_BLOCKED",
                failure_reason=cooldown_msg,
            )
            return {
                "success": False,
                "action": "COOLDOWN",
                "message": cooldown_msg,
                "employee": emp,
            }

        # Retrieve today's record
        today_record = self.att_repo.get_today_record(employee_id, date_str)

        # 2. Determine Action: Check-In vs Check-Out
        if mode == "CHECK_IN_ONLY":
            if today_record and today_record.get("check_in_time"):
                return {
                    "success": False,
                    "action": "ALREADY_CHECKED_IN",
                    "message": f"{emp['full_name']} already checked in today at {today_record['check_in_time']}.",
                    "record": today_record,
                    "employee": emp,
                }
            return self._execute_check_in(emp, date_str, time_str, now, confidence, source)

        elif mode == "CHECK_OUT_ONLY":
            if not today_record or not today_record.get("check_in_time"):
                return {
                    "success": False,
                    "action": "NO_CHECK_IN",
                    "message": f"Cannot Check Out: No check-in record found today for {emp['full_name']}.",
                    "employee": emp,
                }
            if today_record.get("check_out_time"):
                return {
                    "success": False,
                    "action": "ALREADY_CHECKED_OUT",
                    "message": f"{emp['full_name']} already checked out today at {today_record['check_out_time']}.",
                    "record": today_record,
                    "employee": emp,
                }
            return self._execute_check_out(emp, today_record, time_str, now, confidence, source)

        else:  # SMART_AUTO
            if not today_record:
                # No record today -> Perform Check-In
                return self._execute_check_in(emp, date_str, time_str, now, confidence, source)
            elif not today_record.get("check_out_time"):
                # Checked in but not checked out -> Perform Check-Out
                return self._execute_check_out(emp, today_record, time_str, now, confidence, source)
            else:
                # Both checked in and checked out
                return {
                    "success": False,
                    "action": "COMPLETED_TODAY",
                    "message": (
                        f"Attendance already completed for {emp['full_name']} today.\n"
                        f"In: {today_record['check_in_time']} | Out: {today_record['check_out_time']}"
                    ),
                    "record": today_record,
                    "employee": emp,
                }

    def _execute_check_in(
        self,
        emp: Dict[str, Any],
        date_str: str,
        time_str: str,
        now_dt: datetime,
        confidence: float,
        source: str,
    ) -> Dict[str, Any]:
        """Execute check-in database transaction and log recognition event."""
        status, late_minutes = self.compute_late_minutes(now_dt)
        notes = f"Check-In via {source}"
        if status == "LATE":
            notes += f" ({late_minutes} min late)"

        record_id = self.att_repo.insert_check_in(
            employee_id=emp["id"],
            date_str=date_str,
            time_str=time_str,
            status=status,
            late_minutes=late_minutes,
            confidence=confidence,
            notes=notes,
        )

        # Audit log
        self.log_repo.log(
            attempt_mode=source,
            employee_id=emp["id"],
            confidence_score=confidence,
            distance=0.0,
            status="SUCCESS",
            failure_reason="Check-In Recorded",
        )

        status_display = "ON TIME" if status == "ON_TIME" else f"LATE (+{late_minutes} mins)"

        return {
            "success": True,
            "action": "CHECK_IN",
            "status": status,
            "late_minutes": late_minutes,
            "record_id": record_id,
            "time": time_str,
            "employee": emp,
            "message": f"Check-In Registered: {emp['full_name']} ({status_display}) at {time_str[11:]}",
        }

    def _execute_check_out(
        self,
        emp: Dict[str, Any],
        today_record: Dict[str, Any],
        time_str: str,
        now_dt: datetime,
        confidence: float,
        source: str,
    ) -> Dict[str, Any]:
        """Execute check-out transaction and calculate total work duration."""
        checkin_dt = self.parse_time_obj(today_record["check_in_time"])
        work_hours = self.calculate_work_hours(checkin_dt, now_dt)

        # Status determination on check out:
        # Preserve 'LATE' if check-in was late; otherwise 'ON_TIME'
        final_status = today_record.get("status", "ON_TIME")
        if work_hours < config.HALF_DAY_THRESHOLD_HOURS:
            notes = f"Check-Out via {source} (Half-Day: {work_hours}h)"
        else:
            notes = f"Check-Out via {source} (Hours: {work_hours}h)"

        self.att_repo.update_check_out(
            record_id=today_record["id"],
            time_str=time_str,
            status=final_status,
            work_hours=work_hours,
            confidence=confidence,
            notes=notes,
        )

        # Audit log
        self.log_repo.log(
            attempt_mode=source,
            employee_id=emp["id"],
            confidence_score=confidence,
            distance=0.0,
            status="SUCCESS",
            failure_reason="Check-Out Recorded",
        )

        hours_int = int(work_hours)
        mins_int = int(round((work_hours - hours_int) * 60))

        return {
            "success": True,
            "action": "CHECK_OUT",
            "status": final_status,
            "work_hours": work_hours,
            "record_id": today_record["id"],
            "time": time_str,
            "employee": emp,
            "message": f"Check-Out Registered: {emp['full_name']} (Total: {hours_int}h {mins_int}m) at {time_str[11:]}",
        }

