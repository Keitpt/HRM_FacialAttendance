"""
Employee Management View Module
-------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Provides full CRUD capabilities for employees and departments, multi-criteria
search/filter, and confirmation protection for destructive operations.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
from datetime import datetime
from typing import Optional, Dict, Any, List, Callable

import config
from database.repositories import EmployeeRepository, DepartmentRepository
from services.employee_csv_import_service import (
    IMPORT_FILENAME,
    EmployeeCsvImportError,
    EmployeeCsvImportService,
    InvalidImportFilenameError,
)
from services.validator import DataValidator


class EmployeeFormDialog(tk.Toplevel):
    """Modal dialog for creating and editing employee profiles."""

    def __init__(
        self,
        parent: tk.Widget,
        dept_repo: DepartmentRepository,
        emp_repo: EmployeeRepository,
        validator: DataValidator,
        employee_data: Optional[Dict[str, Any]] = None,
        on_save_callback: Optional[Callable[[], None]] = None,
        on_created_callback: Optional[Callable[[int], None]] = None,
    ):
        super().__init__(parent)
        self.dept_repo = dept_repo
        self.emp_repo = emp_repo
        self.validator = validator
        self.employee_data = employee_data
        self.on_save_callback = on_save_callback
        self.on_created_callback = on_created_callback
        self.is_edit = employee_data is not None

        self.title("Edit Employee Profile" if self.is_edit else "Add New Employee")
        self.geometry("520x560")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.departments = self.dept_repo.get_all()
        self.dept_map = {f"{d['dept_code']} - {d['dept_name']}": d["id"] for d in self.departments}

        self._build_form()
        if self.is_edit:
            self._populate_fields()

        # Center on parent
        self.geometry(f"+{parent.winfo_rootx() + 50}+{parent.winfo_rooty() + 50}")

    def _build_form(self) -> None:
        """Create form input fields."""
        main_frame = ttk.Frame(self, padding="25 20 25 20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        header_text = "Edit Employee Information" if self.is_edit else "Register New Employee"
        lbl_head = ttk.Label(main_frame, text=header_text, font=config.FONT_HEADING, foreground=config.COLOR_PRIMARY)
        lbl_head.pack(anchor=tk.W, pady=(0, 15))

        grid_frame = ttk.Frame(main_frame)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        grid_frame.columnconfigure(1, weight=1)

        fields = [
            ("Employee Code *:", "ent_code"),
            ("Full Name *:", "ent_name"),
            ("Department *:", "cmb_dept"),
            ("Job Position *:", "ent_pos"),
            ("Email Address *:", "ent_email"),
            ("Phone Number *:", "ent_phone"),
            ("Join Date (YYYY-MM-DD) *:", "ent_join"),
            ("Hourly Rate ($/hr) *:", "ent_rate"),
            ("Employment Status *:", "cmb_status"),
        ]

        self.widgets = {}

        for row_idx, (label_text, widget_id) in enumerate(fields):
            lbl = ttk.Label(grid_frame, text=label_text, font=config.FONT_BODY)
            lbl.grid(row=row_idx, column=0, sticky=tk.W, pady=6, padx=(0, 15))

            if widget_id == "cmb_dept":
                w = ttk.Combobox(grid_frame, values=list(self.dept_map.keys()), state="readonly", font=config.FONT_BODY)
                if self.departments:
                    default_index = next(
                        (
                            index
                            for index, name in enumerate(self.dept_map)
                            if name.startswith("OPS - ")
                        ),
                        0,
                    )
                    w.current(default_index)
            elif widget_id == "cmb_status":
                w = ttk.Combobox(grid_frame, values=["Active", "Inactive"], state="readonly", font=config.FONT_BODY)
                w.current(0)
            else:
                w = ttk.Entry(grid_frame, font=config.FONT_BODY)
                if widget_id == "ent_join" and not self.is_edit:
                    w.insert(0, datetime.now().strftime("%Y-%m-%d"))
                elif widget_id == "ent_rate" and not self.is_edit:
                    w.insert(0, "30.00")

            w.grid(row=row_idx, column=1, sticky="ew", pady=6)
            self.widgets[widget_id] = w

        # Disable editing employee code in edit mode for referential stability
        if self.is_edit:
            self.widgets["ent_code"].configure(state="disabled")

        # Buttons frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        btn_cancel = ttk.Button(btn_frame, text="Cancel", command=self.destroy)
        btn_cancel.pack(side=tk.RIGHT, padx=(8, 0))

        btn_save = ttk.Button(btn_frame, text="Save Profile", command=self._save)
        btn_save.pack(side=tk.RIGHT)

    def _populate_fields(self) -> None:
        """Fill inputs with existing record values."""
        emp = self.employee_data
        self.widgets["ent_code"].insert(0, emp.get("emp_code", ""))
        self.widgets["ent_name"].insert(0, emp.get("full_name", ""))
        self.widgets["ent_pos"].insert(0, emp.get("position", ""))
        self.widgets["ent_email"].insert(0, emp.get("email", ""))
        self.widgets["ent_phone"].insert(0, emp.get("phone", ""))
        self.widgets["ent_join"].insert(0, emp.get("join_date", ""))
        self.widgets["ent_rate"].delete(0, tk.END)
        self.widgets["ent_rate"].insert(0, str(emp.get("hourly_rate", 0.0)))

        # Match department
        dept_id = emp.get("department_id")
        for name_key, d_id in self.dept_map.items():
            if d_id == dept_id:
                self.widgets["cmb_dept"].set(name_key)
                break

        # Match status
        self.widgets["cmb_status"].set(emp.get("status", "Active"))

    def _save(self) -> None:
        """Validate and commit employee form submission."""
        # Gather inputs
        dept_str = self.widgets["cmb_dept"].get()
        dept_id = self.dept_map.get(dept_str)

        payload = {
            "emp_code": self.employee_data["emp_code"] if self.is_edit else self.widgets["ent_code"].get().strip().upper(),
            "full_name": self.widgets["ent_name"].get().strip(),
            "department_id": dept_id,
            "position": self.widgets["ent_pos"].get().strip(),
            "email": self.widgets["ent_email"].get().strip().lower(),
            "phone": self.widgets["ent_phone"].get().strip(),
            "join_date": self.widgets["ent_join"].get().strip(),
            "status": self.widgets["cmb_status"].get(),
            "hourly_rate": self.widgets["ent_rate"].get().strip(),
        }

        # Run validation
        current_emp_id = self.employee_data["id"] if self.is_edit else None
        valid, errors = self.validator.validate_employee_payload(payload, is_update=self.is_edit, current_emp_id=current_emp_id)

        if not valid:
            error_message = "\n• " + "\n• ".join(errors)
            messagebox.showerror("Input Validation Errors", f"Please correct the following errors:{error_message}", parent=self)
            return

        created_emp_id = None
        try:
            if self.is_edit:
                self.emp_repo.update(
                    emp_id=current_emp_id,
                    emp_code=payload["emp_code"],
                    full_name=payload["full_name"],
                    department_id=payload["department_id"],
                    position=payload["position"],
                    email=payload["email"],
                    phone=payload["phone"],
                    join_date=payload["join_date"],
                    status=payload["status"],
                    hourly_rate=float(payload["hourly_rate"]),
                )
            else:
                created_emp_id = self.emp_repo.create(
                    emp_code=payload["emp_code"],
                    full_name=payload["full_name"],
                    department_id=payload["department_id"],
                    position=payload["position"],
                    email=payload["email"],
                    phone=payload["phone"],
                    join_date=payload["join_date"],
                    status=payload["status"],
                    hourly_rate=float(payload["hourly_rate"]),
                    face_enrolled=0,
                )
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to persist employee record:\n{str(e)}", parent=self)
            return

        action = "updated" if self.is_edit else "registered"
        messagebox.showinfo(
            "Success",
            f"Employee {payload['full_name']} {action} successfully.",
            parent=self,
        )

        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception as exc:
                parent = self.master
                self.destroy()
                messagebox.showerror(
                    "Employee List Refresh Error",
                    f"The employee was saved, but the directory could not be refreshed:\n{exc}",
                    parent=parent,
                )
                return

        parent = self.master
        self.destroy()
        if created_emp_id is not None and self.on_created_callback:
            try:
                self.on_created_callback(created_emp_id)
            except Exception as exc:
                messagebox.showerror(
                    "Face Enrolment Navigation Error",
                    f"The employee was saved, but Face Enrolment could not be opened:\n{exc}",
                    parent=parent,
                )


class EmployeeView(ttk.Frame):
    """Main view for Employee Management, filtering, and CRUD operations."""

    def __init__(self, parent: tk.Widget, navigate_callback: Optional[callable] = None):
        super().__init__(parent)
        self.navigate_callback = navigate_callback

        self.emp_repo = EmployeeRepository()
        self.dept_repo = DepartmentRepository()
        self.validator = DataValidator(self.emp_repo, self.dept_repo)
        self.csv_import_service = EmployeeCsvImportService(
            self.emp_repo,
            self.dept_repo,
            self.validator,
        )

        self.departments = self.dept_repo.get_all()
        self.dept_filter_map = {"All Departments": 0}
        for d in self.departments:
            self.dept_filter_map[f"{d['dept_code']} - {d['dept_name']}"] = d["id"]

        self._build_ui()
        self.refresh_employees()

    def _build_ui(self) -> None:
        """Construct Employee View layout."""
        container = ttk.Frame(self, padding="20 20 20 20")
        container.pack(fill=tk.BOTH, expand=True)

        # 1. Header & Action Buttons
        top_bar = ttk.Frame(container)
        top_bar.pack(fill=tk.X, pady=(0, 15))

        title_lbl = ttk.Label(top_bar, text="Employee Directory & Profile Management", font=config.FONT_TITLE, foreground=config.COLOR_PRIMARY_DARK)
        title_lbl.pack(side=tk.LEFT)

        btn_add_enroll = ttk.Button(
            top_bar,
            text="➕ Add & Enroll Face",
            command=lambda: self._add_employee(enroll_after_save=True),
        )
        btn_add_enroll.pack(side=tk.RIGHT)
        btn_add = ttk.Button(top_bar, text="➕ Add New Employee", command=self._add_employee)
        btn_add.pack(side=tk.RIGHT, padx=(0, 8))
        btn_import = ttk.Button(
            top_bar,
            text="Import CSV (import.csv)",
            style="Theme.TButton",
            command=self._import_employees_csv,
        )
        btn_import.pack(side=tk.RIGHT, padx=(0, 8))

        # 2. Multi-Criteria Search & Filter Toolbar
        filter_frame = ttk.LabelFrame(container, text=" Multi-Criteria Search & Filter ", padding="10 10 10 10")
        filter_frame.pack(fill=tk.X, pady=(0, 15))

        # Keyword Box
        ttk.Label(filter_frame, text="Keyword:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 5))
        self.ent_search = ttk.Entry(filter_frame, width=22, font=config.FONT_BODY)
        self.ent_search.pack(side=tk.LEFT, padx=(0, 15))
        self.ent_search.bind("<Return>", lambda e: self.search_employees())

        # Department Dropdown
        ttk.Label(filter_frame, text="Department:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 5))
        self.cmb_dept_filter = ttk.Combobox(filter_frame, values=list(self.dept_filter_map.keys()), state="readonly", width=26, font=config.FONT_BODY)
        self.cmb_dept_filter.current(0)
        self.cmb_dept_filter.pack(side=tk.LEFT, padx=(0, 15))

        # Status Dropdown
        ttk.Label(filter_frame, text="Status:", font=config.FONT_SMALL).pack(side=tk.LEFT, padx=(0, 5))
        self.cmb_status_filter = ttk.Combobox(filter_frame, values=["All", "Active", "Inactive"], state="readonly", width=12, font=config.FONT_BODY)
        self.cmb_status_filter.current(0)
        self.cmb_status_filter.pack(side=tk.LEFT, padx=(0, 15))

        # Action Buttons
        btn_search = ttk.Button(filter_frame, text="🔍 Search", command=self.search_employees)
        btn_search.pack(side=tk.LEFT, padx=(0, 8))

        btn_reset = ttk.Button(filter_frame, text="↺ Reset", command=self.reset_filters)
        btn_reset.pack(side=tk.LEFT)

        # 3. Employee Treeview Table
        table_frame = ttk.Frame(container)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        columns = ("id", "code", "name", "dept", "position", "email", "phone", "join_date", "status", "rate", "biometrics")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("code", text="Emp Code")
        self.tree.heading("name", text="Full Name")
        self.tree.heading("dept", text="Department")
        self.tree.heading("position", text="Job Position")
        self.tree.heading("email", text="Email Address")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("join_date", text="Join Date")
        self.tree.heading("status", text="Status")
        self.tree.heading("rate", text="Rate ($/h)")
        self.tree.heading("biometrics", text="Face Biometrics")

        self.tree.column("id", width=45, anchor=tk.CENTER)
        self.tree.column("code", width=85, anchor=tk.CENTER)
        self.tree.column("name", width=140, anchor=tk.W)
        self.tree.column("dept", width=140, anchor=tk.W)
        self.tree.column("position", width=150, anchor=tk.W)
        self.tree.column("email", width=170, anchor=tk.W)
        self.tree.column("phone", width=120, anchor=tk.W)
        self.tree.column("join_date", width=95, anchor=tk.CENTER)
        self.tree.column("status", width=75, anchor=tk.CENTER)
        self.tree.column("rate", width=75, anchor=tk.E)
        self.tree.column("biometrics", width=110, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda e: self._edit_selected_employee())

        # 4. Bottom Toolbar for Destructive and Management Actions
        bot_bar = ttk.Frame(container)
        bot_bar.pack(fill=tk.X)

        self.lbl_count = ttk.Label(bot_bar, text="Showing 0 employees", font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED)
        self.lbl_count.pack(side=tk.LEFT)

        btn_delete = ttk.Button(bot_bar, text="🗑 Delete Employee", command=self._delete_employee)
        btn_delete.pack(side=tk.RIGHT, padx=(8, 0))

        btn_reset_face = ttk.Button(bot_bar, text="🔄 Reset Face Biometrics", command=self._reset_face_data)
        btn_reset_face.pack(side=tk.RIGHT, padx=(8, 0))

        btn_edit = ttk.Button(bot_bar, text="✏ Edit Selected", command=self._edit_selected_employee)
        btn_edit.pack(side=tk.RIGHT)

    def _import_employees_csv(self) -> None:
        """Select the required CSV file, import employee data, and offer enrolment."""
        selected_path = filedialog.askopenfilename(
            parent=self,
            title="Select import.csv",
            initialdir=str(config.APP_DIR),
            initialfile=IMPORT_FILENAME,
            filetypes=[
                ("CSV files", "*.csv"),
                ("All files", "*.*"),
            ],
        )
        if not selected_path:
            return

        try:
            result = self.csv_import_service.import_file(selected_path)
        except InvalidImportFilenameError:
            messagebox.showerror(
                "Import Error",
                "Invalid filename. The selected data file must be named exactly import.csv.",
                parent=self,
            )
            return
        except EmployeeCsvImportError as exc:
            messagebox.showerror("CSV Import Failed", str(exc), parent=self)
            return
        except sqlite3.Error as exc:
            messagebox.showerror(
                "CSV Import Failed",
                f"Database error while importing employees:\n{exc}",
                parent=self,
            )
            return

        self.refresh_employees()
        if result.imported_count == 0:
            details = "\n".join(result.skipped_rows[:10])
            if len(result.skipped_rows) > 10:
                details += f"\n...and {len(result.skipped_rows) - 10} more row(s)."
            messagebox.showerror(
                "CSV Import Failed",
                "No employees were imported from import.csv."
                + (f"\n\n{details}" if details else ""),
                parent=self,
            )
            return

        message = (
            f"Successfully imported {result.imported_count} employees from import.csv!\n"
            f"Added: {result.inserted} | Updated: {result.updated} | "
            f"Skipped: {len(result.skipped_rows)}.\n\n"
            "Next step: Open 'Face Enrolment' (or select an imported employee and "
            "click Capture) to collect and save face samples, then train the model. "
            "Once enrolled, employees can check in and out at the Attendance Terminal."
        )
        if result.skipped_rows:
            details = "\n".join(result.skipped_rows[:10])
            if len(result.skipped_rows) > 10:
                details += f"\n...and {len(result.skipped_rows) - 10} more row(s)."
            message += f"\n\nSome rows could not be imported:\n{details}"

        messagebox.showinfo("CSV Import Complete", message, parent=self)
        if result.first_employee_id is not None:
            self._open_enrolment_for_employee(result.first_employee_id)
        elif self.navigate_callback:
            self.navigate_callback("enrolment")

    def refresh_employees(self) -> None:
        """Query all employees and populate Treeview."""
        employees = self.emp_repo.get_all()
        self._populate_tree(employees)

    def search_employees(self) -> None:
        """Filter employees using search criteria."""
        keyword = self.ent_search.get().strip()
        dept_str = self.cmb_dept_filter.get()
        dept_id = self.dept_filter_map.get(dept_str, 0)
        status = self.cmb_status_filter.get()

        results = self.emp_repo.search(
            keyword=keyword if keyword else None,
            department_id=dept_id if dept_id > 0 else None,
            status=status if status != "All" else None,
        )
        self._populate_tree(results)

    def reset_filters(self) -> None:
        """Reset search filters to default."""
        self.ent_search.delete(0, tk.END)
        self.cmb_dept_filter.current(0)
        self.cmb_status_filter.current(0)
        self.refresh_employees()

    def _populate_tree(self, employees: List[Dict[str, Any]]) -> None:
        """Render employee list into Treeview."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        for e in employees:
            enrolled_badge = "✓ Enrolled" if e.get("face_enrolled") == 1 else "✗ Pending"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    e["id"],
                    e["emp_code"],
                    e["full_name"],
                    e.get("dept_name", ""),
                    e["position"],
                    e["email"],
                    e["phone"],
                    e["join_date"],
                    e["status"],
                    f"${float(e.get('hourly_rate', 0.0)):.2f}",
                    enrolled_badge,
                ),
            )

        self.lbl_count.config(text=f"Showing {len(employees)} employee profiles")

    def _get_selected_employee_id(self) -> Optional[int]:
        """Return the ID of the currently highlighted row."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select an employee row from the table first.")
            return None
        values = self.tree.item(selected[0], "values")
        return int(values[0])

    def _add_employee(self, enroll_after_save: bool = False) -> None:
        """Register an employee, optionally continuing directly to face enrolment."""
        EmployeeFormDialog(
            parent=self,
            dept_repo=self.dept_repo,
            emp_repo=self.emp_repo,
            validator=self.validator,
            employee_data=None,
            on_save_callback=self.refresh_employees,
            on_created_callback=(
                self._open_enrolment_for_employee if enroll_after_save else None
            ),
        )

    def _open_enrolment_for_employee(self, emp_id: int) -> None:
        """Open face enrolment with the newly registered employee selected."""
        employee = self.emp_repo.get_by_id(emp_id)
        if not employee:
            messagebox.showerror(
                "Employee Not Found",
                f"Employee ID {emp_id} was saved, but could not be loaded for face enrolment.",
            )
            return

        if not self.navigate_callback:
            messagebox.showinfo(
                "Employee Registered",
                f"{employee['full_name']} was registered. Open Face Enrolment to scan their face.",
            )
            return

        self.navigate_callback("enrolment")

        def select_new_employee():
            views = getattr(self.winfo_toplevel(), "views", {})
            enrolment_view = views.get("enrolment")
            if not enrolment_view or not enrolment_view.select_employee_by_code(
                employee["emp_code"]
            ):
                messagebox.showerror(
                    "Face Enrolment",
                    f"Could not select {employee['full_name']} for face enrolment.",
                )

        self.after_idle(select_new_employee)

    def _edit_selected_employee(self) -> None:
        """Open edit form for selected employee."""
        emp_id = self._get_selected_employee_id()
        if emp_id is None:
            return

        emp = self.emp_repo.get_by_id(emp_id)
        if not emp:
            messagebox.showerror("Error", f"Employee with ID {emp_id} not found.")
            return

        EmployeeFormDialog(
            parent=self,
            dept_repo=self.dept_repo,
            emp_repo=self.emp_repo,
            validator=self.validator,
            employee_data=emp,
            on_save_callback=self.refresh_employees,
        )

    def _delete_employee(self) -> None:
        """
        Delete employee with confirmation dialog (Criterion 9).
        Cascades linked attendance and preserves audit logs.
        """
        emp_id = self._get_selected_employee_id()
        if emp_id is None:
            return

        emp = self.emp_repo.get_by_id(emp_id)
        if not emp:
            return

        confirm = messagebox.askyesno(
            "Confirm Destructive Action",
            f"Are you sure you want to delete employee:\n\n"
            f"• Code: {emp['emp_code']}\n"
            f"• Name: {emp['full_name']}\n"
            f"• Dept: {emp.get('dept_name', '')}\n\n"
            f"WARNING: All linked attendance history and face references will be permanently removed!\n"
            f"This action cannot be undone.",
            icon=messagebox.WARNING,
        )

        if not confirm:
            return

        try:
            # 1. Clean face dataset files
            emp_folder = config.FACE_DATASET_DIR / emp["emp_code"]
            if emp_folder.exists():
                import shutil
                shutil.rmtree(emp_folder)

            # 2. Delete database record
            self.emp_repo.delete(emp_id)
            messagebox.showinfo("Deleted", f"Employee {emp['full_name']} ({emp['emp_code']}) was deleted successfully.")
            self.refresh_employees()

        except Exception as e:
            messagebox.showerror("Deletion Error", f"Failed to delete employee:\n{str(e)}")

    def _reset_face_data(self) -> None:
        """
        Reset facial biometric references for an employee with confirmation.
        """
        emp_id = self._get_selected_employee_id()
        if emp_id is None:
            return

        emp = self.emp_repo.get_by_id(emp_id)
        if not emp:
            return

        confirm = messagebox.askyesno(
            "Confirm Reset Face Data",
            f"Are you sure you want to reset facial biometrics for:\n"
            f"• {emp['full_name']} ({emp['emp_code']})?\n\n"
            f"This will delete enrolled face image samples and require re-enrolment.",
            icon=messagebox.QUESTION,
        )

        if not confirm:
            return

        try:
            emp_folder = config.FACE_DATASET_DIR / emp["emp_code"]
            if emp_folder.exists():
                import shutil
                shutil.rmtree(emp_folder)

            self.emp_repo.update_face_enrolled(emp_id, False)
            messagebox.showinfo("Reset Complete", f"Face biometrics reset for {emp['full_name']}.\nPlease re-enrol faces.")
            self.refresh_employees()

        except Exception as e:
            messagebox.showerror("Reset Error", f"Failed to reset face references:\n{str(e)}")
