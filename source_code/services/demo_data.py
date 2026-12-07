"""Synthetic, clearly labeled reference data for safe UI demonstrations."""

from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image, ImageDraw, ImageFont

import config
from database.repositories import AttendanceRepository, EmployeeRepository
from services.attendance_service import calculate_work_hours


_SKIN_TONES = ("#F2C9A5", "#D9A47E", "#A96F50", "#E8B995", "#C88D68")
_HAIR_COLORS = ("#30251F", "#47352D", "#1F2937", "#513B2E", "#292524")
_SHIRT_COLORS = ("#2563EB", "#0F766E", "#7C3AED", "#B45309", "#334155")
_BACKGROUNDS = ("#DBEAFE", "#CCFBF1", "#EDE9FE", "#FEF3C7", "#E2E8F0")


def _draw_demo_avatar(index: int, code: str) -> Image.Image:
    """Draw a non-photorealistic fictional avatar, not a biometric face sample."""
    skin = _SKIN_TONES[index % len(_SKIN_TONES)]
    hair = _HAIR_COLORS[(index * 3) % len(_HAIR_COLORS)]
    shirt = _SHIRT_COLORS[(index * 2) % len(_SHIRT_COLORS)]
    background = _BACKGROUNDS[(index * 4) % len(_BACKGROUNDS)]
    image = Image.new("RGB", (320, 380), background)
    draw = ImageDraw.Draw(image)

    draw.ellipse((35, 18, 285, 268), fill="#FFFFFF")
    draw.ellipse((73, 218, 247, 405), fill=shirt)
    draw.rounded_rectangle((137, 188, 183, 270), radius=16, fill=skin)
    draw.ellipse((92, 54, 228, 230), fill=skin)
    draw.ellipse((78, 118, 106, 164), fill=skin)
    draw.ellipse((214, 118, 242, 164), fill=skin)

    draw.pieslice((86, 38, 234, 185), start=180, end=360, fill=hair)
    draw.polygon(
        [(87, 111), (98, 64), (132, 43), (184, 45), (222, 77), (232, 119),
         (209, 98), (187, 111), (157, 91), (125, 111), (101, 100)],
        fill=hair,
    )

    eye_y = 132
    draw.line((117, eye_y - 8, 139, eye_y - 7), fill="#4B342A", width=4)
    draw.line((181, eye_y - 7, 203, eye_y - 8), fill="#4B342A", width=4)
    draw.ellipse((122, eye_y, 136, eye_y + 9), fill="#1F2937")
    draw.ellipse((184, eye_y, 198, eye_y + 9), fill="#1F2937")
    draw.line((160, 143, 153, 170, 164, 174), fill="#A66C52", width=3)
    draw.arc((132, 169, 189, 210), start=15, end=165, fill="#7C3F38", width=4)

    label = f"SYNTHETIC DEMO  |  {code}"
    draw.rectangle((0, 340, 320, 380), fill="#0F172A")
    draw.text((16, 352), label, fill="#FFFFFF", font=ImageFont.load_default())
    return image


def ensure_demo_face_references(
    face_dataset_dir: Path = config.FACE_DATASET_DIR,
    profiles: Sequence[tuple[str, str, str, str, str, str, str]] = config.DEMO_EMPLOYEES,
) -> int:
    """Create missing fictional avatar references in a nested, non-training folder."""
    created = 0
    for index, profile in enumerate(profiles):
        emp_code = profile[0].upper()
        reference_dir = face_dataset_dir / emp_code / "reference_portraits"
        reference_dir.mkdir(parents=True, exist_ok=True)

        image_path = reference_dir / "synthetic_avatar.png"
        if not image_path.exists():
            _draw_demo_avatar(index, emp_code).save(image_path, format="PNG")
            created += 1

        readme_path = reference_dir / "README.txt"
        if not readme_path.exists():
            readme_path.write_text(
                "Synthetic fictional avatar for UI/reference demonstrations only.\n"
                "This illustration is not a photograph or biometric enrollment sample.\n"
                "It is stored below reference_portraits so LBPH training does not load it.\n",
                encoding="utf-8",
            )
    return created


def ensure_demo_attendance(
    attendance_repo: AttendanceRepository,
    employee_repo: EmployeeRepository,
    today: Optional[date] = None,
    workdays: int = 10,
) -> int:
    """Add idempotent, explicitly labeled demo attendance for recent weekdays."""
    if workdays < 1:
        raise ValueError("workdays must be at least one.")

    current_day = today or date.today()
    demo_employees = [
        employee
        for employee in employee_repo.get_all()
        if employee["emp_code"].startswith("DEMO")
    ]
    days: list[date] = []
    candidate = current_day - timedelta(days=1)
    while len(days) < workdays:
        if candidate.weekday() < 5:
            days.append(candidate)
        candidate -= timedelta(days=1)

    inserted = 0
    for employee_index, employee in enumerate(demo_employees):
        for day_index, attendance_day in enumerate(days):
            if (employee_index + day_index) % 9 == 0:
                continue
            date_str = attendance_day.isoformat()
            if attendance_repo.get_today_record(employee["id"], date_str):
                continue

            arrival_offset = (employee_index * 7 + day_index * 3) % 61
            check_in = datetime.combine(attendance_day, time(8, 10)) + timedelta(
                minutes=arrival_offset
            )
            shift_start = datetime.combine(attendance_day, time(8, 30))
            grace_cutoff = shift_start + timedelta(minutes=config.GRACE_PERIOD_MINUTES)
            status = "ON_TIME" if check_in <= grace_cutoff else "LATE"
            late_minutes = (
                max(0, int((check_in - shift_start).total_seconds() // 60))
                if status == "LATE"
                else 0
            )

            departure_offset = (employee_index * 11 + day_index * 13) % 76
            check_out = datetime.combine(attendance_day, time(17, 0)) + timedelta(
                minutes=departure_offset
            )
            work_hours = calculate_work_hours(check_in, check_out)
            confidence = float(89 + ((employee_index * 3 + day_index * 2) % 11))
            note = "[DEMO SAMPLE] Simulated attendance; not a real event."

            record_id = attendance_repo.insert_check_in(
                employee_id=employee["id"],
                date_str=date_str,
                time_str=check_in.strftime("%Y-%m-%d %H:%M:%S"),
                status=status,
                late_minutes=late_minutes,
                confidence=confidence,
                notes=note,
            )
            attendance_repo.update_check_out(
                record_id=record_id,
                time_str=check_out.strftime("%Y-%m-%d %H:%M:%S"),
                status=status,
                work_hours=work_hours,
                confidence=confidence,
                notes="[DEMO SAMPLE] Simulated check-out; not a real event.",
            )
            inserted += 1
    return inserted
