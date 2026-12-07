"""
Report Export and Model Analytics Service
-----------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Generates comprehensive, formatted CSV reports for attendance history
and facial recognition diagnostic audit logs with explicit units and KPI summaries.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import config
from database.repositories import AttendanceRepository, RecognitionLogRepository
from services.attendance_service import effective_work_hours


class ExportService:
    """Handles export of business attendance logs and diagnostic error logs to CSV."""

    def __init__(
        self,
        att_repo: Optional[AttendanceRepository] = None,
        log_repo: Optional[RecognitionLogRepository] = None,
    ):
        self.att_repo = att_repo or AttendanceRepository()
        self.log_repo = log_repo or RecognitionLogRepository()

    def export_attendance_csv(
        self,
        records: List[Dict[str, Any]],
        output_filepath: Optional[str] = None,
        filter_summary: str = "All records",
    ) -> str:
        """
        Export filtered attendance records to CSV with academic header,
        standardized columns, units, and summary statistics footer.
        """
        if not output_filepath:
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filepath = str(config.EXPORTS_DIR / f"attendance_report_{timestamp_str}.csv")

        out_path = Path(output_filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        # Calculate summary statistics
        total_records = len(records)
        total_hours = sum(effective_work_hours(r) for r in records)
        total_late_mins = sum(int(r.get("late_minutes") or 0) for r in records)
        total_late_count = sum(1 for r in records if r.get("status") == "LATE")
        total_on_time_count = sum(1 for r in records if r.get("status") == "ON_TIME")
        avg_hours = round(total_hours / total_records, 2) if total_records > 0 else 0.0

        with open(out_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            # 1. Academic & System Metadata Header
            writer.writerow(["================================================================================"])
            writer.writerow([f"{config.APP_TITLE}"])
            writer.writerow([f"Course: {config.COURSE_NAME} | Exam Code: {config.EXAM_CODE}"])
            writer.writerow([f"Report Type: Employee Attendance & Effective Working Hours Report"])
            writer.writerow([f"Generated Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([f"Applied Filters: {filter_summary}"])
            writer.writerow(["================================================================================"])
            writer.writerow([])

            # 2. Column Headers with explicit units
            headers = [
                "Record ID",
                "Employee Code",
                "Full Name",
                "Department",
                "Attendance Date",
                "Check-In Time",
                "Check-Out Time",
                "Status",
                "Effective Work Duration (hours)",
                "Late Time (minutes)",
                "Check-In Confidence (%)",
                "Check-Out Confidence (%)",
                "Audit Notes",
            ]
            writer.writerow(headers)

            # 3. Data Rows
            for r in records:
                writer.writerow([
                    r.get("id", ""),
                    r.get("emp_code", ""),
                    r.get("full_name", ""),
                    r.get("dept_name", ""),
                    r.get("attendance_date", ""),
                    r.get("check_in_time", "") or "N/A",
                    r.get("check_out_time", "") or "In Progress",
                    r.get("status", ""),
                    f"{effective_work_hours(r):.2f}",
                    r.get("late_minutes", 0),
                    f"{float(r.get('check_in_confidence') or 0.0):.1f}%" if r.get("check_in_confidence") is not None else "N/A",
                    f"{float(r.get('check_out_confidence') or 0.0):.1f}%" if r.get("check_out_confidence") is not None else "N/A",
                    r.get("notes", ""),
                ])

            # 4. Summary KPI Footer
            writer.writerow([])
            writer.writerow(["--- SUMMARY KPI METRICS ---"])
            writer.writerow(["Total Attendance Records", f"{total_records} records"])
            writer.writerow(["Total On-Time Instances", f"{total_on_time_count} events"])
            writer.writerow(["Total Late Instances", f"{total_late_count} events"])
            writer.writerow(["Total Late Duration", f"{total_late_mins} minutes ({round(total_late_mins / 60, 2)} hours)"])
            writer.writerow(["Total Working Time", f"{round(total_hours, 2)} hours"])
            writer.writerow(["Average Work Duration per Shift", f"{avg_hours} hours"])
            writer.writerow(["Punctuality Rate", f"{round((total_on_time_count / total_records * 100), 1) if total_records > 0 else 0.0}%"])

        return str(out_path)

    def export_recognition_logs_csv(
        self,
        logs: List[Dict[str, Any]],
        output_filepath: Optional[str] = None,
        filter_summary: str = "All logs",
    ) -> str:
        """
        Export recognition attempts and operational outcome summaries to CSV.
        """
        if not output_filepath:
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filepath = str(config.EXPORTS_DIR / f"recognition_diagnostics_{timestamp_str}.csv")

        out_path = Path(output_filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        metrics = self.log_repo.get_evaluation_metrics()

        with open(out_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            # 1. Academic Header
            writer.writerow(["================================================================================"])
            writer.writerow([f"{config.APP_TITLE}"])
            writer.writerow([f"Course: {config.COURSE_NAME} | Exam Code: {config.EXAM_CODE}"])
            writer.writerow([f"Report Type: Facial Recognition Operational Diagnostics"])
            writer.writerow([f"Generated Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([f"Applied Filters: {filter_summary}"])
            writer.writerow(["================================================================================"])
            writer.writerow([])

            # 2. Table Headers
            headers = [
                "Log ID",
                "Timestamp",
                "Attempt Mode",
                "Employee Code",
                "Employee Name",
                "Status / Outcome",
                "Match Score (%)",
                "Raw LBPH Distance",
                "Failure Reason / Diagnostic Message",
            ]
            writer.writerow(headers)

            # 3. Table Rows
            for l in logs:
                writer.writerow([
                    l.get("id", ""),
                    l.get("timestamp", ""),
                    l.get("attempt_mode", ""),
                    l.get("emp_code") or "UNKNOWN",
                    l.get("full_name") or "Unidentified Subject",
                    l.get("status", ""),
                    f"{float(l.get('confidence_score') or 0.0):.1f}%",
                    f"{float(l.get('distance') or 0.0):.1f}",
                    l.get("failure_reason", ""),
                ])

            # 4. Evaluation Metrics Footer
            writer.writerow([])
            writer.writerow(["--- OPERATIONAL SCAN OUTCOME METRICS ---"])
            writer.writerow(["Total Recognition Attempts Logged", f"{metrics['total_attempts']} attempts"])
            writer.writerow(["Successful Scan Outcomes", f"{metrics['successful_attempts']} attempts"])
            writer.writerow(["Non-Success Scan Outcomes", f"{metrics['non_success_attempts']} attempts"])
            writer.writerow(["Unrecognized Faces (Distance > Threshold)", f"{metrics['failed_unknown']} attempts"])
            writer.writerow(["No Face Detected in Frame", f"{metrics['failed_no_face']} frames"])
            writer.writerow(["Multiple Faces Detected (Rejected)", f"{metrics['failed_multiple']} frames"])
            writer.writerow(["Cooldown Rejections", f"{metrics['cooldown_blocked']} events"])
            writer.writerow(["Successful Scan Rate", f"{metrics['success_rate_pct']}%"])
            writer.writerow(["Non-Success Outcome Rate", f"{metrics['non_success_rate_pct']}%"])
            writer.writerow(["Average Match Score for Successful Scans", f"{metrics['avg_success_match_score_pct']}%"])
            writer.writerow([
                "Metric Note",
                "Operational log metrics, not model accuracy or precision; no labeled benchmark is used.",
            ])

        return str(out_path)

