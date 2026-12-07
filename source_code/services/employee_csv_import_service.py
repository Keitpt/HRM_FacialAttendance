"""Import employee records from the project's named CSV template."""

import csv
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from database.repositories import DepartmentRepository, EmployeeRepository
from services.validator import DataValidator


IMPORT_FILENAME = "import.csv"


class EmployeeCsvImportError(ValueError):
    """Raised when an employee CSV cannot be imported."""


class InvalidImportFilenameError(EmployeeCsvImportError):
    """Raised when the selected file does not use the required name."""


@dataclass
class EmployeeCsvImportResult:
    """Counts and row-level outcomes from an employee CSV import."""

    inserted: int = 0
    updated: int = 0
    skipped_rows: list[str] = field(default_factory=list)
    first_employee_id: int | None = None

    @property
    def imported_count(self) -> int:
        return self.inserted + self.updated


class EmployeeCsvImportService:
    """Validate and upsert employees from a CSV file named ``import.csv``."""

    HEADER_ALIASES = {
        "code": "emp_code",
        "employeecode": "emp_code",
        "empcode": "emp_code",
        "fullname": "full_name",
        "name": "full_name",
        "department": "department",
        "departmentcode": "department",
        "departmentid": "department_id",
        "departmentname": "department",
        "dept": "department",
        "deptcode": "department",
        "deptname": "department",
        "email": "email",
        "emailaddress": "email",
        "jobposition": "position",
        "jobtitle": "position",
        "position": "position",
        "phone": "phone",
        "phonenumber": "phone",
        "joindate": "join_date",
        "datejoined": "join_date",
        "employmentstatus": "status",
        "status": "status",
        "hourlyrate": "hourly_rate",
        "rate": "hourly_rate",
    }
    REQUIRED_FIELDS = (
        "emp_code",
        "full_name",
        "department",
        "position",
        "email",
        "phone",
        "join_date",
    )
    FIELD_LABELS = {
        "emp_code": "Emp Code",
        "full_name": "Full Name",
        "department": "Department",
        "position": "Position",
        "email": "Email",
        "phone": "Phone",
        "join_date": "Join Date",
    }

    def __init__(
        self,
        employee_repository: EmployeeRepository | None = None,
        department_repository: DepartmentRepository | None = None,
        validator: DataValidator | None = None,
    ):
        self.employee_repository = employee_repository or EmployeeRepository()
        self.department_repository = department_repository or DepartmentRepository(
            self.employee_repository.db
        )
        self.validator = validator or DataValidator(
            self.employee_repository, self.department_repository
        )

    @staticmethod
    def _normalize_header(value: str) -> str:
        return re.sub(r"[^a-z0-9]", "", value.casefold())

    def _resolve_department(
        self,
        value: str,
        departments_by_code: dict[str, dict[str, Any]],
        departments_by_name: dict[str, dict[str, Any]],
        departments_by_id: dict[str, dict[str, Any]],
    ) -> dict[str, Any] | None:
        department_value = value.strip()
        department = (
            departments_by_code.get(department_value.casefold())
            or departments_by_name.get(department_value.casefold())
            or departments_by_id.get(department_value)
        )
        if department:
            return department

        if " - " in department_value:
            parts = [part.strip().casefold() for part in department_value.split(" - ")]
            for end in range(1, len(parts) + 1):
                candidate = " - ".join(parts[:end])
                department = (
                    departments_by_code.get(candidate)
                    or departments_by_name.get(candidate)
                )
                if department:
                    return department
        return None

    def import_file(self, file_path: str | Path) -> EmployeeCsvImportResult:
        """Read, validate, and insert or update employees from ``import.csv``."""
        path = Path(file_path)
        if path.name != IMPORT_FILENAME:
            raise InvalidImportFilenameError(
                "The uploaded data file must be named exactly import.csv."
            )
        if not path.is_file():
            raise EmployeeCsvImportError(f"File not found: {path}")

        try:
            with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file)
                if not reader.fieldnames:
                    raise EmployeeCsvImportError(
                        "The CSV file is empty or does not contain a header row."
                    )

                field_map: dict[str, str] = {}
                for header in reader.fieldnames:
                    normalized = self._normalize_header(header or "")
                    field_name = self.HEADER_ALIASES.get(normalized)
                    if field_name:
                        if field_name in field_map.values():
                            raise EmployeeCsvImportError(
                                f"The CSV contains more than one column for {field_name.replace('_', ' ')}."
                            )
                        field_map[header] = field_name

                mapped_fields = set(field_map.values())
                missing_fields = [
                    self.FIELD_LABELS[field]
                    for field in self.REQUIRED_FIELDS
                    if field not in mapped_fields
                ]
                if missing_fields:
                    raise EmployeeCsvImportError(
                        "Missing required columns: " + ", ".join(missing_fields) + "."
                    )

                return self._import_rows(reader, field_map)
        except (csv.Error, UnicodeDecodeError, OSError) as exc:
            raise EmployeeCsvImportError(f"Unable to read the CSV file: {exc}") from exc

    def _import_rows(
        self,
        reader: csv.DictReader,
        field_map: dict[str, str],
    ) -> EmployeeCsvImportResult:
        result = EmployeeCsvImportResult()
        departments = self.department_repository.get_all()
        departments_by_code = {
            str(department["dept_code"]).casefold(): department
            for department in departments
        }
        departments_by_name = {
            str(department["dept_name"]).casefold(): department
            for department in departments
        }
        departments_by_id = {str(department["id"]): department for department in departments}
        rows_seen = 0

        for line_number, row in enumerate(reader, start=2):
            if not row or all(
                not (value or "").strip()
                for key, value in row.items()
                if key is not None
            ):
                continue
            rows_seen += 1

            if None in row:
                result.skipped_rows.append(
                    f"Row {line_number}: The row contains more values than the header."
                )
                continue

            values = {
                field_name: (row.get(header) or "").strip()
                for header, field_name in field_map.items()
            }
            department = self._resolve_department(
                values.get("department", ""),
                departments_by_code,
                departments_by_name,
                departments_by_id,
            )
            if department is None and values.get("department_id"):
                department = departments_by_id.get(values["department_id"])
            if department is None:
                result.skipped_rows.append(
                    f"Row {line_number}: Department '{values.get('department', '')}' was not found. "
                    "Use an existing department name or code."
                )
                continue

            payload = {
                "emp_code": values.get("emp_code", "").upper(),
                "full_name": values.get("full_name", ""),
                "department_id": department["id"],
                "position": values.get("position", ""),
                "email": values.get("email", "").lower(),
                "phone": values.get("phone", ""),
                "join_date": values.get("join_date", ""),
                "status": values.get("status", "Active") or "Active",
                "hourly_rate": values.get("hourly_rate", "0") or "0",
            }
            if payload["status"].casefold() in ("active", "inactive"):
                payload["status"] = payload["status"].capitalize()

            existing = self.employee_repository.get_by_code(payload["emp_code"])
            is_update = existing is not None
            valid, errors = self.validator.validate_employee_payload(
                payload,
                is_update=is_update,
                current_emp_id=existing["id"] if existing else None,
            )
            if not valid:
                result.skipped_rows.append(
                    f"Row {line_number}: " + " ".join(errors)
                )
                continue

            try:
                if existing:
                    employee_id = existing["id"]
                    self.employee_repository.update(
                        emp_id=employee_id,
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
                    result.updated += 1
                else:
                    employee_id = self.employee_repository.create(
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
                    result.inserted += 1

                if result.first_employee_id is None:
                    result.first_employee_id = employee_id
            except sqlite3.IntegrityError as exc:
                result.skipped_rows.append(
                    f"Row {line_number}: Database rejected this employee ({exc})."
                )

        if rows_seen == 0:
            raise EmployeeCsvImportError("The CSV file does not contain any employee rows.")
        return result
