"""
Attendance & Facial Recognition Reporting Module
------------------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Provides multi-criteria search, CSV exports, diagnostic error logs,
and user-provided image benchmark evaluation.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import cv2

import config
from database.repositories import AttendanceRepository, RecognitionLogRepository, DepartmentRepository, EmployeeRepository
from services.export_service import ExportService
from services.face_service import FaceService
from services.attendance_service import effective_work_hours


def format_attendance_time(value: Optional[str], empty_label: str) -> str:
    """Format a stored attendance timestamp, including nullable check-out values."""
    timestamp = value or ""
    if len(timestamp) >= 19:
        return timestamp[11:19]
    return timestamp or empty_label


class ReportView(ttk.Frame):
    """View for attendance reporting and operational recognition-log diagnostics."""

    def __init__(self, parent: tk.Widget, navigate_callback: Optional[callable] = None):
        super().__init__(parent)
        self.navigate_callback = navigate_callback

        self.att_repo = AttendanceRepository()
        self.log_repo = RecognitionLogRepository()
        self.dept_repo = DepartmentRepository()
        self.emp_repo = EmployeeRepository()
        self.export_service = ExportService(self.att_repo, self.log_repo)
        self.face_service = FaceService(self.emp_repo)

        self._build_ui()
        self.refresh_attendance_tab()
        self.refresh_diagnostics_tab()

    def _build_ui(self) -> None:
        """Construct Tabbed Interface."""
        container = ttk.Frame(self, padding="15 15 15 15")
        container.pack(fill=tk.BOTH, expand=True)

        # Main Notebook
        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Attendance History
        self.tab_attendance = ttk.Frame(self.notebook, padding="12 12 12 12")
        self.notebook.add(self.tab_attendance, text=" 📋 Attendance Records & Working Hours ")
        self._build_attendance_tab()

        # Tab 2: Recognition Outcome Diagnostics
        self.tab_diagnostics = ttk.Frame(self.notebook, padding="12 12 12 12")
        self.notebook.add(self.tab_diagnostics, text=" 🔬 Recognition Outcome Diagnostics ")
        self._build_diagnostics_tab()

    # ==============================================================================
    # TAB 1: ATTENDANCE RECORDS & SUMMARY
    # ==============================================================================
    def _build_attendance_tab(self) -> None:
        """Build attendance search and reporting tab."""
        # 1. Filters Card
        filter_card = ttk.LabelFrame(self.tab_attendance, text=" Multi-Criteria Search & Filter ", padding="10 8 10 8")
        filter_card.pack(fill=tk.X, pady=(0, 10))

        row1 = ttk.Frame(filter_card)
        row1.pack(fill=tk.X, pady=(0, 6))

        # Date Range
        ttk.Label(row1, text="From Date (YYYY-MM-DD):", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.ent_from_date = ttk.Entry(row1, width=12, font=config.FONT_BODY)
        default_from = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")
        self.ent_from_date.insert(0, default_from)
        self.ent_from_date.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(row1, text="To Date:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.ent_to_date = ttk.Entry(row1, width=12, font=config.FONT_BODY)
        self.ent_to_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.ent_to_date.pack(side=tk.LEFT, padx=(0, 15))

        # Status
        ttk.Label(row1, text="Status:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.cmb_att_status = ttk.Combobox(row1, values=["All", "ON_TIME", "LATE"], state="readonly", width=12, font=config.FONT_BODY)
        self.cmb_att_status.current(0)
        self.cmb_att_status.pack(side=tk.LEFT, padx=(0, 15))

        # Keyword
        ttk.Label(row1, text="Keyword:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.ent_att_kw = ttk.Entry(row1, width=18, font=config.FONT_BODY)
        self.ent_att_kw.pack(side=tk.LEFT, padx=(0, 15))

        btn_filter = ttk.Button(row1, text="🔍 Filter", command=self.filter_attendance)
        btn_filter.pack(side=tk.LEFT, padx=(0, 6))

        btn_reset = ttk.Button(row1, text="↺ Reset", command=self.reset_attendance_filter)
        btn_reset.pack(side=tk.LEFT)

        # 2. KPI Summary Bar
        self.kpi_att_bar = ttk.Frame(self.tab_attendance)
        self.kpi_att_bar.pack(fill=tk.X, pady=(0, 8))

        self.lbl_att_kpi = ttk.Label(
            self.kpi_att_bar,
            text="Summary: 0 Records | Total Hours: 0.0h | Late Instances: 0 | Punctuality: 0.0%",
            font=config.FONT_BODY_BOLD,
            foreground=config.COLOR_PRIMARY,
        )
        self.lbl_att_kpi.pack(side=tk.LEFT)

        btn_csv = ttk.Button(self.kpi_att_bar, text="📥 Export Filtered to CSV...", command=self.export_attendance_csv)
        btn_csv.pack(side=tk.RIGHT)

        # 3. Attendance Treeview Table
        table_frame = ttk.Frame(self.tab_attendance)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "date", "code", "name", "dept", "in_time", "out_time", "status", "hours", "late", "conf", "notes")
        self.tree_att = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree_att.heading("id", text="ID")
        self.tree_att.heading("date", text="Date")
        self.tree_att.heading("code", text="Emp Code")
        self.tree_att.heading("name", text="Full Name")
        self.tree_att.heading("dept", text="Department")
        self.tree_att.heading("in_time", text="Check-In")
        self.tree_att.heading("out_time", text="Check-Out")
        self.tree_att.heading("status", text="Status")
        self.tree_att.heading("hours", text="Effective Hours")
        self.tree_att.heading("late", text="Late Mins")
        self.tree_att.heading("conf", text="In Score")
        self.tree_att.heading("notes", text="Audit Notes")

        self.tree_att.column("id", width=45, anchor=tk.CENTER)
        self.tree_att.column("date", width=85, anchor=tk.CENTER)
        self.tree_att.column("code", width=75, anchor=tk.CENTER)
        self.tree_att.column("name", width=130, anchor=tk.W)
        self.tree_att.column("dept", width=130, anchor=tk.W)
        self.tree_att.column("in_time", width=125, anchor=tk.CENTER)
        self.tree_att.column("out_time", width=125, anchor=tk.CENTER)
        self.tree_att.column("status", width=85, anchor=tk.CENTER)
        self.tree_att.column("hours", width=65, anchor=tk.E)
        self.tree_att.column("late", width=65, anchor=tk.CENTER)
        self.tree_att.column("conf", width=65, anchor=tk.CENTER)
        self.tree_att.column("notes", width=180, anchor=tk.W)

        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_att.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree_att.xview)
        self.tree_att.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree_att.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.current_filtered_records: List[Dict[str, Any]] = []

    def filter_attendance(self) -> None:
        """Filter attendance records with current criteria."""
        from_d = self.ent_from_date.get().strip() or None
        to_d = self.ent_to_date.get().strip() or None
        status = self.cmb_att_status.get()
        kw = self.ent_att_kw.get().strip() or None

        records = self.att_repo.filter_records(
            start_date=from_d,
            end_date=to_d,
            status=status if status != "All" else None,
            keyword=kw,
        )
        records = [
            {**record, "work_hours": effective_work_hours(record)}
            for record in records
        ]
        self.current_filtered_records = records
        self._render_attendance_tree(records)

    def reset_attendance_filter(self) -> None:
        """Reset filters to default 14-day window."""
        self.ent_from_date.delete(0, tk.END)
        self.ent_from_date.insert(0, (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d"))
        self.ent_to_date.delete(0, tk.END)
        self.ent_to_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.cmb_att_status.current(0)
        self.ent_att_kw.delete(0, tk.END)
        self.filter_attendance()

    def refresh_attendance_tab(self) -> None:
        """Reload attendance records."""
        self.filter_attendance()

    def _render_attendance_tree(self, records: List[Dict[str, Any]]) -> None:
        """Populate Treeview and calculate KPI metrics."""
        for row in self.tree_att.get_children():
            self.tree_att.delete(row)

        total = len(records)
        total_hours = sum(effective_work_hours(r) for r in records)
        late_count = sum(1 for r in records if r.get("status") == "LATE")
        on_time_count = sum(1 for r in records if r.get("status") == "ON_TIME")
        punctuality = (on_time_count / total * 100.0) if total > 0 else 0.0

        for r in records:
            in_disp = format_attendance_time(r.get("check_in_time"), "N/A")
            out_disp = format_attendance_time(r.get("check_out_time"), "In Progress")

            conf_disp = f"{float(r.get('check_in_confidence') or 0.0):.0f}%" if r.get("check_in_confidence") is not None else "N/A"

            self.tree_att.insert(
                "",
                tk.END,
                values=(
                    r["id"],
                    r["attendance_date"],
                    r["emp_code"],
                    r["full_name"],
                    r.get("dept_name", ""),
                    in_disp,
                    out_disp,
                    r["status"],
                    f"{effective_work_hours(r):.2f}",
                    r.get("late_minutes", 0),
                    conf_disp,
                    r.get("notes", ""),
                ),
            )

        summary_txt = (
            f"Summary: {total} Records   |   "
            f"Total Hours: {total_hours:.2f}h   |   "
            f"On-Time: {on_time_count}   |   "
            f"Late: {late_count}   |   "
            f"Punctuality: {punctuality:.1f}%"
        )
        self.lbl_att_kpi.config(text=summary_txt)

    def export_attendance_csv(self) -> None:
        """Prompt file save dialog and export filtered attendance dataset."""
        if not self.current_filtered_records:
            messagebox.showinfo("Export", "No attendance records available to export.")
            return

        default_filename = f"Attendance_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = filedialog.asksaveasfilename(
            title="Save Attendance Report CSV",
            initialdir=str(config.EXPORTS_DIR),
            initialfile=default_filename,
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )

        if not filepath:
            return

        try:
            summary = f"From {self.ent_from_date.get()} to {self.ent_to_date.get()} (Status: {self.cmb_att_status.get()})"
            out_file = self.export_service.export_attendance_csv(self.current_filtered_records, filepath, summary)
            messagebox.showinfo(
                "Export Success",
                f"Successfully exported {len(self.current_filtered_records)} records to:\n\n{out_file}",
            )
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export CSV report:\n{str(e)}")

    # ==============================================================================
    # TAB 2: RECOGNITION OUTCOME DIAGNOSTICS
    # ==============================================================================
    def _build_diagnostics_tab(self) -> None:
        """Build operational scan diagnostics and sample-image runner."""
        # 1. Evaluation Metrics KPI Cards Row
        eval_kpi_frame = ttk.Frame(self.tab_diagnostics)
        eval_kpi_frame.pack(fill=tk.X, pady=(0, 12))
        eval_kpi_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="diag_kpi")

        self.card_diag_total = self._create_diag_kpi_card(eval_kpi_frame, 0, "TOTAL AUDIT ATTEMPTS", "0", config.COLOR_PRIMARY)
        self.card_diag_success = self._create_diag_kpi_card(eval_kpi_frame, 1, "SUCCESSFUL SCAN RATE", "0.0%", config.COLOR_SUCCESS)
        self.card_diag_non_success = self._create_diag_kpi_card(eval_kpi_frame, 2, "NON-SUCCESS OUTCOME RATE", "0.0%", config.COLOR_DANGER)
        self.card_diag_score = self._create_diag_kpi_card(eval_kpi_frame, 3, "AVG SUCCESS MATCH SCORE", "0.0%", config.COLOR_SECONDARY)
        ttk.Label(
            self.tab_diagnostics,
            text=(
                "Operational log metrics only—not model accuracy or precision. "
                "Accuracy requires a separate labeled benchmark set."
            ),
            wraplength=1000,
            foreground=config.COLOR_TEXT_MUTED,
        ).pack(fill=tk.X, pady=(0, 8))

        # 2. Sample-image diagnostic action bar
        bench_frame = ttk.LabelFrame(self.tab_diagnostics, text=" Sample Image Diagnostics ", padding="10 8 10 8")
        bench_frame.pack(fill=tk.X, pady=(0, 10))

        btn_run_eval = ttk.Button(
            bench_frame,
            text="🚀 Analyze Sample Images",
            command=self.run_image_diagnostics,
        )
        btn_run_eval.pack(side=tk.LEFT, padx=(0, 15))

        btn_export_audit = ttk.Button(
            bench_frame,
            text="📥 Export Diagnostic Logs CSV...",
            command=self.export_diagnostic_csv,
        )
        btn_export_audit.pack(side=tk.LEFT, padx=(0, 15))

        btn_clear = ttk.Button(
            bench_frame,
            text="🗑 Clear Audit Logs",
            command=self.clear_audit_logs,
        )
        btn_clear.pack(side=tk.RIGHT)

        # 3. Filter Bar for Diagnostics
        diag_filter_frame = ttk.Frame(self.tab_diagnostics)
        diag_filter_frame.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(diag_filter_frame, text="Filter Status:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.cmb_diag_status = ttk.Combobox(
            diag_filter_frame,
            values=["All", "SUCCESS", "FAILED_UNKNOWN_FACE", "FAILED_NO_FACE", "FAILED_MULTIPLE_FACES", "COOLDOWN_BLOCKED"],
            state="readonly",
            width=24,
            font=config.FONT_BODY,
        )
        self.cmb_diag_status.current(0)
        self.cmb_diag_status.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(diag_filter_frame, text="Mode:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 4))
        self.cmb_diag_mode = ttk.Combobox(
            diag_filter_frame,
            values=["All", "LIVE_CAM", "STATIC_IMAGE"],
            state="readonly",
            width=16,
            font=config.FONT_BODY,
        )
        self.cmb_diag_mode.current(0)
        self.cmb_diag_mode.pack(side=tk.LEFT, padx=(0, 15))

        btn_diag_filter = ttk.Button(diag_filter_frame, text="Filter Logs", command=self.filter_diagnostics)
        btn_diag_filter.pack(side=tk.LEFT)

        # 4. Diagnostic Logs Treeview Table
        table_frame2 = ttk.Frame(self.tab_diagnostics)
        table_frame2.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "time", "mode", "code", "name", "status", "conf", "dist", "reason")
        self.tree_diag = ttk.Treeview(table_frame2, columns=columns, show="headings")

        self.tree_diag.heading("id", text="Log ID")
        self.tree_diag.heading("time", text="Timestamp")
        self.tree_diag.heading("mode", text="Mode")
        self.tree_diag.heading("code", text="Emp Code")
        self.tree_diag.heading("name", text="Subject Name")
        self.tree_diag.heading("status", text="Outcome Status")
        self.tree_diag.heading("conf", text="Match Score")
        self.tree_diag.heading("dist", text="LBPH Dist")
        self.tree_diag.heading("reason", text="Diagnostic Failure Reason / Note")

        self.tree_diag.column("id", width=55, anchor=tk.CENTER)
        self.tree_diag.column("time", width=135, anchor=tk.CENTER)
        self.tree_diag.column("mode", width=95, anchor=tk.CENTER)
        self.tree_diag.column("code", width=80, anchor=tk.CENTER)
        self.tree_diag.column("name", width=140, anchor=tk.W)
        self.tree_diag.column("status", width=150, anchor=tk.CENTER)
        self.tree_diag.column("conf", width=75, anchor=tk.CENTER)
        self.tree_diag.column("dist", width=75, anchor=tk.CENTER)
        self.tree_diag.column("reason", width=260, anchor=tk.W)

        scroll_y2 = ttk.Scrollbar(table_frame2, orient=tk.VERTICAL, command=self.tree_diag.yview)
        scroll_x2 = ttk.Scrollbar(table_frame2, orient=tk.HORIZONTAL, command=self.tree_diag.xview)
        self.tree_diag.configure(yscrollcommand=scroll_y2.set, xscrollcommand=scroll_x2.set)

        self.tree_diag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y2.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x2.pack(side=tk.BOTTOM, fill=tk.X)

        self.current_filtered_logs: List[Dict[str, Any]] = []

    def _create_diag_kpi_card(self, parent: ttk.Frame, col: int, title: str, val: str, color_hex: str) -> dict:
        """Helper to create card in diagnostics view."""
        card = tk.Frame(parent, bg=config.COLOR_SURFACE, highlightbackground=config.COLOR_BORDER, highlightthickness=1, padx=12, pady=10)
        card.grid(row=0, column=col, sticky="nsew", padx=5)

        bar = tk.Frame(card, bg=color_hex, height=4)
        bar.pack(fill=tk.X, side=tk.TOP, pady=(0, 6))

        lbl_t = tk.Label(card, text=title, font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SURFACE)
        lbl_t.pack(anchor=tk.W)

        lbl_v = tk.Label(card, text=val, font=(config.THEME_FONT_FAMILY, 18, "bold"), fg=color_hex, bg=config.COLOR_SURFACE)
        lbl_v.pack(anchor=tk.W, pady=(2, 0))

        return {"card": card, "val": lbl_v}

    def filter_diagnostics(self) -> None:
        """Filter recognition logs based on combobox filters."""
        status = self.cmb_diag_status.get()
        mode = self.cmb_diag_mode.get()

        logs = self.log_repo.filter_logs(
            status=status if status != "All" else None,
            attempt_mode=mode if mode != "All" else None,
        )
        self.current_filtered_logs = logs
        self._render_diagnostics_tree(logs)

    def refresh_diagnostics_tab(self) -> None:
        """Update metrics cards and table."""
        # 1. Update Metrics Cards
        metrics = self.log_repo.get_evaluation_metrics()
        self.card_diag_total["val"].config(text=str(metrics["total_attempts"]))
        self.card_diag_success["val"].config(text=f"{metrics['success_rate_pct']:.1f}%")
        self.card_diag_non_success["val"].config(text=f"{metrics['non_success_rate_pct']:.1f}%")
        self.card_diag_score["val"].config(text=f"{metrics['avg_success_match_score_pct']:.1f}%")

        self.filter_diagnostics()

    def _render_diagnostics_tree(self, logs: List[Dict[str, Any]]) -> None:
        """Render diagnostic logs to Treeview."""
        for row in self.tree_diag.get_children():
            self.tree_diag.delete(row)

        for l in logs:
            ts = l.get("timestamp", "")
            time_disp = ts[:19] if len(ts) >= 19 else ts
            code = l.get("emp_code") or "N/A"
            name = l.get("full_name") or "Unidentified Subject"
            conf = f"{float(l.get('confidence_score') or 0.0):.1f}%"
            dist = f"{float(l.get('distance') or 0.0):.1f}" if l.get("distance", 0) < 900 else "N/A"

            self.tree_diag.insert(
                "",
                tk.END,
                values=(
                    l["id"],
                    time_disp,
                    l["attempt_mode"],
                    code,
                    name,
                    l["status"],
                    conf,
                    dist,
                    l.get("failure_reason", ""),
                ),
            )

    def run_image_diagnostics(self) -> None:
        """
        Run recognition on supplied images and report observed scan outcomes.
        """
        if not config.SYNTHETIC_DIR.exists():
            messagebox.showerror("Error", "Test images directory not found.")
            return

        sample_files = sorted(list(config.SYNTHETIC_DIR.glob("*.png")) + list(config.SYNTHETIC_DIR.glob("*.jpg")))
        if not sample_files:
            messagebox.showwarning(
                "Notice",
                "No test images found. Add images to data/synthetic_samples/ to run this benchmark.",
            )
            return

        evaluated_count = 0
        successful_count = 0
        unknown_count = 0
        multi_count = 0
        no_face_count = 0

        for fpath in sample_files:
            img = cv2.imread(str(fpath))
            if img is None:
                continue

            res = self.face_service.process_frame(img)
            st = res["status"]
            emp_code = res.get("emp_code")
            conf = res.get("confidence", 0.0)
            dist = res.get("distance", 999.0)
            reason = res.get("failure_reason", f"Evaluated {fpath.name}")

            emp = self.emp_repo.get_by_code(emp_code) if emp_code else None
            emp_id = emp["id"] if emp else None

            # Log this benchmark attempt
            logged_status = st if st != "MODEL_NOT_TRAINED" else "FAILED_UNKNOWN_FACE"
            self.log_repo.log(
                attempt_mode="STATIC_IMAGE",
                employee_id=emp_id,
                confidence_score=conf,
                distance=dist,
                status=logged_status,
                failure_reason=reason,
            )

            evaluated_count += 1
            if logged_status == "SUCCESS":
                successful_count += 1
            elif logged_status == "FAILED_UNKNOWN_FACE":
                unknown_count += 1
            elif logged_status == "FAILED_MULTIPLE_FACES":
                multi_count += 1
            elif logged_status == "FAILED_NO_FACE":
                no_face_count += 1

        self.refresh_diagnostics_tab()

        success_rate = (successful_count / evaluated_count * 100.0) if evaluated_count > 0 else 0.0
        messagebox.showinfo(
            "Sample Image Diagnostics Complete",
            f"Processed {evaluated_count} readable sample images:\n\n"
            f"• Accepted by the current model: {successful_count} ({success_rate:.1f}%)\n"
            f"• Unknown-face outcomes: {unknown_count}\n"
            f"• Multiple-face outcomes: {multi_count}\n"
            f"• No-face outcomes: {no_face_count}\n\n"
            "These are observed outcomes, not accuracy or correctness measurements. "
            "A labeled benchmark set is required to measure model accuracy.",
        )

    def export_diagnostic_csv(self) -> None:
        """Export recognition audit log report to CSV."""
        if not self.current_filtered_logs:
            messagebox.showinfo("Export", "No diagnostic logs available to export.")
            return

        default_filename = f"Recognition_Diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = filedialog.asksaveasfilename(
            title="Save Recognition Diagnostic CSV Report",
            initialdir=str(config.EXPORTS_DIR),
            initialfile=default_filename,
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )

        if not filepath:
            return

        try:
            summary = f"Status: {self.cmb_diag_status.get()} | Mode: {self.cmb_diag_mode.get()}"
            out_file = self.export_service.export_recognition_logs_csv(self.current_filtered_logs, filepath, summary)
            messagebox.showinfo(
                "Export Success",
                f"Successfully exported {len(self.current_filtered_logs)} diagnostic logs to:\n\n{out_file}",
            )
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export diagnostic report:\n{str(e)}")

    def clear_audit_logs(self) -> None:
        """Purge recognition audit logs with confirmation."""
        confirm = messagebox.askyesno(
            "Confirm Clear Logs",
            "Are you sure you want to delete all recognition diagnostic logs?\n\n"
            "This will reset the operational scan outcome summaries.",
            icon=messagebox.WARNING,
        )
        if confirm:
            self.log_repo.clear_logs()
            messagebox.showinfo("Cleared", "Recognition diagnostic logs have been cleared.")
            self.refresh_diagnostics_tab()
