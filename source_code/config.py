"""
Application Configuration Module
--------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

This module centralizes all path definitions with dual-path resolution (frozen .exe & script),
business shift parameters, computer vision thresholds, and corporate UI styling.
"""

import sys
from pathlib import Path

# ==============================================================================
# 1. DUAL-PATH RESOLUTION (FROZEN .EXE VS SOURCE SCRIPT)
# ==============================================================================
# Criterion 3b: When packaged as .exe via PyInstaller, persistent data must reside
# in the directory containing the executable so records persist across restarts.
if getattr(sys, "frozen", False):
    # Running in a PyInstaller bundle (.exe mode)
    APP_DIR = Path(sys.executable).resolve().parent
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))
else:
    # Running in normal Python script mode
    APP_DIR = Path(__file__).resolve().parent
    BUNDLE_DIR = APP_DIR

APP_ICON_PATH = BUNDLE_DIR / "icon.png"
APP_FAVICON_PATH = BUNDLE_DIR / "favicon.png"

# Persistent Read/Write Storage (Always located next to the executable/project)
DATA_DIR = APP_DIR / "data"
DB_PATH = DATA_DIR / "hrm_attendance.db"
FACE_DATASET_DIR = DATA_DIR / "face_dataset"
SYNTHETIC_DIR = DATA_DIR / "synthetic_samples"
EXPORTS_DIR = DATA_DIR / "exports"
MODEL_PATH = DATA_DIR / "lbph_model.yml"
LEGACY_MODEL_PATH = DATA_DIR / "face_model.xml"
LABEL_MAP_PATH = DATA_DIR / "label_map.json"

# Ensure persistent runtime directories exist
for directory in [DATA_DIR, FACE_DATASET_DIR, SYNTHETIC_DIR, EXPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def resolve_haar_cascade_path() -> Path:
    """
    Locate haarcascade_frontalface_default.xml across PyInstaller MEIPASS bundle,
    local data directory, and cv2 data package fallbacks.
    """
    candidates = [
        BUNDLE_DIR / "data" / "haarcascade_frontalface_default.xml",
        DATA_DIR / "haarcascade_frontalface_default.xml",
        BUNDLE_DIR / "haarcascade_frontalface_default.xml",
        APP_DIR / "haarcascade_frontalface_default.xml",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    # Fallback to OpenCV built-in directory
    try:
        import cv2
        builtin = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        if builtin.exists():
            return builtin
    except Exception:
        pass

    # Default fallback path
    return DATA_DIR / "haarcascade_frontalface_default.xml"


HAAR_CASCADE_PATH = resolve_haar_cascade_path()


def resolve_haar_profile_cascade_path() -> Path:
    """
    Locate haarcascade_profileface.xml for side-view face detection.
    Searched in the same set of directories as the frontal cascade.
    """
    filename = "haarcascade_profileface.xml"
    candidates = [
        BUNDLE_DIR / "data" / filename,
        DATA_DIR / filename,
        BUNDLE_DIR / filename,
        APP_DIR / filename,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    # Fallback to OpenCV built-in directory
    try:
        import cv2
        builtin = Path(cv2.data.haarcascades) / filename
        if builtin.exists():
            return builtin
    except Exception:
        pass

    # Default fallback path (may not exist yet)
    return DATA_DIR / filename


HAAR_PROFILE_CASCADE_PATH = resolve_haar_profile_cascade_path()


# ==============================================================================
# 2. STUDENT & ACADEMIC METADATA
# ==============================================================================
STUDENT_NAME = "Phung Tuan Kiet"
STUDENT_NAME_VN = "Phùng Tuấn Kiệt"
STUDENT_ID = "20232355"
COURSE_NAME = "Programming with Python (IIT3241)"
EXAM_CODE = "CSPY01"
PROJECT_TOPIC = "Topic 29: Development of HRM Software with Facial Recognition Attendance Tracking"
SUBMISSION_ARCHIVE = "PhungTuanKiet_20232355_pythonFinal.zip"

APP_TITLE = f"HRM Facial Attendance System | Developed by {STUDENT_NAME} (ID: {STUDENT_ID})"
APP_SHORT_TITLE = "HRM & FaceAttendance"
APP_VERSION = "1.0.0"


# ==============================================================================
# 3. FACIAL RECOGNITION CONFIGURATION (OpenCV Haar + LBPH)
# ==============================================================================
# LBPH recognizer distance threshold:
# In LBPH, lower distance indicates higher similarity. 
# Typical matched distances range from 0 to 45.
# Distances above 65.0 are classified as UNRECOGNIZED / UNKNOWN.
FACE_DISTANCE_THRESHOLD = 65.0

# Normalization parameters
FACE_TARGET_SIZE = (200, 200)   # Width, Height for grayscale face alignment
FACE_MIN_SIZE = (60, 60)        # Minimum face bounding box size

# Distance ceiling for the operator-facing percentage match score (not a probability).
# Formula: Match score% = max(0.0, min(100.0, (1.0 - (distance / DISTANCE_CEILING)) * 100.0))
DISTANCE_CEILING = 120.0

# Guided webcam enrolment starts face-forward, then captures each side with a
# pause between poses for the user to reposition.
ENROLMENT_POSES = (
    "Look straight at the camera",
    "Turn your head slightly left",
    "Turn your head slightly right",
)
ENROLMENT_SAMPLES_PER_POSE = 5
ENROLMENT_CAPTURE_INTERVAL_MS = 400
ENROLMENT_SAMPLE_COUNT = len(ENROLMENT_POSES) * ENROLMENT_SAMPLES_PER_POSE

# Timeout (seconds) before a pose is auto-skipped when no face can be captured.
# Prevents the capture sequence from getting stuck on profile/angled poses that
# the frontal Haar Cascade cannot detect reliably.
ENROLMENT_POSE_TIMEOUT_SECONDS = 15

# Indexes of ENROLMENT_POSES that involve a turned/angled head (0-based).
# These poses use relaxed detection (profile cascade fallback, looser guide).
ENROLMENT_ANGLED_POSE_INDEXES = (1, 2)

# Example departments for an IT operations company.
DEFAULT_DEPARTMENTS = (
    ("OPS", "IT Operations", "Head Office"),
    ("ENG", "Software Engineering", "Engineering"),
    ("DEVOPS", "DevOps & Cloud", "Infrastructure"),
    ("QA", "Quality Assurance", "Engineering"),
    ("SEC", "Cybersecurity", "Security"),
    ("SUP", "IT Support", "Service Desk"),
    ("DATA", "Data & Analytics", "Data"),
)

# Clearly synthetic HR profiles for UI demonstrations. These records have no
# associated face images and are not enrolled in the recognition model.
DEMO_EMPLOYEES = (
    ("DEMO001", "Sample Employee 01", "OPS", "IT Support Specialist", "demo.employee01@example.com", "0000000001", "2024-01-15"),
    ("DEMO002", "Sample Employee 02", "ENG", "Software Engineer", "demo.employee02@example.com", "0000000002", "2024-02-01"),
    ("DEMO003", "Sample Employee 03", "DEVOPS", "Cloud Engineer", "demo.employee03@example.com", "0000000003", "2024-03-11"),
    ("DEMO004", "Sample Employee 04", "QA", "QA Analyst", "demo.employee04@example.com", "0000000004", "2024-04-08"),
    ("DEMO005", "Sample Employee 05", "SEC", "Security Analyst", "demo.employee05@example.com", "0000000005", "2024-05-20"),
    ("DEMO006", "Sample Employee 06", "SUP", "Help Desk Technician", "demo.employee06@example.com", "0000000006", "2024-06-03"),
    ("DEMO007", "Sample Employee 07", "DATA", "Data Analyst", "demo.employee07@example.com", "0000000007", "2024-07-17"),
    ("DEMO008", "Sample Employee 08", "ENG", "Frontend Developer", "demo.employee08@example.com", "0000000008", "2024-08-05"),
    ("DEMO009", "Sample Employee 09", "DEVOPS", "Site Reliability Engineer", "demo.employee09@example.com", "0000000009", "2024-09-23"),
    ("DEMO010", "Sample Employee 10", "OPS", "Systems Administrator", "demo.employee10@example.com", "0000000010", "2024-10-14"),
)

# Camera index
DEFAULT_CAMERA_INDEX = 0
CAMERA_FRAME_WIDTH = 640
CAMERA_FRAME_HEIGHT = 480


# ==============================================================================
# 4. ATTENDANCE & SHIFT BUSINESS RULES
# ==============================================================================
# Standard Working Shift Schedule
STANDARD_SHIFT_START = "08:30"   # HH:MM (24-hour format)
STANDARD_SHIFT_END = "17:30"     # HH:MM (24-hour format)
GRACE_PERIOD_MINUTES = 15        # Check-in up to 08:45 is considered ON_TIME
STANDARD_WORK_HOURS_PER_DAY = 8.0
# Assumed unpaid lunch break; adjust these values to match the confirmed policy.
LUNCH_BREAK_START = "12:00"      # HH:MM (24-hour format)
LUNCH_BREAK_END = "13:00"        # HH:MM (24-hour format)
HALF_DAY_THRESHOLD_HOURS = STANDARD_WORK_HOURS_PER_DAY / 2

# Duplicate check-in prevention cooldown (in minutes)
# Prevents consecutive scans within this time window for the same employee
ATTENDANCE_COOLDOWN_MINUTES = 5


# ==============================================================================
# 5. UI THEME & STYLING CONSTANTS (Modern Corporate Theme)
# ==============================================================================
THEME_FONT_FAMILY = "Segoe UI"
FONT_TITLE = (THEME_FONT_FAMILY, 14, "bold")
FONT_SUBTITLE = (THEME_FONT_FAMILY, 12, "bold")
FONT_HEADING = (THEME_FONT_FAMILY, 11, "bold")
FONT_BODY = (THEME_FONT_FAMILY, 10, "normal")
FONT_BODY_BOLD = (THEME_FONT_FAMILY, 10, "bold")
FONT_SMALL = (THEME_FONT_FAMILY, 9, "normal")
FONT_MONO = ("Consolas", 9, "normal")

# Modern Corporate Palette
COLOR_PRIMARY = "#1E3A8A"         # Corporate Deep Navy
COLOR_PRIMARY_DARK = "#172554"    # Darker Navy for sidebar/header
COLOR_SECONDARY = "#0D9488"       # Teal
COLOR_ACCENT = "#2563EB"          # Vibrant Blue
COLOR_BG = "#F8FAFC"              # Light Slate Background
COLOR_SURFACE = "#FFFFFF"         # Pure White for cards & forms
COLOR_SURFACE_ALT = "#E8EEF5"     # Secondary surface for controls and clock
COLOR_TEXT = "#0F172A"            # Dark Slate Text
COLOR_TEXT_MUTED = "#64748B"      # Medium Slate Muted Text
COLOR_BORDER = "#CBD5E1"          # Slate Border
COLOR_HOVER = "#E2E8F0"           # Light Gray Hover

# Status Indicator Colors
COLOR_SUCCESS = "#16A34A"         # Emerald Green
COLOR_WARNING = "#D97706"         # Amber
COLOR_DANGER = "#DC2626"          # Crimson Red
COLOR_INFO = "#0284C7"            # Sky Blue

UI_THEMES = {
    "light": {
        "bg": "#F3F6F5",
        "surface": "#FFFFFF",
        "surface_alt": "#E7EFED",
        "text": "#142A32",
        "muted": "#607780",
        "border": "#CFDBD9",
        "hover": "#DFEAE7",
        "primary": "#174A5B",
        "primary_dark": "#103846",
        "secondary": "#0F817A",
        "accent": "#347AA6",
        "accent_soft": "#D9F0EB",
        "success": "#278266",
        "warning": "#A9601C",
        "danger": "#B94343",
        "info": "#3975A7",
        "button_text": "#FFFFFF",
    },
    "dark": {
        "bg": "#101D24",
        "surface": "#192A32",
        "surface_alt": "#20343D",
        "text": "#E8F0F1",
        "muted": "#A2B5BB",
        "border": "#30444C",
        "hover": "#2B414A",
        "primary": "#6BB8C5",
        "primary_dark": "#D9E7EA",
        "secondary": "#55C4B3",
        "accent": "#6FADE0",
        "accent_soft": "#21413F",
        "success": "#57C995",
        "warning": "#E7AA58",
        "danger": "#EF7777",
        "info": "#70B7E8",
        "button_text": "#10272C",
    },
}
