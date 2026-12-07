"""
Validation Service Module
-------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Encapsulates all input validation, regular expression pattern matching,
and relational constraint checks before persisting to the database.
"""

import re
from datetime import datetime
from typing import Tuple, List, Dict, Any, Optional
from database.repositories import EmployeeRepository, DepartmentRepository


class DataValidator:
    """Validator ensuring domain constraints, business rules, and relational integrity."""

    EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    PHONE_REGEX = re.compile(r"^\+?[0-9\s\-]{8,18}$")
    EMP_CODE_REGEX = re.compile(r"^[A-Z0-9_-]{3,12}$", re.IGNORECASE)

    def __init__(self, emp_repo: Optional[EmployeeRepository] = None, dept_repo: Optional[DepartmentRepository] = None):
        self.emp_repo = emp_repo or EmployeeRepository()
        self.dept_repo = dept_repo or DepartmentRepository()

    def validate_emp_code(self, code: str, current_emp_id: Optional[int] = None) -> Tuple[bool, str]:
        """Validate employee identification code format and uniqueness."""
        if not code or not code.strip():
            return False, "Employee Code is required."
        code = code.strip().upper()
        if not self.EMP_CODE_REGEX.match(code):
            return False, "Employee Code must be 3-12 alphanumeric characters (e.g., EMP001)."

        # Uniqueness check
        existing = self.emp_repo.get_by_code(code)
        if existing and (current_emp_id is None or existing["id"] != current_emp_id):
            return False, f"Employee Code '{code}' is already assigned to {existing['full_name']}."

        return True, ""

    def validate_full_name(self, name: str) -> Tuple[bool, str]:
        """Validate that employee full name is non-empty and realistic."""
        if not name or not name.strip():
            return False, "Full Name is required."
        name_clean = name.strip()
        if len(name_clean) < 2:
            return False, "Full Name must contain at least 2 characters."
        if len(name_clean) > 80:
            return False, "Full Name exceeds maximum limit of 80 characters."
        return True, ""

    def validate_email(self, email: str, current_emp_id: Optional[int] = None) -> Tuple[bool, str]:
        """Validate email format and uniqueness."""
        if not email or not email.strip():
            return False, "Email address is required."
        email_clean = email.strip().lower()
        if not self.EMAIL_REGEX.match(email_clean):
            return False, "Invalid email format (e.g., user@company.com)."

        # Uniqueness check
        existing = self.emp_repo.get_by_email(email_clean)
        if existing and (current_emp_id is None or existing["id"] != current_emp_id):
            return False, f"Email '{email_clean}' is already registered to another employee."

        return True, ""

    def validate_phone(self, phone: str) -> Tuple[bool, str]:
        """Validate telephone / mobile number format."""
        if not phone or not phone.strip():
            return False, "Phone number is required."
        if not self.PHONE_REGEX.match(phone.strip()):
            return False, "Invalid phone number format (digits, spaces, hyphens, min 8 digits)."
        return True, ""

    def validate_date(self, date_str: str, field_name: str = "Date") -> Tuple[bool, str]:
        """Validate date string matching YYYY-MM-DD."""
        if not date_str or not date_str.strip():
            return False, f"{field_name} is required."
        try:
            parsed = datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
            if parsed.year < 1950 or parsed.year > 2100:
                return False, f"{field_name} year must be between 1950 and 2100."
            return True, ""
        except ValueError:
            return False, f"{field_name} must follow YYYY-MM-DD format (e.g. 2026-10-22)."

    def validate_hourly_rate(self, rate_val: Any) -> Tuple[bool, str]:
        """Validate non-negative numeric wage rate."""
        try:
            val = float(rate_val)
            if val < 0:
                return False, "Hourly Rate cannot be negative."
            if val > 10000.0:
                return False, "Hourly Rate exceeds allowable limit (10000.0)."
            return True, ""
        except (ValueError, TypeError):
            return False, "Hourly Rate must be a valid number (e.g., 25.50)."

    def validate_department_id(self, dept_id: Any) -> Tuple[bool, str]:
        """Validate that the department exists in the database."""
        try:
            d_id = int(dept_id)
            dept = self.dept_repo.get_by_id(d_id)
            if not dept:
                return False, f"Selected Department ID ({d_id}) does not exist."
            return True, ""
        except (ValueError, TypeError):
            return False, "Please select a valid Department."

    def validate_employee_payload(
        self,
        payload: Dict[str, Any],
        is_update: bool = False,
        current_emp_id: Optional[int] = None,
    ) -> Tuple[bool, List[str]]:
        """Validate complete employee form submission, collecting all errors."""
        errors: List[str] = []

        # 1. Emp Code
        valid, msg = self.validate_emp_code(payload.get("emp_code", ""), current_emp_id if is_update else None)
        if not valid:
            errors.append(msg)

        # 2. Full Name
        valid, msg = self.validate_full_name(payload.get("full_name", ""))
        if not valid:
            errors.append(msg)

        # 3. Department
        valid, msg = self.validate_department_id(payload.get("department_id"))
        if not valid:
            errors.append(msg)

        # 4. Position
        pos = payload.get("position", "")
        if not pos or not pos.strip():
            errors.append("Position / Job Title is required.")

        # 5. Email
        valid, msg = self.validate_email(payload.get("email", ""), current_emp_id if is_update else None)
        if not valid:
            errors.append(msg)

        # 6. Phone
        valid, msg = self.validate_phone(payload.get("phone", ""))
        if not valid:
            errors.append(msg)

        # 7. Join Date
        valid, msg = self.validate_date(payload.get("join_date", ""), "Join Date")
        if not valid:
            errors.append(msg)

        # 8. Status
        status = payload.get("status", "Active")
        if status not in ("Active", "Inactive"):
            errors.append("Status must be either 'Active' or 'Inactive'.")

        # 9. Hourly Rate
        valid, msg = self.validate_hourly_rate(payload.get("hourly_rate", 0.0))
        if not valid:
            errors.append(msg)

        return len(errors) == 0, errors

