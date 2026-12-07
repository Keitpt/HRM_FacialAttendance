"""
Main Application Window Module
------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Coordinates sidebar navigation, view switching, status bar updates,
and clean system shutdown.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from typing import Dict

from PIL import Image, ImageTk

import config
from .dashboard_view import DashboardView
from .employee_view import EmployeeView
from .enrolment_view import FaceEnrolmentView
from .attendance_view import AttendanceView
from .report_view import ReportView


class HRMAppWindow(tk.Tk):
    """Primary application frame and navigation coordinator."""

    def __init__(self):
        super().__init__()

        self.title("HRM Facial Attendance System | Developed by Phung Tuan Kiet (ID: 20232355)")
        self.geometry("1320x820")
        self.minsize(1120, 720)
        self._set_window_icons()

        self.theme_mode = "light"
        self._palette = config.UI_THEMES[self.theme_mode]
        self._set_config_palette(self._palette)

        # Configure root styling and colors
        self.configure(bg=config.COLOR_BG)
        self._setup_styles()

        # Build Main Layout
        self._build_layout()
        self._apply_theme(self.theme_mode)
        self._start_clock()

        # Handle window close cleanly
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Show Dashboard initially
        self.show_view("dashboard")

    def _set_window_icons(self) -> None:
        """Set the application and taskbar icon from the bundled favicon."""
        with Image.open(config.APP_FAVICON_PATH) as source:
            icon = source.convert("RGBA")
            icon.thumbnail((64, 64), Image.Resampling.LANCZOS)
        self._window_icon = ImageTk.PhotoImage(icon, master=self)
        self.iconphoto(True, self._window_icon)

    def _get_brand_icon(self) -> ImageTk.PhotoImage:
        """Create a square sidebar mark from the supplied full brand artwork."""
        with Image.open(config.APP_ICON_PATH) as source:
            width, height = source.size
            brand_mark = source.crop(
                (int(width * 0.13), int(height * 0.06), int(width * 0.87), int(height * 0.75))
            )
            brand_mark.thumbnail((48, 48), Image.Resampling.LANCZOS)
        self._brand_icon = ImageTk.PhotoImage(brand_mark, master=self)
        return self._brand_icon

    def _setup_styles(self) -> None:
        """Configure ttk theme, colors, and typography."""
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self.style.configure("TFrame", background=config.COLOR_BG)
        self.style.configure(
            "TLabel",
            background=config.COLOR_BG,
            foreground=config.COLOR_TEXT,
            font=config.FONT_BODY,
        )
        self.style.configure(
            "Muted.TLabel",
            background=config.COLOR_BG,
            foreground=config.COLOR_TEXT_MUTED,
            font=config.FONT_SMALL,
        )
        self.style.configure(
            "Treeview",
            font=config.FONT_BODY,
            rowheight=36,
            background=config.COLOR_SURFACE,
            fieldbackground=config.COLOR_SURFACE,
            foreground=config.COLOR_TEXT,
            borderwidth=0,
        )
        self.style.configure(
            "Treeview.Heading",
            font=(config.THEME_FONT_FAMILY, 9, "bold"),
            background=config.COLOR_SURFACE_ALT,
            foreground=config.COLOR_TEXT,
            relief="flat",
            padding=(11, 10),
        )
        self.style.map(
            "Treeview.Heading",
            background=[("active", config.COLOR_HOVER)],
        )
        self.style.map("Treeview", background=[("selected", config.COLOR_ACCENT)], foreground=[("selected", "#FFFFFF")])

        self.style.configure(
            "TButton",
            font=config.FONT_BODY,
            padding=(12, 8),
            relief="flat",
            borderwidth=0,
            background=config.COLOR_SURFACE_ALT,
            foreground=config.COLOR_TEXT,
        )
        self.style.map(
            "TButton",
            background=[
                ("pressed", config.COLOR_ACCENT),
                ("active", config.COLOR_HOVER),
            ],
            foreground=[
                ("pressed", "#FFFFFF"),
                ("active", config.COLOR_TEXT),
            ],
        )
        self.style.configure(
            "Theme.TButton",
            font=config.FONT_BODY_BOLD,
            padding=(13, 9),
            relief="flat",
            borderwidth=0,
            background=config.COLOR_SECONDARY,
            foreground=self._palette["button_text"],
        )
        self.style.map(
            "Theme.TButton",
            background=[
                ("pressed", config.COLOR_PRIMARY),
                ("active", config.COLOR_ACCENT),
            ],
            foreground=[("pressed", "#FFFFFF"), ("active", "#FFFFFF")],
        )

        self.style.configure(
            "TEntry",
            padding=(9, 8),
            fieldbackground=config.COLOR_SURFACE,
            foreground=config.COLOR_TEXT,
            insertcolor=config.COLOR_TEXT,
        )
        self.style.configure(
            "TCombobox",
            padding=(9, 7),
            fieldbackground=config.COLOR_SURFACE,
            foreground=config.COLOR_TEXT,
            arrowcolor=config.COLOR_PRIMARY,
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", config.COLOR_SURFACE)],
            foreground=[("readonly", config.COLOR_TEXT)],
            selectbackground=[("readonly", config.COLOR_SURFACE)],
            selectforeground=[("readonly", config.COLOR_TEXT)],
        )
        self.style.configure(
            "TProgressbar",
            troughcolor=config.COLOR_SURFACE_ALT,
            background=config.COLOR_SECONDARY,
            bordercolor=config.COLOR_BG,
            lightcolor=config.COLOR_SECONDARY,
            darkcolor=config.COLOR_SECONDARY,
        )
        self.style.configure(
            "TNotebook",
            background=config.COLOR_BG,
            borderwidth=0,
            tabmargins=(2, 4, 2, 0),
        )
        self.style.configure(
            "TNotebook.Tab",
            padding=(15, 10),
            background=config.COLOR_SURFACE_ALT,
            foreground=config.COLOR_TEXT_MUTED,
            font=config.FONT_BODY_BOLD,
        )
        self.style.map(
            "TNotebook.Tab",
            background=[
                ("selected", config.COLOR_SURFACE),
                ("active", config.COLOR_HOVER),
            ],
            foreground=[("selected", config.COLOR_PRIMARY)],
        )

        self.style.configure(
            "TLabelframe",
            background=config.COLOR_BG,
            foreground=config.COLOR_PRIMARY,
            bordercolor=config.COLOR_BORDER,
            relief="solid",
        )
        self.style.configure(
            "TLabelframe.Label",
            font=config.FONT_HEADING,
            foreground=config.COLOR_PRIMARY_DARK,
            background=config.COLOR_BG,
        )

    def _set_config_palette(self, palette: Dict[str, str]) -> None:
        """Publish the active colors to views created by the application."""
        for config_name, palette_name in (
            ("COLOR_BG", "bg"),
            ("COLOR_SURFACE", "surface"),
            ("COLOR_SURFACE_ALT", "surface_alt"),
            ("COLOR_TEXT", "text"),
            ("COLOR_TEXT_MUTED", "muted"),
            ("COLOR_BORDER", "border"),
            ("COLOR_HOVER", "hover"),
            ("COLOR_PRIMARY", "primary"),
            ("COLOR_PRIMARY_DARK", "primary_dark"),
            ("COLOR_SECONDARY", "secondary"),
            ("COLOR_ACCENT", "accent"),
            ("COLOR_SUCCESS", "success"),
            ("COLOR_WARNING", "warning"),
            ("COLOR_DANGER", "danger"),
            ("COLOR_INFO", "info"),
        ):
            setattr(config, config_name, palette[palette_name])

    def _recolor_widget_tree(
        self,
        widget: tk.Misc,
        color_map: Dict[str, str],
    ) -> None:
        """Update explicit Tk widget colors while leaving camera feeds untouched."""
        if widget is self.sidebar or isinstance(widget, tk.Canvas):
            return

        color_options = (
            "background",
            "foreground",
            "activebackground",
            "activeforeground",
            "highlightbackground",
            "highlightcolor",
            "insertbackground",
            "selectbackground",
            "selectforeground",
            "troughcolor",
        )
        widget_options = set(widget.keys())
        updates: Dict[str, str] = {}
        for option in color_options:
            if option not in widget_options:
                continue
            current_color = str(widget.cget(option)).lower()
            replacement = color_map.get(current_color)
            if replacement is not None:
                updates[option] = replacement
        if updates:
            widget.configure(**updates)

        for child in widget.winfo_children():
            self._recolor_widget_tree(child, color_map)

    def _apply_theme(self, theme_mode: str) -> None:
        """Apply a complete palette to ttk styles and existing content widgets."""
        palette = config.UI_THEMES[theme_mode]
        color_map = {
            self._palette[key].lower(): palette[key]
            for key in palette
            if key != "button_text"
        }
        fixed_color_roles = {
            "#ffffff": palette["surface"],
            "#e2e8f0": palette["border"],
            "#f1f5f9": palette["surface_alt"],
            "#e8eef5": palette["surface_alt"],
            "#dbeafe": palette["hover"],
            "#dce7f2": palette["hover"],
            "#1d4ed8": palette["accent"],
            "#0f766e": palette["secondary"],
            "#ccfbf1": palette["accent_soft"],
            "#0f172a": palette["text"],
        }
        if theme_mode == "light":
            fixed_color_roles = {
                "#192a32": palette["surface"],
                "#30444c": palette["border"],
                "#20343d": palette["surface_alt"],
                "#2b414a": palette["hover"],
                "#21413f": palette["accent_soft"],
            }
        color_map.update(fixed_color_roles)

        self.theme_mode = theme_mode
        self._palette = palette
        self._set_config_palette(palette)
        self.configure(bg=config.COLOR_BG)
        self._setup_styles()
        self._recolor_widget_tree(self.main_container, color_map)
        self._recolor_widget_tree(self.status_bar, color_map)
        self.lbl_theme_toggle.configure(
            text="☀  Light mode" if theme_mode == "dark" else "◐  Dark mode",
        )

    def toggle_theme(self) -> None:
        """Switch between the light and dark application palettes."""
        next_theme = "dark" if self.theme_mode == "light" else "light"
        self._apply_theme(next_theme)

    def _build_layout(self) -> None:
        """Create outer sidebar and content view container."""
        # Top Container
        self.main_container = tk.Frame(self, bg=config.COLOR_BG)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # 1. Sidebar Frame
        self.sidebar = tk.Frame(self.main_container, bg="#111827", width=236)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        self._build_sidebar()

        # 2. Main Content Area
        self.content_container = tk.Frame(self.main_container, bg=config.COLOR_BG)
        self.content_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_topbar()
        self.view_container = ttk.Frame(self.content_container)
        self.view_container.pack(fill=tk.BOTH, expand=True)

        # 3. Bottom Status Bar
        self.status_bar = tk.Frame(
            self,
            bg="#FFFFFF",
            height=30,
            padx=16,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.lbl_status_msg = tk.Label(
            self.status_bar,
            text="Ready",
            font=config.FONT_SMALL,
            bg="#FFFFFF",
            fg=config.COLOR_TEXT_MUTED,
        )
        self.lbl_status_msg.pack(side=tk.LEFT)

        self.lbl_status_clock = tk.Label(
            self.status_bar,
            text="",
            font=config.FONT_SMALL,
            bg="#FFFFFF",
            fg=config.COLOR_TEXT_MUTED,
        )
        self.lbl_status_clock.pack(side=tk.RIGHT)

        # Views Dictionary
        self.views: Dict[str, ttk.Frame] = {}

    def _build_sidebar(self) -> None:
        """Build sidebar logo, title, nav buttons, and info card."""
        brand_frame = tk.Frame(self.sidebar, bg="#111827", padx=18, pady=22)
        brand_frame.pack(fill=tk.X)

        brand_row = tk.Frame(brand_frame, bg="#111827")
        brand_row.pack(fill=tk.X)
        tk.Label(
            brand_row,
            image=self._get_brand_icon(),
            bg="#111827",
            bd=0,
        ).pack(side=tk.LEFT, padx=(0, 10))
        brand_text = tk.Frame(brand_row, bg="#111827")
        brand_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(
            brand_text,
            text="HRM BIOMETRICS",
            font=(config.THEME_FONT_FAMILY, 11, "bold"),
            fg="#F8FAFC",
            bg="#111827",
        ).pack(anchor=tk.W, pady=(2, 1))
        tk.Label(
            brand_text,
            text="PEOPLE OPERATIONS",
            font=(config.THEME_FONT_FAMILY, 7, "bold"),
            fg="#94A3B8",
            bg="#111827",
        ).pack(anchor=tk.W)

        tk.Label(
            self.sidebar,
            text="WORKSPACE",
            font=(config.THEME_FONT_FAMILY, 8, "bold"),
            fg="#64748B",
            bg="#111827",
            padx=20,
            pady=12,
        ).pack(anchor=tk.W, fill=tk.X)

        self.nav_frame = tk.Frame(self.sidebar, bg="#111827", pady=2)
        self.nav_frame.pack(fill=tk.X)

        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "▦   Overview"),
            ("employees", "▤   Employees"),
            ("enrolment", "◉   Face enrolment"),
            ("terminal", "⌁   Attendance terminal"),
            ("reports", "▥   Reports & analytics"),
        ]

        for screen_id, label_text in nav_items:
            btn = tk.Button(
                self.nav_frame,
                text=label_text,
                font=(config.THEME_FONT_FAMILY, 10, "normal"),
                fg="#CBD5E1",
                bg="#111827",
                activebackground="#1E293B",
                activeforeground="#FFFFFF",
                bd=0,
                relief="flat",
                anchor="w",
                padx=20,
                pady=13,
                cursor="hand2",
                command=lambda s=screen_id: self.show_view(s),
            )
            btn.pack(fill=tk.X)
            self.nav_buttons[screen_id] = btn

        # Bottom System Info
        info_frame = tk.Frame(self.sidebar, bg="#1E293B", padx=14, pady=13)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=14)

        tk.Label(
            info_frame,
            text="PROJECT OWNER",
            font=(config.THEME_FONT_FAMILY, 8, "bold"),
            fg="#5EEAD4",
            bg="#1E293B",
        ).pack(anchor=tk.W)

        tk.Label(
            info_frame,
            text=f"{config.STUDENT_NAME}\nID {config.STUDENT_ID}  ·  IIT3241",
            font=(config.THEME_FONT_FAMILY, 8, "normal"),
            fg="#E2E8F0",
            bg="#1E293B",
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(6, 8))

        tk.Label(
            info_frame,
            text=(
                f"OpenCV LBPH  ·  SQLite\n"
                f"Shift {config.STANDARD_SHIFT_START}–{config.STANDARD_SHIFT_END}  ·  "
                f"{config.STANDARD_WORK_HOURS_PER_DAY:.0f}h effective\n"
                f"Assumed lunch {config.LUNCH_BREAK_START}–{config.LUNCH_BREAK_END}"
            ),
            font=(config.THEME_FONT_FAMILY, 7, "normal"),
            fg="#94A3B8",
            bg="#1E293B",
            justify=tk.LEFT,
        ).pack(anchor=tk.W)

    def _build_topbar(self) -> None:
        """Create a clean page header above the active workspace view."""
        self.topbar = tk.Frame(
            self.content_container,
            bg="#FFFFFF",
            padx=28,
            pady=15,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
        )
        self.topbar.pack(fill=tk.X)

        title_block = tk.Frame(self.topbar, bg="#FFFFFF")
        title_block.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.lbl_page_title = tk.Label(
            title_block,
            text="Overview",
            font=(config.THEME_FONT_FAMILY, 17, "bold"),
            fg="#0F172A",
            bg="#FFFFFF",
        )
        self.lbl_page_title.pack(anchor=tk.W)
        self.lbl_page_subtitle = tk.Label(
            title_block,
            text="Workforce and attendance at a glance",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg="#FFFFFF",
        )
        self.lbl_page_subtitle.pack(anchor=tk.W, pady=(3, 0))

        header_controls = tk.Frame(self.topbar, bg="#FFFFFF")
        header_controls.pack(side=tk.RIGHT, anchor=tk.E)

        clock_card = tk.Frame(
            header_controls,
            bg=config.COLOR_SURFACE_ALT,
            padx=14,
            pady=7,
        )
        clock_card.pack(anchor=tk.E)
        self.lbl_header_time = tk.Label(
            clock_card,
            text="",
            font=(config.THEME_FONT_FAMILY, 17, "bold"),
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_SURFACE_ALT,
        )
        self.lbl_header_time.pack(anchor=tk.E)
        self.lbl_header_date = tk.Label(
            clock_card,
            text="",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_SURFACE_ALT,
        )
        self.lbl_header_date.pack(anchor=tk.E)

        action_row = tk.Frame(header_controls, bg="#FFFFFF")
        action_row.pack(anchor=tk.E, pady=(8, 0))
        self.btn_user_guide = ttk.Button(
            action_row,
            text="❔ User guide",
            command=self._show_user_guide,
        )
        self.btn_user_guide.pack(side=tk.LEFT)

        self.lbl_theme_toggle = ttk.Button(
            action_row,
            text="◐  Dark mode",
            style="Theme.TButton",
            command=self.toggle_theme,
        )
        self.lbl_theme_toggle.pack(side=tk.LEFT, padx=(8, 0))

    def _show_user_guide(self) -> None:
        """Open an in-app guide for the main HRM workflows."""
        existing_window = getattr(self, "_user_guide_window", None)
        if existing_window and existing_window.winfo_exists():
            existing_window.deiconify()
            existing_window.lift()
            return

        guide = tk.Toplevel(self)
        self._user_guide_window = guide
        guide.title("HRM application user guide")
        guide.geometry("760x620")
        guide.minsize(620, 480)
        guide.transient(self)

        container = ttk.Frame(guide, padding=20)
        container.pack(fill=tk.BOTH, expand=True)
        ttk.Label(
            container,
            text="Quick guide to the HRM app",
            font=config.FONT_TITLE,
            foreground=config.COLOR_PRIMARY_DARK,
        ).pack(anchor=tk.W, pady=(0, 12))

        content_frame = ttk.Frame(container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL)
        guide_text = tk.Text(
            content_frame,
            wrap=tk.WORD,
            font=config.FONT_BODY,
            padx=14,
            pady=12,
            relief=tk.FLAT,
            background=config.COLOR_SURFACE,
            foreground=config.COLOR_TEXT,
            yscrollcommand=scrollbar.set,
        )
        scrollbar.configure(command=guide_text.yview)
        guide_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        guide_text.tag_configure(
            "heading",
            font=config.FONT_BODY_BOLD,
            foreground=config.COLOR_PRIMARY,
            spacing1=10,
            spacing3=3,
        )

        guide_sections = (
            (
                "1. Register an employee",
                "Open Employees, choose Add New Employee, complete the required fields, then save. "
                "Use Add & Enroll Face to continue directly to face enrolment.",
            ),
            (
                "2. Enroll a face",
                "Select the employee in Face enrolment and start the webcam. Choose Capture Guided Poses, "
                "look forward, then turn slightly left and right when prompted. Keep one face in the wider "
                "guide; wait for five samples at each pose. When finished, train the LBPH model. "
                "You can also import clear, consented portrait images.",
            ),
            (
                "3. Record attendance",
                "Open Attendance terminal and select SMART_AUTO, CHECK_IN_ONLY, or CHECK_OUT_ONLY. "
                "Start Live Camera and let one employee face the camera. A successful check-in or check-out "
                "shows a confirmation message with the time and attendance details. Each continuous face "
                "appearance is processed once; step out of view for two seconds before scanning again. "
                "A new date starts a separate record while earlier attendance history is retained.",
            ),
            (
                "4. Review reports",
                "Open Reports & analytics to filter attendance records, review recognition diagnostics, "
                "and export the visible attendance or diagnostic data to CSV.",
            ),
            (
                "Troubleshooting",
                "If the face is not detected, improve lighting, move closer while keeping the whole face visible, "
                "and avoid having other faces in the camera view. For angled enrolment, turn only slightly and "
                "wait until the face box turns green before a sample is captured.",
            ),
        )
        for heading, description in guide_sections:
            guide_text.insert(tk.END, heading + "\n", "heading")
            guide_text.insert(tk.END, description + "\n")
        guide_text.configure(state=tk.DISABLED)

        buttons = ttk.Frame(container)
        buttons.pack(fill=tk.X, pady=(14, 0))
        ttk.Button(
            buttons,
            text="Open face enrolment",
            command=lambda: self._navigate_from_guide("enrolment", guide),
        ).pack(side=tk.LEFT)
        ttk.Button(
            buttons,
            text="Open attendance",
            command=lambda: self._navigate_from_guide("terminal", guide),
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(buttons, text="Close", command=guide.destroy).pack(side=tk.RIGHT)

    def _navigate_from_guide(self, screen_id: str, guide: tk.Toplevel) -> None:
        """Navigate to a workflow from the user guide and close the guide."""
        guide.destroy()
        self.show_view(screen_id)

    def show_view(self, screen_id: str) -> None:
        """Switch active view in content container."""
        # Cleanly stop camera on any previous view if leaving
        if hasattr(self, "current_view_id") and self.current_view_id in self.views:
            prev_view = self.views[self.current_view_id]
            if hasattr(prev_view, "stop_camera"):
                prev_view.stop_camera()

        # Instantiate view lazily if not present
        if screen_id not in self.views:
            if screen_id == "dashboard":
                view = DashboardView(self.view_container)
            elif screen_id == "employees":
                view = EmployeeView(self.view_container, navigate_callback=self.show_view)
            elif screen_id == "enrolment":
                view = FaceEnrolmentView(self.view_container, navigate_callback=self.show_view)
            elif screen_id == "terminal":
                view = AttendanceView(self.view_container, navigate_callback=self.show_view)
            elif screen_id == "reports":
                view = ReportView(self.view_container, navigate_callback=self.show_view)
            else:
                return
            self.views[screen_id] = view

        # Hide current view
        for v in self.views.values():
            v.pack_forget()

        # Display requested view
        target_view = self.views[screen_id]
        target_view.pack(fill=tk.BOTH, expand=True)

        # Trigger refresh on view if available
        if hasattr(target_view, "refresh_data"):
            target_view.refresh_data()
        elif hasattr(target_view, "refresh_employees"):
            target_view.refresh_employees()
        elif hasattr(target_view, "refresh_employee_dropdown"):
            target_view.refresh_employee_dropdown()
        elif hasattr(target_view, "refresh_terminal_log"):
            target_view.refresh_terminal_log()
        elif screen_id == "reports":
            target_view.refresh_attendance_tab()
            target_view.refresh_diagnostics_tab()

        self.current_view_id = screen_id
        page_titles = {
            "dashboard": ("Overview", "Workforce and attendance at a glance"),
            "employees": ("Employee directory", "Manage employee profiles and departments"),
            "enrolment": ("Face enrolment", "Register consented face samples for recognition"),
            "terminal": ("Attendance terminal", "Secure employee check-in and check-out"),
            "reports": ("Reports & analytics", "Review attendance history and recognition diagnostics"),
        }
        title, subtitle = page_titles[screen_id]
        self.lbl_page_title.config(text=title)
        self.lbl_page_subtitle.config(text=subtitle)

        # Update button highlights
        for sid, btn in self.nav_buttons.items():
            if sid == screen_id:
                btn.config(bg="#1E293B", fg="#5EEAD4", font=(config.THEME_FONT_FAMILY, 10, "bold"))
            else:
                btn.config(bg="#111827", fg="#CBD5E1", font=(config.THEME_FONT_FAMILY, 10, "normal"))

        # Update status message
        self.lbl_status_msg.config(text=f"{title}  ·  {config.COURSE_NAME} / {config.EXAM_CODE}")

    def _start_clock(self) -> None:
        """Update the prominent local clock and compact status timestamp."""
        now = datetime.now()
        self.lbl_header_time.config(text=now.strftime("%H:%M:%S"))
        self.lbl_header_date.config(text=now.strftime("%A, %d %B %Y"))
        self.lbl_status_clock.config(text=now.strftime("%Y-%m-%d  %H:%M:%S"))
        self.after(1000, self._start_clock)

    def _on_close(self) -> None:
        """Clean shutdown handler."""
        for v in self.views.values():
            if hasattr(v, "stop_camera"):
                v.stop_camera()
        self.destroy()
