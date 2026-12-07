# Human Resource Management Software with Facial Recognition Attendance Tracking

[![Python Version](https://img.shields.io/badge/Python-3.12.5%20verified-blue.svg)](https://www.python.org/)
[![Course Code](https://img.shields.io/badge/Course-IIT3241%20Programming%20with%20Python-emerald.svg)]()
[![Exam Code](https://img.shields.io/badge/Exam-CSPY01-orange.svg)]()
[![Topic](https://img.shields.io/badge/Topic-29%20HRM%20%26%20Facial%20Attendance-purple.svg)]()
[![License](https://img.shields.io/badge/License-Academic%20Final%20Project-lightgrey.svg)]()

> **Final Project Submission Document**  
> **Student Full Name:** Phung Tuan Kiet (Phùng Tuấn Kiệt)  
> **Student ID:** 20232355  
> **Course Name:** Programming with Python  
> **Course Code:** IIT3241 | **Exam Code:** CSPY01  
> **Approved Topic 29:** Development of Human Resource Management Software with Facial Recognition Attendance Tracking  
> **Required Submission Archive Name:** `PhungTuanKiet_20232355_pythonFinal.zip`

---

## 1. Executive Summary & Architectural Overview

The **Human Resource Management & Facial Recognition Attendance System** is a local desktop application built with Python 3.12, Tkinter/ttk, and OpenCV. It brings employee and department records, face enrolment, attendance, and reporting into one workflow.

### Core Architectural Highlights
1. **Local Face Recognition**:
   - Built on OpenCV's **Haar Cascade Classifiers** and the **Local Binary Patterns Histograms (LBPH) Face Recognizer** (`cv2.face.LBPHFaceRecognizer_create`).
   - Runs face detection and LBPH comparison locally without sending face images to a remote recognition service.
   - Recognition results can vary with lighting, camera position, head angle, and the enrolment samples.
2. **Dual-Mode Attendance Tracking**:
   - **Live Webcam Mode**: Shows a camera preview, face-detection feedback, and scan results.
   - **Test with Static Image Mode**: Lets an operator try an image without starting the webcam.
3. **Rigorous Business Shift Rules & Anti-Fraud Security**:
   - Standard shift timing: `08:30` to `17:30` (9 hours on site; 8 effective work hours after the assumed `12:00`–`13:00` lunch break).
   - `15-minute grace period`: Scans up to `08:45` are categorized as `ON_TIME`. Scans after `08:45` are automatically flagged as `LATE`, logging exact late minutes from scheduled start.
   - Live camera processes one attendance attempt per continuous face appearance. The same employee can be scanned again after being out of view for two seconds; a 5-minute attendance cooldown remains in place.
   - `Single-face check`: Rejects frames with no face (`FAILED_NO_FACE`) or multiple faces (`FAILED_MULTIPLE_FACES`). This check does not provide liveness detection or guarantee identity.
4. **Relational Data Integrity**:
   - SQLite3 database (`hrm_attendance.db`) with active Foreign Key enforcement (`PRAGMA foreign_keys = ON;`), unique constraints, and cascade delete safeguards.
5. **Centralized Settings**:
   - Runtime settings are centralized in `config.py`. `.env.example` is documentation only; the application does not load environment files.

---

## 2. Project Directory Structure

```text
HRM_FacialAttendance/
├── main.py                      # Application entry point & environment bootstrapper
├── import.csv                   # Sample employee import file (required filename)
├── config.py                    # Global constants, thresholds, paths, shift rules & UI colors
├── icon.png                     # Application brand icon
├── favicon.png                  # Window, taskbar, and executable icon source
├── requirements.txt             # Minimum Python dependency versions
├── package_project.py           # One-click submission zip packager ([StudentName]_[StudentID]_pythonFinal.zip)
├── seed_data.py                 # Safe database bootstrap using the local face dataset
├── README.md                    # Installation, usage, and academic overview
├── ACADEMIC_REPORT.md           # Academic project report in Markdown
├── .env.example                 # Note that environment files are not loaded
├── data/
│   ├── hrm_attendance.db        # SQLite3 relational database
│   ├── haarcascade_frontalface_default.xml # Bundled official Haar cascade model
│   ├── lbph_model.yml           # Trained OpenCV LBPH recognizer weights
│   ├── label_map.json           # Recognizer label-to-employee-code mapping
│   ├── face_dataset/            # Consented face samples and separate demo references
│   │   ├── EMP001/              # Owner photos retained for model training
│   │   └── DEMO001/reference_portraits/ # Fictional illustration; not used for training
│   ├── synthetic_samples/       # Optional benchmark images; not generated at startup
│   └── exports/                 # Formatted CSV reports with units and summaries
├── database/
│   ├── __init__.py
│   ├── db_manager.py            # SQLite connection lifecycle, context manager & schema migrations
│   └── repositories.py          # DAO pattern for departments, employees, attendance, recognition_logs
├── services/
│   ├── __init__.py
│   ├── employee_csv_import_service.py # Validated employee CSV import and update flow
│   ├── validator.py             # Domain validation (regex, uniqueness, positive rates, dates)
│   ├── face_service.py          # OpenCV Haar cascade detector + LBPH face recognizer
│   ├── attendance_service.py    # Shift logic, punctuality, work hours calculation & cooldown
│   └── export_service.py        # CSV report generator with metadata headers & KPI summaries
├── ui/
│   ├── __init__.py
│   ├── app_window.py            # Main application window, in-app user guide & status clock
│   ├── dashboard_view.py        # KPI cards, shift policy summary & recent activity table
│   ├── employee_view.py         # Employee CRUD, multi-criteria search & confirmation dialogs
│   ├── enrolment_view.py        # Guided frontal/profile capture & model training trigger
│   ├── attendance_view.py       # Live/static attendance, success dialogs & real-time logs
│   └── report_view.py           # Multi-criteria filterable history, error diagnostics & CSV export
└── tests/
    ├── __init__.py
    └── test_suite.py            # Comprehensive unit/integration tests (Normal, Boundary, Error cases)
```

---

## 3. Installation & Setup Guide

### Step 1: Prerequisites
Python 3.12.5 (64-bit) is the runtime verified for this submission; other Python versions have not been verified. Check via terminal:
```bash
python --version
```

### Step 2: Navigate to the Extracted Project
From the extracted project root, enter the source directory:
```bash
cd source_code
```

### Step 3: Install Required Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```
*Minimum package versions declared by `requirements.txt`:*
- `opencv-contrib-python>=4.8.0.76` (includes `cv2.face` and LBPH recognizer)
- `pillow>=10.0.0` (image handling and Tkinter Canvas rendering)
- `numpy>=1.24.0` (matrix operations and OpenCV array bridging)

---

## 4. Bootstrapping the Owner Profile & Face Model

The application creates the project owner's profile only when it is missing and adds example departments and synthetic demo records only when their identifiers are absent. Existing employee and department records are not rewritten. Existing face samples are retained. The demo generator writes new attendance durations using the configured lunch-break rule; already stored rows are not rewritten.

The standard shift is `08:30`–`17:30`, or nine hours on site. The application assumes an unpaid `12:00`–`13:00` lunch break, configurable through `LUNCH_BREAK_START` and `LUNCH_BREAK_END` in `config.py`, yielding eight effective work hours for the standard shift. Only the interval overlapping the break is subtracted. Attendance views and CSV exports derive effective hours from saved timestamps without modifying existing database records.

Run the safe bootstrap manually when you need to retrain the model:

```bash
python seed_data.py
```

This keeps existing employee records intact, adds missing synthetic demo profiles and labeled report examples, generates non-biometric avatar illustrations, and retrains the LBPH model using actual enrollment images stored directly under employee folders. Demo illustrations are stored one directory deeper and are excluded from model training.

---

## 5. Launching the Application

Start the graphical desktop software by running:
```bash
python main.py
```

The system automatically verifies the database and model upon startup and presents the modern executive dashboard.
To retrain the face recognition model as part of startup, run:
```bash
python main.py --retrain-model
```
This option retrains the model before opening the GUI. The standalone `python seed_data.py` command remains available for preparing data without launching the application.

The top bar shows the current local time and date in a dedicated area on the right. The **User guide** and **Dark mode / Light mode** controls sit together on a separate row below the clock, keeping the header clear and preventing the controls from colliding at narrower window sizes.

---

## 6. End-to-End User Guide & Workflow Walkthrough

### Module 1: Executive Dashboard Overview
- View real-time KPI metrics: Total workforce, biometric enrollment rate, today's attendance turnout, and punctuality rate.
- Review current shift policy parameters and recent attendance transactions.
- Use the left navigation menu to open the attendance terminal, face enrolment, employee directory, or reports.

### Module 2: Employee Directory (Full CRUD)
1. **Search & Filter**: Filter employees by keyword (name, code, email, title), department, or active status.
2. **Add New Employee**: Click **"➕ Add New Employee"** to save a profile, or choose **"➕ Add & Enroll Face"** to open face enrolment with the new employee selected immediately after saving.
3. **Import Employees**: Click **"Import CSV (import.csv)"** and select the file named exactly `import.csv`. The template is in the project folder. Use the `Emp Code`, `Full Name`, `Department`, `Position`, `Email`, `Phone`, `Join Date`, `Status`, and `Hourly Rate` columns. An existing employee code updates that profile; invalid rows are reported and skipped. The directory refreshes after import, then the application opens Face Enrolment with an imported employee selected.
4. **Edit Profile**: Select an employee and click **"✏ Edit Selected"** or double-click the row.
5. **Delete Employee**: Click **"🗑 Delete Employee"**. Protected with an explicit confirmation dialog (`askyesno`) warning of cascading record removal.
6. **Reset Face Biometrics**: Clears stored face samples and marks employee as pending enrolment.

### Module 3: Face Biometric Enrolment
1. Select an employee from the dropdown list.
2. Choose an enrolment method:
   - **Method A (Live Webcam)**: Click **"▶ Start Webcam"**, then **"📸 Capture Guided Poses"**. Follow the prompts in order: look straight at the camera, turn slightly left, then turn slightly right. The guide now spans a wider portion of the preview; side-profile boxes are widened before cropping so the stored face keeps useful surrounding detail. Hold each pose until 5 samples are collected; use the named **Next Pose** button when prompted. The progress bar shows the collected count and percentage. Only frames with exactly one face are stored.
   - **Method B (Import Images)**: Click **"📁 Select Portrait Image Files..."** to batch-import images from disk.
3. Click **"⚙ Train / Re-train LBPH Model"** to compile the face samples into the model. Samples are stored under the employee's code in `data/face_dataset/`.

The starter database provides IT-company departments for **IT Operations**, **Software Engineering**, **DevOps & Cloud**, **Quality Assurance**, **Cybersecurity**, **IT Support**, and **Data & Analytics**, plus ten synthetic staff profiles labeled **Demo - ...**. Each has a clearly marked generated illustration (not a photo or face-recognition sample), and the database includes fictional attendance records labeled `[DEMO SAMPLE]` for practicing report filters. The demo profiles cannot be recognized until separately enrolled with real, consented face samples. New employee profiles default to IT Operations; choose another department from the dropdown when appropriate.

### Module 4: Facial Recognition Attendance Terminal
1. Choose terminal mode from the top right:
   - `SMART_AUTO` (Default: Automatically performs Check-In on first scan, and Check-Out on subsequent scan).
   - `CHECK_IN_ONLY` or `CHECK_OUT_ONLY`.
2. **Live Webcam Scanning**: Click **"▶ Start Live Camera"**. As employees approach the camera, their face is framed in green, recognized, and logged.
   - A successful check-in or check-out opens a confirmation message showing the employee, time, and punctuality or working hours. Each continuous face appearance is processed once; step out of view for two seconds before scanning again. Cooldown and unsuccessful scans do not show a success dialog.
3. **Static Image Test Mode (For grading/webcam-free evaluation)**:
   - Click **"🧪 Test with Static Image..."**.
   - Select an image containing an enrolled face.
   - The system compares the scan with enrolled samples, applies punctuality and cooldown rules, and logs the outcome. Any displayed match score is an aid for the operator, not a measured probability.
4. **Repeat-Scan Protection and Daily Records**: The live camera does not repeatedly process the same recognized employee while their face remains in view. It re-arms after two seconds without that face, when the camera is restarted, when the mode changes, or on the next calendar day. The 5-minute attendance cooldown still blocks a second attendance event too soon. Each calendar day uses a separate attendance record; existing history is retained and is not reset or deleted.

### Module 5: Reports & Operational Scan Diagnostics
1. **Tab 1: Attendance History**:
   - Filter attendance by date range, department, punctuality status (`ON_TIME`, `LATE`), or keyword.
   - View summary KPIs: Total records, total hours, on-time count, late minutes, and punctuality %.
   - Click **"📥 Export Filtered to CSV..."** to generate an academic CSV report with units.
2. **Tab 2: Recognition Outcome Diagnostics**:
   - Review diagnostic logs for all recognition attempts (`SUCCESS`, `FAILED_UNKNOWN_FACE`, `FAILED_NO_FACE`, `FAILED_MULTIPLE_FACES`, `COOLDOWN_BLOCKED`).
   - Click **"🚀 Analyze Sample Images"** to record observed outcomes for images you place in `data/synthetic_samples/`.
   - The success share and other summaries describe logged outcomes only. They are not model accuracy, precision, or correctness rates; those require a separate labeled benchmark set.
   - Click **"📥 Export Diagnostic Logs CSV..."** to export operational scan outcomes.

---

## 7. Running the Automated Test Suite

A test suite covering **Normal, Boundary, and Error cases** is provided in `tests/test_suite.py`. Separate document regression tests check the Vietnamese report cover and GitHub reference; presentation-style checks cover the EAUT academic slide design. Test output is environment-dependent; optional face-image tests are skipped when their input images are unavailable. Database, export, and generated demo fixtures use temporary locations, not the project's live data directory.

Run tests via terminal:
```bash
python -m unittest tests.test_suite tests.test_presentation_style tests.test_report_documents
```

### Test Coverage Summary:
- `TestDatabaseAndRelationalIntegrity`: Primary keys, foreign key constraints (`ON DELETE RESTRICT`), unique employee codes.
- `TestDataValidator`: Normal formats, boundary conditions (min 3 chars, max 12 chars, 0 to 10000 rate, valid years 1950-2100), error cases (duplicate codes, invalid emails, negative numbers).
- `TestAttendanceBusinessRules`: Punctuality calculation, 15-minute grace period boundaries (08:45 on-time vs 08:46 late), late minutes arithmetic, effective hours after the configurable lunch break, overlap and boundary cases.
- `TestFaceRecognitionPipeline`: Empty frame handling, blank image rejection (`FAILED_NO_FACE`), multi-face detection rejection (`FAILED_MULTIPLE_FACES`), valid face recognition (`SUCCESS`), stranger rejection (`FAILED_UNKNOWN_FACE`).
- `TestExportService`: CSV formatting, academic metadata headers, column units, and KPI summary footer.
- `TestEmployeeCsvImportService`: Required filename, department mapping, employee insert/update, duplicate email handling, and CSV header validation.

---

## 8. Standalone Executable (.exe) & Submission Packaging

### Option A: Build a single-file Windows application (`build_exe.py`)
To place one standalone executable directly in the project root:
```bash
python build_exe.py
```
The output is `HRM_FacialAttendance.exe` in the same `HRM_FacialAttendance/` folder as `main.py`. It is built in one-file mode, bundles `icon.png` and `favicon.png`, and continues to use the existing project `data/` folder for the database, model, and face images. The favicon supplies the window, taskbar, and executable icon. OpenCV loader configuration files are explicitly bundled to avoid the missing `cv2/config.py` error. Double-click the EXE to launch it.

### Option B: Quick Archive Packaging (`package_project.py`)
To package the project source, assets, tests, and documentation (the script refuses to overwrite an existing ZIP):
```bash
python package_project.py --output PhungTuanKiet_20232355_pythonFinal_candidate.zip
```

---

## 9. 10-Point Assessment Rubric Compliance Matrix

| Criterion | Requirement | Implementation in Project |
| :--- | :--- | :--- |
| **Criterion 1** | Clear English docs, installation, launch guide, and academic report | `README.md` and `ACADEMIC_REPORT.md` document setup, design, business rules, testing, and limitations. |
| **Criterion 2** | Problem statement, objectives, scope, inputs/outputs, module architecture | Documented in `ACADEMIC_REPORT.md` Chapters 1 & 2 with ASCII data flow and architectural diagrams. |
| **Criterion 3** | SQLite3 DB (`hrm_attendance.db`) with keys, constraints, and `seed_data.py` | Normalized relational schema with `PRAGMA foreign_keys = ON;`, persistent face dataset, and a safe owner-profile bootstrapper. |
| **Criterion 4** | Code quality, PEP8, no duplicates, docstrings, `requirements.txt` | Repository pattern, docstrings, and dependency minimums documented in `requirements.txt`. `.env.example` is explicitly not loaded by the application. |
| **Criterion 5** | Responsive modern Tkinter/ttk GUI, status bars, no code editing needed | Modular ttk multi-screen architecture, custom colors, live clock status bar, intuitive controls. |
| **Criteria 6, 7 & 8** | Complete connected workflow: Creation -> Enrolment -> Attendance -> Reports | Seamless flow from employee creation to webcam/image face enrollment, live/static attendance scanning, and reporting. |
| **Criterion 9** | Strict validation (messagebox), confirmation dialogs (`askyesno`), test suite | `DataValidator` error popups, confirmation on deletion/reset, and automated tests (`tests/test_suite.py`). |
| **Criterion 10** | Oral defense readiness, clear input -> processing -> output tracing | Documented defense walkthrough and input-process-output breakdown in Chapter 8 of `ACADEMIC_REPORT.md`. |
