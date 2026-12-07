"""
Attendance Facial Recognition Terminal View
-------------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Implements live facial recognition camera tracking, static image benchmark testing,
shift rule evaluation, cooldown enforcement, and real-time transaction logging.
"""

import os
import time
import tkinter as tk
from datetime import date, datetime
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from typing import Optional, Dict, Any
from PIL import Image, ImageTk
import cv2

import config
from database.repositories import EmployeeRepository, AttendanceRepository, RecognitionLogRepository
from services.face_service import FaceService
from services.attendance_service import AttendanceService


def attendance_success_message(
    event_result: Dict[str, Any],
) -> Optional[tuple[str, str]]:
    """Return user-facing confirmation text only for completed check-ins or check-outs."""
    if not event_result.get("success"):
        return None

    action = event_result.get("action")
    employee = event_result.get("employee") or {}
    name = employee.get("full_name", "Employee")
    emp_code = employee.get("emp_code", "")
    identity = f"{name} ({emp_code})" if emp_code else name
    timestamp = event_result.get("time", "")
    time_text = timestamp[11:] if len(timestamp) >= 16 else timestamp

    if action == "CHECK_IN":
        status = event_result.get("status", "ON_TIME")
        if status == "LATE":
            punctuality = f"Late by {event_result.get('late_minutes', 0)} minute(s)."
        else:
            punctuality = "You are on time."
        return (
            "Check-in successful",
            f"Welcome, {identity}!\n\n"
            f"Check-in recorded at {time_text}.\n{punctuality}",
        )

    if action == "CHECK_OUT":
        work_hours = float(event_result.get("work_hours", 0.0))
        return (
            "Check-out successful",
            f"Goodbye, {identity}!\n\n"
            f"Check-out recorded at {time_text}.\n"
            f"Today's effective work time: {work_hours:.2f} hour(s).",
        )

    return None


class LiveScanGate:
    """Allow one attendance attempt per employee presence in the live camera."""

    REARM_SECONDS = 2.0

    def __init__(self) -> None:
        self._employee_code: Optional[str] = None
        self._absent_since: Optional[datetime] = None
        self._scan_date: Optional[date] = None

    def reset(self) -> None:
        self._employee_code = None
        self._absent_since = None
        self._scan_date = None

    def should_process(
        self,
        employee_code: Optional[str],
        current_time: datetime,
        can_process: bool = True,
    ) -> bool:
        current_date = current_time.date()
        if self._scan_date != current_date:
            self.reset()
            self._scan_date = current_date

        if not employee_code:
            if self._employee_code is not None:
                if self._absent_since is None:
                    self._absent_since = current_time
                elif (current_time - self._absent_since).total_seconds() >= self.REARM_SECONDS:
                    self._employee_code = None
                    self._absent_since = None
            return False

        is_same_employee = employee_code == self._employee_code
        if is_same_employee:
            if self._absent_since is None:
                return False
            if (current_time - self._absent_since).total_seconds() < self.REARM_SECONDS:
                self._absent_since = None
                return False

        if not can_process:
            return False

        self._employee_code = employee_code
        self._absent_since = None
        return True


class AttendanceView(ttk.Frame):
    """Attendance Terminal View with live stream and static testing capabilities."""

    def __init__(self, parent: tk.Widget, navigate_callback: Optional[callable] = None):
        super().__init__(parent)
        self.navigate_callback = navigate_callback

        self.emp_repo = EmployeeRepository()
        self.att_repo = AttendanceRepository()
        self.log_repo = RecognitionLogRepository()
        self.face_service = FaceService(self.emp_repo)
        self.attendance_service = AttendanceService(self.att_repo, self.emp_repo, self.log_repo)

        # Video stream state
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_camera_running = False
        self.last_detection_time = 0.0
        self.recognition_throttle_seconds = 2.0  # Avoid scanning every single frame repeatedly
        self.live_scan_gate = LiveScanGate()

        self._build_ui()
        self.refresh_terminal_log()

    def _build_ui(self) -> None:
        """Construct Terminal UI components."""
        container = ttk.Frame(self, padding="15 15 15 15")
        container.pack(fill=tk.BOTH, expand=True)

        # 1. Header & Shift Rules
        header_frame = ttk.Frame(container)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        title_lbl = ttk.Label(header_frame, text="Facial Recognition Attendance Terminal", font=config.FONT_TITLE, foreground=config.COLOR_PRIMARY_DARK)
        title_lbl.pack(side=tk.LEFT)

        # Mode Selector
        mode_frame = ttk.Frame(header_frame)
        mode_frame.pack(side=tk.RIGHT)

        ttk.Label(mode_frame, text="Terminal Mode:", font=config.FONT_BODY_BOLD).pack(side=tk.LEFT, padx=(0, 6))
        self.cmb_mode = ttk.Combobox(
            mode_frame,
            values=["SMART_AUTO", "CHECK_IN_ONLY", "CHECK_OUT_ONLY"],
            state="readonly",
            width=16,
            font=config.FONT_BODY,
        )
        self.cmb_mode.current(0)
        self.cmb_mode.pack(side=tk.LEFT)
        self.cmb_mode.bind("<<ComboboxSelected>>", self._on_mode_selected)
        self.lbl_mode_help = ttk.Label(
            header_frame,
            text="One scan per face appearance; step away before scanning again.",
            font=config.FONT_SMALL,
            foreground=config.COLOR_TEXT_MUTED,
        )
        self.lbl_mode_help.pack(side=tk.RIGHT, padx=(0, 12))

        # Shift Rules Banner
        rule_banner = ttk.LabelFrame(container, text=" Configured Shift Policy & Thresholds ", padding="8 6 8 6")
        rule_banner.pack(fill=tk.X, pady=(0, 10))

        rule_text = (
            f"• Shift: {config.STANDARD_SHIFT_START}–{config.STANDARD_SHIFT_END} "
            f"({config.STANDARD_WORK_HOURS_PER_DAY:.0f}h effective; assumed lunch "
            f"{config.LUNCH_BREAK_START}–{config.LUNCH_BREAK_END})    "
            f"• Grace Period: {config.GRACE_PERIOD_MINUTES} mins (Late cutoff: 08:45)    "
            f"• Anti-Duplicate Cooldown: {config.ATTENDANCE_COOLDOWN_MINUTES} mins    "
            f"• Recognition Threshold: {config.FACE_DISTANCE_THRESHOLD}"
        )
        ttk.Label(rule_banner, text=rule_text, font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED).pack(anchor=tk.W)

        # 2. Main Terminal Content (Left: Camera / Test Canvas | Right: Result Badge & Activity)
        main_split = ttk.Frame(container)
        main_split.pack(fill=tk.BOTH, expand=True)

        # Left Column: Video Feed & Controls
        left_box = ttk.LabelFrame(main_split, text=" Camera Terminal Feed ", padding="10 10 10 10")
        left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))

        self.canvas_w = 520
        self.canvas_h = 390
        self.video_canvas = tk.Canvas(left_box, width=self.canvas_w, height=self.canvas_h, bg="#0F172A", highlightthickness=0)
        self.video_canvas.pack(anchor=tk.CENTER, pady=(0, 10))

        # Camera & Test Control Buttons
        ctrl_row = ttk.Frame(left_box)
        ctrl_row.pack(fill=tk.X)

        self.btn_toggle_cam = ttk.Button(ctrl_row, text="▶ Start Live Camera", command=self.toggle_camera, width=20)
        self.btn_toggle_cam.pack(side=tk.LEFT, padx=(0, 10))

        btn_static = ttk.Button(ctrl_row, text="🧪 Test with Static Image...", command=self.test_with_static_image, width=26)
        btn_static.pack(side=tk.LEFT)

        self.lbl_camera_status = ttk.Label(left_box, text="Camera Offline. Start webcam or use 'Test with Static Image'.", font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED)
        self.lbl_camera_status.pack(anchor=tk.W, pady=(6, 0))

        # Right Column: Real-time Outcome Card & Today's Logs
        right_box = ttk.Frame(main_split, width=440)
        right_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Outcome Badge Card
        self.badge_card = tk.Frame(right_box, bg=config.COLOR_SURFACE, highlightbackground=config.COLOR_BORDER, highlightthickness=1, padx=16, pady=12)
        self.badge_card.pack(fill=tk.X, pady=(0, 12))

        self.lbl_badge_title = tk.Label(self.badge_card, text="SYSTEM READY", font=config.FONT_SUBTITLE, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SURFACE)
        self.lbl_badge_title.pack(anchor=tk.W)

        self.lbl_badge_name = tk.Label(self.badge_card, text="Awaiting Face Recognition...", font=(config.THEME_FONT_FAMILY, 14, "bold"), fg=config.COLOR_TEXT, bg=config.COLOR_SURFACE)
        self.lbl_badge_name.pack(anchor=tk.W, pady=(4, 2))

        self.lbl_badge_details = tk.Label(self.badge_card, text="Face camera or select a test image.", font=config.FONT_BODY, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SURFACE, justify=tk.LEFT)
        self.lbl_badge_details.pack(anchor=tk.W)

        self.lbl_badge_metrics = tk.Label(self.badge_card, text="Match score: --% | Distance: --", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SURFACE)
        self.lbl_badge_metrics.pack(anchor=tk.W, pady=(4, 0))

        # Live Today's Transactions Treeview
        log_box = ttk.LabelFrame(right_box, text=" Terminal Transaction Log ", padding="8 8 8 8")
        log_box.pack(fill=tk.BOTH, expand=True)

        columns = ("time", "code", "name", "action", "status", "conf")
        self.tree = ttk.Treeview(log_box, columns=columns, show="headings", height=8)

        self.tree.heading("time", text="Time")
        self.tree.heading("code", text="Code")
        self.tree.heading("name", text="Full Name")
        self.tree.heading("action", text="Action")
        self.tree.heading("status", text="Status")
        self.tree.heading("conf", text="Conf")

        self.tree.column("time", width=70, anchor=tk.CENTER)
        self.tree.column("code", width=65, anchor=tk.CENTER)
        self.tree.column("name", width=110, anchor=tk.W)
        self.tree.column("action", width=80, anchor=tk.CENTER)
        self.tree.column("status", width=85, anchor=tk.CENTER)
        self.tree.column("conf", width=60, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(log_box, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def toggle_camera(self) -> None:
        """Toggle live webcam recognition stream."""
        if not self.is_camera_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self) -> None:
        """Start video stream loop."""
        try:
            self.cap = cv2.VideoCapture(config.DEFAULT_CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
            if not self.cap or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(config.DEFAULT_CAMERA_INDEX)

            if not self.cap.isOpened():
                messagebox.showwarning(
                    "Camera Unavailable",
                    "No webcam was detected.\n\n"
                    "Please use 'Test with Static Image' to perform attendance evaluations!",
                )
                return

            self.is_camera_running = True
            self.btn_toggle_cam.config(text="⏹ Stop Camera")
            self.lbl_camera_status.config(text="Camera live. One attendance attempt per face appearance.")
            self._update_webcam_stream()

        except Exception as e:
            messagebox.showerror("Camera Error", f"Failed to start camera:\n{str(e)}")
            self.stop_camera()

    def stop_camera(self) -> None:
        """Release camera and clear feed."""
        self.is_camera_running = False
        self.live_scan_gate.reset()
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

        self.btn_toggle_cam.config(text="▶ Start Live Camera")
        self.lbl_camera_status.config(text="Camera stopped.")
        self.video_canvas.delete("all")

    def _update_webcam_stream(self) -> None:
        """Read frame, recognize faces, execute attendance rules, and render."""
        if not self.is_camera_running or not self.cap:
            return

        scan_datetime = datetime.now()
        ret, frame = self.cap.read()
        if ret and frame is not None:
            frame = cv2.flip(frame, 1)

            # Process computer vision recognition
            res = self.face_service.process_frame(frame)
            annotated = frame.copy()

            status = res["status"]
            bbox = res.get("bbox")
            emp_code = res.get("emp_code")
            confidence = res.get("confidence", 0.0)
            distance = res.get("distance", 999.0)

            now = time.time()
            can_process = (now - self.last_detection_time) >= self.recognition_throttle_seconds
            should_process_scan = self.live_scan_gate.should_process(
                emp_code if status == "SUCCESS" and bbox else None,
                scan_datetime,
                can_process=can_process,
            )

            if status == "SUCCESS" and bbox:
                x, y, w, h = bbox
                cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 200, 0), 2)
                cv2.putText(annotated, f"{emp_code} ({confidence:.0f}%)", (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 200, 0), 2)

                if should_process_scan:
                    self.last_detection_time = now
                    emp = self.emp_repo.get_by_code(emp_code)
                    if emp:
                        event_res = self.attendance_service.process_attendance_event(
                            employee_id=emp["id"],
                            confidence=confidence,
                            mode=self.cmb_mode.get(),
                            source="LIVE_CAM",
                        )
                        self._update_outcome_card(event_res, confidence, distance)
                        if event_res.get("success"):
                            self.lbl_camera_status.config(
                                text="Scan accepted. Step out of view for 2 seconds before another scan."
                            )
                        self.refresh_terminal_log()
                        self._show_attendance_success(event_res)

            elif status == "FAILED_UNKNOWN_FACE" and bbox:
                x, y, w, h = bbox
                cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 220), 2)
                cv2.putText(annotated, f"UNKNOWN ({distance:.1f})", (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 220), 2)

                if can_process:
                    self.last_detection_time = now
                    self.log_repo.log(
                        attempt_mode="LIVE_CAM",
                        employee_id=None,
                        confidence_score=confidence,
                        distance=distance,
                        status="FAILED_UNKNOWN_FACE",
                        failure_reason=res.get("failure_reason", "Unregistered Individual"),
                    )
                    self._update_failed_outcome(
                        title="ACCESS DENIED: UNKNOWN SUBJECT",
                        name="Unregistered Individual",
                        details=(
                            f"Face distance ({distance:.1f}) exceeds threshold "
                            f"({config.FACE_DISTANCE_THRESHOLD:.1f}); no attendance action was recorded. "
                            "Enroll current face samples and retrain the model."
                        ),
                        conf=confidence,
                        dist=distance,
                        color_hex=config.COLOR_DANGER,
                    )
                    self.refresh_terminal_log()

            elif status == "FAILED_MULTIPLE_FACES":
                cv2.putText(annotated, "MULTIPLE FACES DETECTED", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
                if can_process:
                    self.last_detection_time = now
                    self.log_repo.log(
                        attempt_mode="LIVE_CAM",
                        employee_id=None,
                        confidence_score=0.0,
                        distance=999.0,
                        status="FAILED_MULTIPLE_FACES",
                        failure_reason="Multiple faces detected in frame",
                    )
                    self._update_failed_outcome(
                        title="REJECTED: MULTIPLE SUBJECTS",
                        name="Multiple Faces in Frame",
                        details="Only exactly one face is permitted for secure attendance.",
                        conf=0.0,
                        dist=999.0,
                        color_hex=config.COLOR_WARNING,
                    )
                    self.refresh_terminal_log()

            # Render to canvas
            rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb).resize((self.canvas_w, self.canvas_h), Image.Resampling.BILINEAR)
            self.tk_live_img = ImageTk.PhotoImage(image=pil_img)

            self.video_canvas.delete("all")
            self.video_canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_live_img)
        else:
            self.live_scan_gate.should_process(None, scan_datetime, can_process=False)

        if self.is_camera_running:
            self.after(30, self._update_webcam_stream)

    def test_with_static_image(self) -> None:
        """
        Open image file dialog to test recognition and attendance rules.
        Criterion 3: Essential for reproducible testing without webcam.
        """
        initial_dir = str(config.SYNTHETIC_DIR) if config.SYNTHETIC_DIR.exists() else str(config.DATA_DIR)
        filepath = filedialog.askopenfilename(
            title="Select Test Face Image for Facial Attendance",
            initialdir=initial_dir,
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")],
        )

        if not filepath:
            return

        # Stop live webcam if currently running
        if self.is_camera_running:
            self.stop_camera()

        img = cv2.imread(filepath)
        if img is None:
            messagebox.showerror("Error", f"Failed to load image file:\n{filepath}")
            return

        # 1. Computer Vision Recognition
        res = self.face_service.process_frame(img)
        status = res["status"]
        bbox = res.get("bbox")
        emp_code = res.get("emp_code")
        confidence = res.get("confidence", 0.0)
        distance = res.get("distance", 999.0)

        # Annotate image
        annotated = img.copy()
        if bbox:
            x, y, w, h = bbox
            color = (0, 200, 0) if status == "SUCCESS" else (0, 0, 220)
            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
            cv2.putText(annotated, f"{emp_code or 'UNKNOWN'} ({confidence:.0f}%)", (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)

        # Render static image onto Canvas
        rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb).resize((self.canvas_w, self.canvas_h), Image.Resampling.BILINEAR)
        self.tk_static_img = ImageTk.PhotoImage(image=pil_img)

        self.video_canvas.delete("all")
        self.video_canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_static_img)
        self.lbl_camera_status.config(text=f"Loaded static image: {Path(filepath).name}")

        # 2. Evaluate Business Rules
        if status == "SUCCESS" and emp_code:
            emp = self.emp_repo.get_by_code(emp_code)
            if emp:
                event_res = self.attendance_service.process_attendance_event(
                    employee_id=emp["id"],
                    confidence=confidence,
                    mode=self.cmb_mode.get(),
                    source="STATIC_IMAGE",
                )
                self._update_outcome_card(event_res, confidence, distance)
                self.refresh_terminal_log()
                self._show_attendance_success(event_res)

        elif status == "FAILED_UNKNOWN_FACE":
            self.log_repo.log(
                attempt_mode="STATIC_IMAGE",
                employee_id=None,
                confidence_score=confidence,
                distance=distance,
                status="FAILED_UNKNOWN_FACE",
                failure_reason=res.get("failure_reason", "Unregistered Face in Static Image"),
            )
            self._update_failed_outcome(
                title="ACCESS DENIED: UNKNOWN FACE",
                name="Unrecognized Subject",
                details=(
                    f"Face distance ({distance:.1f}) exceeds threshold "
                    f"({config.FACE_DISTANCE_THRESHOLD:.1f}); no attendance action was recorded. "
                    "Enroll current face samples and retrain the model."
                ),
                conf=confidence,
                dist=distance,
                color_hex=config.COLOR_DANGER,
            )
            self.refresh_terminal_log()

        elif status == "FAILED_MULTIPLE_FACES":
            self.log_repo.log(
                attempt_mode="STATIC_IMAGE",
                employee_id=None,
                confidence_score=0.0,
                distance=999.0,
                status="FAILED_MULTIPLE_FACES",
                failure_reason="Multiple faces in static test image",
            )
            self._update_failed_outcome(
                title="REJECTED: MULTIPLE FACES",
                name="Multiple Faces in Image",
                details="Attendance requires exactly one single face.",
                conf=0.0,
                dist=999.0,
                color_hex=config.COLOR_WARNING,
            )
            self.refresh_terminal_log()

        elif status == "FAILED_NO_FACE":
            self.log_repo.log(
                attempt_mode="STATIC_IMAGE",
                employee_id=None,
                confidence_score=0.0,
                distance=999.0,
                status="FAILED_NO_FACE",
                failure_reason="No face detected in static test image",
            )
            self._update_failed_outcome(
                title="REJECTED: NO FACE DETECTED",
                name="Empty / Blank / Corrupted Image",
                details="No human face recognized in provided image file.",
                conf=0.0,
                dist=999.0,
                color_hex=config.COLOR_DANGER,
            )
            self.refresh_terminal_log()

    def _on_mode_selected(self, event=None) -> None:
        """Explain the transaction performed by the selected attendance mode."""
        self.live_scan_gate.reset()
        mode_help = {
            "SMART_AUTO": (
                "Auto: first scan checks in; a later face appearance checks out."
            ),
            "CHECK_IN_ONLY": (
                "Check-in only: one attendance attempt per face appearance."
            ),
            "CHECK_OUT_ONLY": (
                "Check-out only: one attendance attempt per face appearance."
            ),
        }
        self.lbl_mode_help.config(text=mode_help.get(self.cmb_mode.get(), ""))

    def _show_attendance_success(self, event_result: Dict[str, Any]) -> None:
        """Display a confirmation dialog after a successful attendance transaction."""
        notification = attendance_success_message(event_result)
        if notification:
            title, message = notification
            messagebox.showinfo(title, message, parent=self.winfo_toplevel())

    def _update_outcome_card(self, event_res: Dict[str, Any], conf: float, dist: float) -> None:
        """Update transaction outcome badge for attendance success or cooldown."""
        emp = event_res.get("employee", {})
        action = event_res.get("action")
        status = event_res.get("status", "")

        if event_res.get("success"):
            if action == "CHECK_IN":
                badge_title = f"SUCCESS: CHECK-IN REGISTERED ({status})"
                color = config.COLOR_SUCCESS if status == "ON_TIME" else config.COLOR_WARNING
                late_txt = f" (Late: +{event_res.get('late_minutes')} mins)" if status == "LATE" else " (Punctual On-Time)"
                details = f"Department: {emp.get('dept_name', '')} | Time: {event_res.get('time', '')[11:]}{late_txt}"

            else:  # CHECK_OUT
                badge_title = "SUCCESS: CHECK-OUT REGISTERED"
                color = config.COLOR_INFO
                hours = event_res.get("work_hours", 0.0)
                details = f"Department: {emp.get('dept_name', '')} | Effective Work Time: {hours:.2f} hours"

            self.lbl_badge_title.config(text=badge_title, fg=color)
            self.lbl_badge_name.config(text=f"{emp.get('full_name')} ({emp.get('emp_code')})")
            self.lbl_badge_details.config(text=details)
            self.lbl_badge_metrics.config(text=f"Match score: {conf:.1f}% | LBPH Distance: {dist:.1f} (Accepted)")

        elif action == "COOLDOWN":
            self.lbl_badge_title.config(text="ATTENDANCE COOLDOWN BLOCKED", fg=config.COLOR_WARNING)
            self.lbl_badge_name.config(text=f"{emp.get('full_name')} ({emp.get('emp_code')})")
            self.lbl_badge_details.config(text=event_res.get("message", "Cooldown active."))
            self.lbl_badge_metrics.config(text=f"Match score: {conf:.1f}% | Scanned within cooldown window.")

        else:
            self.lbl_badge_title.config(text="NOTICE", fg=config.COLOR_WARNING)
            self.lbl_badge_name.config(text=f"{emp.get('full_name', 'Employee')}")
            self.lbl_badge_details.config(text=event_res.get("message", ""))
            self.lbl_badge_metrics.config(text=f"Action: {action}")

    def _update_failed_outcome(self, title: str, name: str, details: str, conf: float, dist: float, color_hex: str) -> None:
        """Update badge card for failed or unauthorized attempts."""
        self.lbl_badge_title.config(text=title, fg=color_hex)
        self.lbl_badge_name.config(text=name)
        self.lbl_badge_details.config(text=details)
        dist_str = f"{dist:.1f}" if dist < 900 else "N/A"
        self.lbl_badge_metrics.config(text=f"Match score: {conf:.1f}% | LBPH Distance: {dist_str}")

    def refresh_terminal_log(self) -> None:
        """Refresh live transaction log table."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        logs = self.log_repo.get_recent(limit=12)
        for l in logs:
            ts = l.get("timestamp", "")
            time_disp = ts[11:19] if len(ts) >= 19 else ts
            code = l.get("emp_code") or "N/A"
            name = l.get("full_name") or "Unidentified"
            status = l.get("status", "")
            conf = f"{float(l.get('confidence_score') or 0.0):.0f}%"

            action = "Check Event"
            if "SUCCESS" in status:
                action = "Verified"
            elif "COOLDOWN" in status:
                action = "Cooldown"
            else:
                action = "Rejected"

            self.tree.insert("", tk.END, values=(time_disp, code, name, action, status, conf))

    def destroy(self) -> None:
        """Clean up camera on destruction."""
        self.stop_camera()
        super().destroy()
