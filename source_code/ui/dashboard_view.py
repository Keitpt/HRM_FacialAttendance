"""
Dashboard View Module
---------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Presents executive-level HRM & Attendance KPIs, shift policies,
and recent check-in/out activity in an interactive view.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime

import config
from database.repositories import EmployeeRepository, AttendanceRepository
from services.attendance_service import effective_work_hours


class DashboardView(ttk.Frame):
    """Interactive dashboard providing high-level workforce and attendance analytics."""

    def __init__(self, parent: tk.Widget):
        super().__init__(parent)

        self.emp_repo = EmployeeRepository()
        self.att_repo = AttendanceRepository()

        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        """Construct dashboard components."""
        # Main container with padding
        container = ttk.Frame(self, padding="22 18 22 20")
        container.pack(fill=tk.BOTH, expand=True)

        # 1. Header Banner
        header_frame = ttk.Frame(container)
        header_frame.pack(fill=tk.X, pady=(2, 14))

        title_lbl = ttk.Label(
            header_frame,
            text="Today's snapshot",
            font=config.FONT_SUBTITLE,
            foreground=config.COLOR_PRIMARY_DARK,
        )
        title_lbl.pack(side=tk.LEFT)

        refresh_btn = ttk.Button(header_frame, text="↻ Refresh Data", command=self.refresh_data)
        refresh_btn.pack(side=tk.RIGHT)

        # 2. KPI Cards Row
        self.kpi_frame = ttk.Frame(container)
        self.kpi_frame.pack(fill=tk.X, pady=(0, 18))
        self.kpi_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        self.card_employees = self._create_kpi_card(self.kpi_frame, 0, "TOTAL WORKFORCE", "0", "0 Active | 0 Inactive", config.COLOR_PRIMARY)
        self.card_enrolled = self._create_kpi_card(self.kpi_frame, 1, "FACE BIOMETRICS", "0", "0% Enrolment Rate", config.COLOR_SECONDARY)
        self.card_attendance = self._create_kpi_card(self.kpi_frame, 2, "TODAY'S ATTENDANCE", "0", "0.0% Turnout", config.COLOR_ACCENT)
        self.card_punctuality = self._create_kpi_card(self.kpi_frame, 3, "PUNCTUALITY TODAY", "0 On-Time", "0 Late Instances", config.COLOR_SUCCESS)

        # 3. Policy & Business Rules Banner
        policy_frame = ttk.LabelFrame(container, text=" Configured Shift Policy & Rules ", padding="12 8 12 8")
        policy_frame.pack(fill=tk.X, pady=(0, 15))

        policy_text = (
            f"• Shift: {config.STANDARD_SHIFT_START}–{config.STANDARD_SHIFT_END} "
            f"({config.STANDARD_WORK_HOURS_PER_DAY:.1f} effective hours; "
            f"{config.LUNCH_BREAK_START}–{config.LUNCH_BREAK_END} lunch, assumed)    "
            f"• Grace Period: {config.GRACE_PERIOD_MINUTES} Minutes (Late after 08:45)    "
            f"• Consecutive Cooldown: {config.ATTENDANCE_COOLDOWN_MINUTES} Minutes    "
            f"• LBPH Recognition Threshold: {config.FACE_DISTANCE_THRESHOLD}"
        )
        policy_lbl = ttk.Label(policy_frame, text=policy_text, font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED)
        policy_lbl.pack(anchor=tk.W)

        # 4. Recent Activity Table
        mid_frame = ttk.Frame(container)
        mid_frame.pack(fill=tk.BOTH, expand=True)

        table_frame = ttk.LabelFrame(mid_frame, text=" Recent Attendance Activity ", padding="10 10 10 10")
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Table Treeview
        columns = ("time", "code", "name", "dept", "status", "hours", "late", "confidence")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        self.tree.heading("time", text="Timestamp")
        self.tree.heading("code", text="Emp Code")
        self.tree.heading("name", text="Full Name")
        self.tree.heading("dept", text="Department")
        self.tree.heading("status", text="Status")
        self.tree.heading("hours", text="Effective Hours")
        self.tree.heading("late", text="Late Mins")
        self.tree.heading("confidence", text="Match Score")

        self.tree.column("time", width=140, anchor=tk.CENTER, stretch=True)
        self.tree.column("code", width=80, anchor=tk.CENTER)
        self.tree.column("name", width=140, anchor=tk.W, stretch=True)
        self.tree.column("dept", width=140, anchor=tk.W, stretch=True)
        self.tree.column("status", width=90, anchor=tk.CENTER)
        self.tree.column("hours", width=80, anchor=tk.CENTER)
        self.tree.column("late", width=70, anchor=tk.CENTER)
        self.tree.column("confidence", width=80, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_kpi_card(self, parent: ttk.Frame, col: int, title: str, main_val: str, sub_val: str, color_hex: str) -> dict:
        """Helper to create a styled card widget."""
        card = tk.Frame(
            parent,
            bg=config.COLOR_SURFACE,
            highlightbackground=config.COLOR_BORDER,
            highlightthickness=1,
            padx=15,
            pady=13,
        )
        card.grid(row=0, column=col, sticky="nsew", padx=6)

        # Accent top bar
        bar = tk.Frame(card, bg=color_hex, height=3)
        bar.pack(fill=tk.X, side=tk.TOP, pady=(0, 10))

        lbl_title = tk.Label(card, text=title, font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SURFACE)
        lbl_title.pack(anchor=tk.W)

        lbl_val = tk.Label(card, text=main_val, font=(config.THEME_FONT_FAMILY, 20, "bold"), fg=config.COLOR_TEXT, bg=config.COLOR_SURFACE)
        lbl_val.pack(anchor=tk.W, pady=(2, 2))

        lbl_sub = tk.Label(card, text=sub_val, font=config.FONT_SMALL, fg=color_hex, bg=config.COLOR_SURFACE)
        lbl_sub.pack(anchor=tk.W)

        return {"card": card, "val": lbl_val, "sub": lbl_sub}

    def refresh_data(self) -> None:
        """Query repositories and update KPI cards and recent transactions."""
        # 1. Update Employees KPI
        stats = self.emp_repo.get_summary_stats()
        self.card_employees["val"].config(text=str(stats["total_employees"]))
        self.card_employees["sub"].config(text=f"{stats['active_employees']} Active | {stats['inactive_employees']} Inactive")

        # 2. Update Enrolment KPI
        pct_enrolled = (stats["enrolled_faces"] / stats["total_employees"] * 100.0) if stats["total_employees"] > 0 else 0.0
        self.card_enrolled["val"].config(text=str(stats["enrolled_faces"]))
        self.card_enrolled["sub"].config(text=f"{pct_enrolled:.1f}% Enrolment Rate")

        # 3. Update Today's Attendance & Punctuality
        today_str = datetime.now().strftime("%Y-%m-%d")
        att_kpis = self.att_repo.get_kpis_today(today_str)

        self.card_attendance["val"].config(text=f"{att_kpis['present_today']} Present")
        self.card_attendance["sub"].config(text=f"{att_kpis['attendance_rate_pct']:.1f}% Daily Turnout")

        self.card_punctuality["val"].config(text=f"{att_kpis['on_time_today']} On-Time")
        self.card_punctuality["sub"].config(text=f"{att_kpis['late_today']} Late Scans Today")

        # 4. Populate Recent Activity
        for row in self.tree.get_children():
            self.tree.delete(row)

        recent = self.att_repo.get_recent(limit=15)
        for r in recent:
            # Format time display
            ts = r.get("check_in_time", "")
            if ts and len(ts) >= 16:
                time_disp = ts[5:16]  # MM-DD HH:MM
            else:
                time_disp = r.get("attendance_date", "")

            hours_val = f"{effective_work_hours(r):.2f}h"
            late_val = f"{r.get('late_minutes', 0)}m"
            conf_val = f"{float(r.get('check_in_confidence') or 0.0):.1f}%" if r.get("check_in_confidence") is not None else "N/A"

            self.tree.insert(
                "",
                tk.END,
                values=(
                    time_disp,
                    r.get("emp_code", ""),
                    r.get("full_name", ""),
                    r.get("dept_name", ""),
                    r.get("status", ""),
                    hours_val,
                    late_val,
                    conf_val,
                ),
            )
