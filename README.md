# Human Resource Management Software with Facial Recognition Attendance Tracking

[![Python Version](https://img.shields.io/badge/Python-3.12.5%20verified-blue.svg)](https://www.python.org/)
[![Course Code](https://img.shields.io/badge/Course-IIT3241%20Programming%20with%20Python-emerald.svg)]()
[![Exam Code](https://img.shields.io/badge/Exam-CSPY01-orange.svg)]()
[![Topic](https://img.shields.io/badge/Topic-29%20HRM%20%26%20Facial%20Attendance-purple.svg)]()

> **Final Project Submission Package**  
> **Student Name:** Phung Tuan Kiet (Phùng Tuấn Kiệt)  
> **Student ID:** 20232355  
> **Course Name:** Programming with Python (IIT3241)  
> **Exam Code:** CSPY01  
> **Approved Topic 29:** Development of Human Resource Management Software with Facial Recognition Attendance Tracking  
> **Submission Archive Name:** `PhungTuanKiet_20232355_pythonFinal.zip`  

---

## 1. Project Directory Structure

```text
PhungTuanKiet_20232355_pythonFinal/
├── README.md                                # Submission overview & quick start guide
├── report/                                  # Examination deliverables (Reports & Slides)
│   ├── PhungTuanKiet_20232355_Report.docx   # Word academic report
│   └── PhungTuanKiet_20232355_Presentation.pptx # Oral defense & demonstration slides
└── source_code/                             # Complete application implementation
    ├── HRM_FacialAttendance.exe             # Standalone Windows executable (No Python required)
    ├── main.py                              # Application main entry point
    ├── config.py                            # Application configuration & shift rules
    ├── requirements.txt                     # Python dependencies
    ├── README.md                            # Detailed technical documentation
    ├── ACADEMIC_REPORT.md                   # Full academic report in markdown
    ├── package_project.py                   # Automated packaging script
    ├── build_exe.py                         # PyInstaller build automation script
    ├── seed_data.py                         # Safe database bootstrap
    ├── import.csv                           # Sample employee CSV import file
    ├── icon.png / favicon.png               # Application icons
    ├── data/                                # Relational database, Haar models, LBPH weights
    │   ├── hrm_attendance.db                # SQLite3 database (3NF, foreign keys ON)
    │   ├── haarcascade_frontalface_default.xml # Frontal face Haar cascade
    │   ├── haarcascade_profileface.xml      # Profile face Haar cascade (side-view)
    │   ├── lbph_model.yml                   # Trained LBPH face recognizer model
    │   ├── label_map.json                   # Face recognizer label mappings
    │   ├── face_dataset/                    # Biometric face reference images
    │   └── exports/                         # Generated CSV attendance reports
    ├── database/                            # Database connection & DAO repositories
    ├── services/                            # Business logic (Face, Attendance, Validator, Export)
    ├── ui/                                  # Tkinter graphical user interface views
    ├── tests/                               # Comprehensive automated test suite
    │   └── test_suite.py                    # Automated behavior and boundary tests
    └── docs/                                # Visual assets, screenshots & templates
```

---

## 2. Quick Execution Instructions for Examiner

### Method A: Run Standalone Windows Executable (Recommended - Instant Launch)
No Python installation or dependencies needed.
1. Navigate to the `source_code/` directory.
2. Double-click **`HRM_FacialAttendance.exe`**.
3. The software launches immediately with pre-trained biometric models and demo data.

### Method B: Run from Python Source Code
Python 3.12.5 (64-bit) is the runtime verified for this submission; other Python versions have not been verified.
```bash
cd source_code
pip install -r requirements.txt
python main.py
```
The live camera processes one attendance attempt per continuous face appearance. Step out of view for two seconds before scanning again. A new date starts a new attendance record; existing history is retained.

### Method C: Run the Automated Unit Test Suite
To run the unit and integration tests (Normal, Boundary, Error cases) and the presentation-style regression checks:
```bash
cd source_code
python -m unittest tests.test_suite tests.test_presentation_style tests.test_report_documents
```

---

## 3. Submission Checklist vs Examination Criteria

| Criterion | Deliverable / Evidence | Location |
| :--- | :--- | :--- |
| **Criterion 1 & 2** | Word report covering design, architecture, testing, and project limitations | `report/PhungTuanKiet_20232355_Report.docx` |
| **Criterion 3 & 4** | 3NF Database, Clean Source Code, Setup Guide | `source_code/data/`, `source_code/database/`, `README.md` |
| **Criterion 5, 6, 7** | Interactive GUI, Core HRM & Biometrics, Shift Rules | `source_code/ui/`, `source_code/services/` |
| **Criterion 8 & 9** | Multi-criteria Retrieval, CSV Export, Automated Tests | `source_code/tests/test_suite.py`, `source_code/services/` |
| **Criterion 10** | Presentation Slides & Oral Defense Material | `report/PhungTuanKiet_20232355_Presentation.pptx` |
| **Executable** | Standalone Executable for Instant Evaluation | `source_code/HRM_FacialAttendance.exe` |
