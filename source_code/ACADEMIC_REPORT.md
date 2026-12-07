# UNIVERSITY FINAL PROJECT ACADEMIC REPORT
## COURSE CODE: IIT3241 — PROGRAMMING WITH PYTHON
### EXAM CODE: CSPY01

---

# DEVELOPMENT OF HUMAN RESOURCE MANAGEMENT SOFTWARE WITH FACIAL RECOGNITION ATTENDANCE TRACKING
### Topic Approved: Topic 29

**Author / Candidate:** Phung Tuan Kiet (Phùng Tuấn Kiệt)  
**Student ID:** 20232355  
**Academic Program:** Bachelor of Science in Information Technology / Computer Science  
**Course Code:** IIT3241 — Programming with Python  
**Exam Code:** CSPY01  
**Instructor:** Nguyễn Viết Hùng  
**Academic Term:** Final Project Examination 2026  
**Packaging Archive:** `PhungTuanKiet_20232355_pythonFinal.zip`

---

## TABLE OF CONTENTS
1. **Chapter 1: Introduction & Problem Definition**
   - 1.1 Context and Problem Statement
   - 1.2 Project Objectives
   - 1.3 Scope Boundaries and Constraints
   - 1.4 Target Users and Operational Stakeholders
2. **Chapter 2: System Architecture & High-Level Design**
   - 2.1 Modular Architectural Design
   - 2.2 System Data Flow Diagrams (Context & Functional Level)
   - 2.3 Technology Stack & Justification
3. **Chapter 3: Database & Relational Data Modeling**
   - 3.1 Entity-Relationship (ER) Architecture
   - 3.2 Relational Schema Specifications & Field Types
   - 3.3 Foreign Key Integrity Constraints & Cascade Policies
   - 3.4 Automated Seeding & Persistence Lifecycle
4. **Chapter 4: Computer Vision & Biometric Recognition Engine**
   - 4.1 Face Detection in the Camera Preview
   - 4.2 How the System Compares Faces
   - 4.3 Preparing the Face for Comparison
   - 4.4 Matching Decisions and Confidence Display
   - 4.5 One-Person Scans and Recognition Logs
5. **Chapter 5: Attendance Business Logic & Shift Rules**
   - 5.1 Shift Scheduling & Grace Period Model
   - 5.2 Attendance Modes and Work Time
   - 5.3 Preventing Accidental Repeat Scans
6. **Chapter 6: Input Validation, Error Handling & System Diagnostics**
   - 6.1 Employee Data Checks
   - 6.2 Confirming Administrative Changes
   - 6.3 Scan History
   - 6.4 Interpreting Diagnostic Summaries
7. **Chapter 7: Verification, Testing & Experimental Evaluation**
   - 7.1 Testing Methodology & Test Suite Design
   - 7.2 Unit & Integration Test Case Execution (Normal, Boundary, Error)
   - 7.3 Owner Face Dataset & Benchmark Status
8. **Chapter 8: Operator Guide & Oral Examination Defense Walkthrough**
   - 8.1 System Installation & Operating Instructions
   - 8.2 End-to-End Workflow Demonstration (Input -> Process -> Output)
   - 8.3 Oral Examination Defense Guide & Examiner Q&A Defense
9. **Chapter 9: Conclusion & Future Enhancements**
   - 9.1 Summary of Project Contributions
   - 9.2 Limitations of Classical Computer Vision
   - 9.3 Roadmap for Future Extensions
10. **References**

---

# CHAPTER 1: INTRODUCTION & PROBLEM DEFINITION

## 1.1 Context and Problem Statement
Human resources staff need a reliable way to keep employee details and daily attendance records together. This project explores that workflow in a desktop application: an administrator maintains employee profiles, enrolls face samples, and uses a camera terminal to record arrivals and departures. Attendance history can then be reviewed or exported for follow-up.

Face recognition makes the check-in process contact-free, but it does not remove the need for review. Camera conditions and enrolment quality can affect a match, so the application also records rejected attempts and gives the operator a clear result instead of silently creating an attendance entry.

## 1.2 Project Objectives
The objective of this final project is to build and test a Python desktop application that combines employee administration with face-based attendance.

Specifically, the project aims to:
- Develop a normalized SQLite3 relational database maintaining referential integrity across departments, employees, daily attendance sessions, and biometric audit logs.
- Use OpenCV face detection and LBPH comparison to support local face enrolment and attendance checks.
- Deliver dual attendance capturing interfaces: a real-time embedded webcam video stream and a static image benchmark tester for reproducible evaluation on hardware without physical cameras.
- Enforce shift policies: a scheduled `08:30` start time, a `15-minute grace period`, minute-level late tracking, effective work-hour computation, one live attendance attempt per continuous face appearance, and a `5-minute attendance cooldown`.
- Keep a history of recognition outcomes and provide a place to run image-based checks when suitable benchmark images are available.
- Deliver an intuitive graphical user interface (Tkinter/ttk) adhering to modern user experience standards with zero required manual source code modifications by the operator.

## 1.3 Scope Boundaries and Constraints
- **Target OS Environment**: The application is developed in Python with Tkinter; the current packaged executable targets Windows.
- **Computer Vision Paradigm**: OpenCV Haar Cascades and LBPH run locally without requiring a GPU. Their recognition results still depend on the camera, lighting, pose, and enrolled samples.
- **Biometric Security Boundary**: Single-face verification constraint enforced at software level. Frame inputs containing 0 faces or >1 face are immediately rejected with descriptive audit logs.
- **Relational Boundary**: SQLite3 embedded relational engine with active Foreign Key enforcement (`PRAGMA foreign_keys = ON;`).

## 1.4 Target Users and Operational Stakeholders
1. **HR Managers & Administrators**: Need centralized CRUD control over departments, employee wage rates, contract status, and biometric enrollment.
2. **Company Employees**: Need a clear, contact-free way to check in and out and to see whether a scan was recorded.
3. **Academic Examiners & Course Instructors**: Require transparent source code architecture, test reproducibility without hardware dependencies (via static image mode and automated test suites), and documented input-to-output data pipelines.

---

# CHAPTER 2: SYSTEM ARCHITECTURE & HIGH-LEVEL DESIGN

## 2.1 Modular Architectural Design
The software adheres to a three-tier layered architecture separating Presentation (GUI), Business Services (Logic & CV), and Data Access (DAO Repositories):

```
+-------------------------------------------------------------------------+
|                          PRESENTATION LAYER                             |
|  [DashboardView]  [EmployeeView]  [EnrolmentView]  [AttendanceView]     |
|                             [ReportView]                                |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         APPLICATION SERVICES LAYER                      |
|  [DataValidator]     [FaceService]    [AttendanceService] [ExportService]|
|  (Regex / Rules)   (Haar / LBPH)     (Shift / Cooldown)   (CSV / Metrics)|
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                        DATA ACCESS LAYER (DAO)                          |
| [DatabaseManager]  [DepartmentRepo]  [EmployeeRepo]  [AttendanceRepo]   |
|                            [RecognitionLogRepo]                         |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         STORAGE ENGINE (SQLite3)                        |
|  data/hrm_attendance.db | data/lbph_model.yml | data/face_dataset/      |
+-------------------------------------------------------------------------+
```

## 2.2 System Data Flow Diagrams

### Data Flow Diagram (Level 0 - Context Diagram)
```
  [Employee / Operator]
       |             ^
       | Inputs      | Visual Feedback / Reports
       v             |
+-------------------------------------------------------------+
|    HRM SOFTWARE WITH FACIAL RECOGNITION ATTENDANCE (TOPIC 29) |
+-------------------------------------------------------------+
       |             ^
       | Queries     | Result Sets
       v             |
  [SQLite3 Database & Local File System Datasets]
```

### Data Flow Diagram (Level 1 - Core Processing Pipeline)
```
[Webcam Stream / Static Image] 
              |
              v
     [Haar Face Detector]
              |
      +-------+-------+
      |               |
(0 or >1 Faces)   (1 Face Detected)
      |               |
      v               v
 [Audit Log:       [Prepare the face image for comparison]
  FAILED_NO_FACE      |
  or MULTIPLE]        v
                 [LBPH Feature Extraction & Distance Calculation]
                      |
              +-------+-------+
              |               |
       (Dist > 65.0)    (Dist <= 65.0)
              |               |
              v               v
        [Audit Log:      [Lookup Employee in Database]
         UNKNOWN_FACE]        |
                              v
                        [Evaluate 5-Min Cooldown]
                              |
                      +-------+-------+
                      |               |
                 (Within 5m)     (Elapsed > 5m)
                      |               |
                      v               v
                [Audit Log:      [Evaluate Shift Schedule (08:30 + 15m)]
                 COOLDOWN]            |
                                      +--> Insert Check-In (ON_TIME / LATE)
                                      +--> Or Update Check-Out (Work Hours)
```

## 2.3 Technology Stack & Justification

| Layer / Component | Technology Selected | Engineering Justification |
| :--- | :--- | :--- |
| **Language** | Python 3.12 | Modern object-oriented syntax, robust standard library, type annotations, high developer productivity. |
| **GUI Framework** | Tkinter / ttk (`ttk.Style`) | Native, zero external GUI runtime prerequisites, responsive desktop event loop, clean desktop integration. |
| **Computer Vision** | OpenCV (`opencv-contrib-python`) | Provides `cv2.face.LBPHFaceRecognizer_create` and Haar Cascades. Eliminates C++ CMake/dlib build issues on Windows. |
| **Image Processing** | Pillow (PIL) | Safe bridge between OpenCV NumPy BGR matrices and Tkinter Canvas PhotoImage display buffers. |
| **Database** | SQLite3 (`sqlite3`) | Serverless, relational, ACID-compliant, zero configuration, Foreign Key constraints supported out of the box. |
| **Numerical Engine** | NumPy | High-performance array reshaping, matrix cropping, and vectorized math. |

---

# CHAPTER 3: DATABASE & RELATIONAL DATA MODELING

## 3.1 Entity-Relationship (ER) Architecture
The relational database schema is structured into four normalized tables maintaining strict referential integrity:

```text
+---------------------+           +------------------------+
|     DEPARTMENTS     | 1       * |       EMPLOYEES        |
+---------------------+-----------+------------------------+
| id (PK)             |           | id (PK)                |
| dept_code (UNIQUE)  |           | emp_code (UNIQUE)      |
| dept_name           |           | full_name              |
| location            |           | department_id (FK)     |
| budget              |           | position               |
| created_at          |           | email (UNIQUE)         |
+---------------------+           | phone                  |
                                  | join_date              |
                                  | status                 |
                                  | hourly_rate            |
                                  | face_enrolled          |
                                  | created_at             |
                                  | updated_at             |
                                  +------------------------+
                                       | 1            | 1
                                       |              |
                                       | *            | *
                        +----------------------+ +-------------------------+
                        |      ATTENDANCE      | |    RECOGNITION_LOGS     |
                        +----------------------+ +-------------------------+
                        | id (PK)              | | id (PK)                 |
                        | employee_id (FK)     | | timestamp               |
                        | attendance_date      | | attempt_mode            |
                        | check_in_time        | | employee_id (FK NULL)   |
                        | check_out_time       | | confidence_score        |
                        | status               | | distance                |
                        | work_hours           | | status                  |
                        | late_minutes         | | failure_reason          |
                        | check_in_confidence  | | snapshot_path           |
                        | check_out_confidence | +-------------------------+
                        | notes                |
                        | created_at           |
                        +----------------------+
                        * UNIQUE(employee_id, attendance_date)
```

## 3.2 Relational Schema Specifications & Field Types

### 1. Table: `departments`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT.
- `dept_code`: TEXT UNIQUE NOT NULL (e.g., `OPS`, `ENG`, `DEVOPS`, `QA`, `SEC`, `SUP`, `DATA`).
- `dept_name`: TEXT NOT NULL (Full corporate title).
- `location`: TEXT DEFAULT `'Main Campus'`.
- `budget`: REAL DEFAULT 0.0 CHECK(budget >= 0).
- `created_at`: TEXT DEFAULT (datetime('now', 'localtime')).

### 2. Table: `employees`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT.
- `emp_code`: TEXT UNIQUE NOT NULL (e.g., `EMP001`).
- `full_name`: TEXT NOT NULL.
- `department_id`: INTEGER NOT NULL REFERENCES `departments(id)` ON DELETE RESTRICT.
- `position`: TEXT NOT NULL.
- `email`: TEXT UNIQUE NOT NULL.
- `phone`: TEXT NOT NULL.
- `join_date`: TEXT NOT NULL (ISO 8601 YYYY-MM-DD).
- `status`: TEXT NOT NULL DEFAULT `'Active'` CHECK(status IN ('Active', 'Inactive')).
- `hourly_rate`: REAL NOT NULL DEFAULT 0.0 CHECK(hourly_rate >= 0).
- `face_enrolled`: INTEGER NOT NULL DEFAULT 0.
- `created_at`: TEXT DEFAULT (datetime('now', 'localtime')).
- `updated_at`: TEXT DEFAULT (datetime('now', 'localtime')).

### 3. Table: `attendance`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT.
- `employee_id`: INTEGER NOT NULL REFERENCES `employees(id)` ON DELETE CASCADE.
- `attendance_date`: TEXT NOT NULL (YYYY-MM-DD).
- `check_in_time`: TEXT (YYYY-MM-DD HH:MM:SS).
- `check_out_time`: TEXT (YYYY-MM-DD HH:MM:SS).
- `status`: TEXT NOT NULL CHECK(status IN ('ON_TIME', 'LATE', 'EARLY_DEPARTURE', 'HALF_DAY', 'INCOMPLETE')).
- `work_hours`: REAL DEFAULT 0.0.
- `late_minutes`: INTEGER DEFAULT 0.
- `check_in_confidence`: REAL.
- `check_out_confidence`: REAL.
- `notes`: TEXT.
- `created_at`: TEXT DEFAULT (datetime('now', 'localtime')).
- **Constraint**: `UNIQUE(employee_id, attendance_date)` ensures each employee possesses at most one attendance record per calendar date.

### 4. Table: `recognition_logs`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT.
- `timestamp`: TEXT DEFAULT (datetime('now', 'localtime')).
- `attempt_mode`: TEXT NOT NULL CHECK(attempt_mode IN ('LIVE_CAM', 'STATIC_IMAGE')).
- `employee_id`: INTEGER REFERENCES `employees(id)` ON DELETE SET NULL.
- `confidence_score`: REAL.
- `distance`: REAL.
- `status`: TEXT NOT NULL CHECK(status IN ('SUCCESS', 'FAILED_UNKNOWN_FACE', 'FAILED_NO_FACE', 'FAILED_MULTIPLE_FACES', 'FAILED_POOR_QUALITY', 'COOLDOWN_BLOCKED')).
- `failure_reason`: TEXT.
- `snapshot_path`: TEXT.

## 3.3 Foreign Key Integrity Constraints & Cascade Policies
- **Foreign Key Activation**: In SQLite, foreign keys are disabled by default. The system explicitly activates enforcement on every connection instantiation via `PRAGMA foreign_keys = ON;`.
- **Restrict Deletion on Departments**: `ON DELETE RESTRICT` prevents accidental deletion of departments that currently hold active employees.
- **Cascade Deletion on Employees**: `ON DELETE CASCADE` on attendance records ensures that when an employee profile is permanently deleted, orphaned attendance logs are automatically purged without violating integrity.
- **Set Null on Audit Logs**: `ON DELETE SET NULL` on recognition audit logs preserves the historic security audit trail while unlinking the deleted employee ID.

## 3.4 Automated Seeding & Persistence Lifecycle
The project includes `seed_data.py`, a safe database bootstrapper that creates the project owner's profile only when missing, ensures common IT-company departments are available, retains existing records, and trains the LBPH model from user-provided face images stored directly under employee folders in `data/face_dataset/`. The starter department list is IT Operations, Software Engineering, DevOps & Cloud, Quality Assurance, Cybersecurity, IT Support, and Data & Analytics. New employee forms default to IT Operations. For interface demonstrations, the bootstrap creates ten clearly labeled synthetic employee profiles and fictional attendance records marked `[DEMO SAMPLE]`. It also creates locally drawn avatar illustrations in each demo employee's nested `reference_portraits/` folder. These illustrations are not photographs or biometric samples and are excluded from LBPH training; no other people's face data is bundled.

---

# CHAPTER 4: COMPUTER VISION & BIOMETRIC RECOGNITION ENGINE

## 4.1 Haar Feature-based Cascade Classifier for Face Detection
The application uses OpenCV's Haar Cascade detector to locate faces in webcam frames and selected images. It checks both the front-facing and profile views so a person can be guided through the three enrolment poses. If no face is found, the screen asks the operator to adjust the position or lighting; if more than one face is visible, the scan is rejected.

## 4.2 How the System Compares Faces
The recognition method is Local Binary Patterns Histograms (LBPH), available through OpenCV's contrib package. In practical terms, the program converts a detected face to grayscale, standardizes its size and contrast, then describes its local patterns of light and dark. It compares that description with the samples collected for enrolled employees. The application does not need a GPU or a remote recognition service.

This approach is suitable for a small desktop attendance system, but it is not a guarantee of identity. Lighting, camera quality, pose, and the samples used during enrolment all affect the result. The application therefore applies a configured acceptance threshold and records both successful and unsuccessful attempts for review.

## 4.3 Preparing the Face for Comparison
Before comparing faces, the program crops the detected region with a small border, converts it to grayscale, standardizes the image size, and adjusts its contrast. This gives the recognizer a consistent input format while keeping the recognition process local to the application.

## 4.4 Matching Decisions and Confidence Display
LBPH produces a comparison score rather than a direct identity statement. The application uses its configured threshold to decide whether the closest match is accepted. A lower comparison distance indicates a closer match; a result outside the threshold is treated as unknown. The screen may also show a percentage-style match score to help the operator interpret the result, but it should not be read as a formally measured probability.

## 4.5 One-Person Scans and Recognition Logs
Attendance is recorded only when the camera detects exactly one face and the recognizer accepts it. A frame with no face, several faces, or an unknown match is rejected instead of being recorded as attendance. The outcome and relevant scan details are saved in `recognition_logs`, giving an administrator a way to review why a scan did not proceed.

---

# CHAPTER 5: ATTENDANCE BUSINESS LOGIC & SHIFT RULES

## 5.1 Shift Scheduling & Grace Period Model
The current shift is configured from `08:30` to `17:30`, with a 15-minute arrival grace period. The nine-hour on-site span includes an assumed unpaid lunch break from `12:00` to `13:00`, giving eight effective work hours for the standard shift. The lunch times are centralized in `config.py` so they can be changed to match a confirmed policy. For each attendance interval, only the overlap with the configured break is subtracted; exact break boundaries do not create an extra deduction, and the result cannot be negative. A check-in by `08:45` is marked `ON_TIME`. A later check-in is marked `LATE`, with minutes measured from the scheduled start.

## 5.2 Attendance Modes and Work Time
The three modes support different daily workflows:
1. **`SMART_AUTO`**: Starts the day's record on the first scan and records check-out on a later scan. If both events are already present, the application reports that the day's attendance is complete.
2. **`CHECK_IN_ONLY`**: Accepts check-ins only.
3. **`CHECK_OUT_ONLY`**: Accepts check-outs only.

For a complete record, the saved check-in and check-out times are used to calculate effective work duration. Attendance views and new CSV exports derive this value from timestamps without rewriting historical database rows. New check-outs and newly generated demo attendance store the effective duration. The half-day note threshold is half the configured standard workday (currently less than four effective hours).

## 5.3 Preventing Accidental Repeat Scans
The live camera processes one attendance attempt for a recognized employee during a continuous face appearance. It will not repeatedly invoke attendance processing while that same face remains in view. The camera re-arms after the face has been absent for two seconds, when the camera is restarted, when the operator changes terminal mode, or when the calendar date changes. A later camera appearance can be used for the other daily action in `SMART_AUTO`; the existing five-minute cooldown still prevents attendance events that are too close together. A calendar date change starts a separate daily attendance record and does not delete or reset historical records.

If a separate attempt is made within five minutes of the previous attendance event, the application reports that the scan was not recorded and saves the attempt as `COOLDOWN_BLOCKED` for review.

---

# CHAPTER 6: INPUT VALIDATION, ERROR HANDLING & SYSTEM DIAGNOSTICS

## 6.1 Employee Data Checks
Before saving a profile, the application checks that required fields are present and that codes, email addresses, phone numbers, dates, and hourly rates are in an accepted format. It also checks that employee codes and email addresses are not already used. When information needs correction, a message identifies the problem so the operator can update the form.

## 6.2 Confirming Administrative Changes
The application asks for confirmation before an operator deletes an employee, resets face samples, or clears diagnostic logs. The employee deletion prompt warns that related attendance history is removed as well, helping prevent accidental loss of records.

## 6.3 Scan History
Each scan is recorded with its time, source (webcam or static image), result, and available recognition details. The log distinguishes accepted scans from no-face, multiple-face, unknown-person, and cooldown outcomes. These records are intended for operational review and troubleshooting.

## 6.4 Operational Recognition-Log Metrics
The diagnostics screen summarizes recorded scan outcomes, including the share of logged attempts with status `SUCCESS` and the share with any other outcome. These are operational log metrics only, not true-positive, precision, rejection-accuracy, or model-accuracy measurements. The log does not contain ground-truth identity labels. Measuring model accuracy requires a separate representative, consented, labeled benchmark set and documented test conditions. The displayed match score is an application-derived aid, not a probability.

---

# CHAPTER 7: VERIFICATION, TESTING & EXPERIMENTAL EVALUATION

## 7.1 Testing Methodology & Test Suite Design
Testing follows a structured verification matrix executed via Python's standard `unittest` framework in `tests/test_suite.py`:
- **Normal Cases**: Typical operational workflows and valid parameters.
- **Boundary Cases**: Edge values, cutoff timestamps, and threshold limits.
- **Error Cases**: Invalid inputs, constraint violations, corrupted frames, and unauthorized intruder scans.

## 7.2 Unit & Integration Test Case Execution

The verified test run discovered 45 cases: 41 passed, 4 were skipped, and none failed. The skipped cases need optional images for face-recognition checks that are not present in the project. The tests that did run cover employee and department storage, input validation, shift and cooldown behavior, lunch overlap and boundary calculations, live scan gating, capture guidance, startup data preservation, CSV export, and employee CSV imports. This checks application behavior; it is not a measurement of real-world recognition accuracy. Test databases and generated CSVs use temporary directories outside the project data folder.

## 7.3 Owner Face Dataset & Benchmark Status
The current model label map lists `EMP001`, `DEMO003`, and `DEMO005`. These records describe which employee codes are present in the saved model; they do not show how accurately the model recognizes people in new images. The project does not currently include a separate, labeled benchmark set, so this report does not claim an accuracy score.

The sample-image diagnostic runner reads user-provided images from `data/synthetic_samples/` and reports observed outcomes only. It does not have ground-truth labels. Until a representative labeled set is supplied and evaluated under documented conditions, the four image-dependent tests remain skipped and no recognition-accuracy result is reported.
# CHAPTER 8: OPERATOR GUIDE & ORAL EXAMINATION DEFENSE WALKTHROUGH

## 8.1 System Installation & Operating Instructions
1. Install requirements: `pip install -r requirements.txt`
2. Initialize the owner profile and train from the real face dataset: `python seed_data.py`
3. Launch graphical application: `python main.py`
4. Run automated test suite: `python -m unittest tests.test_suite` (optional image checks are skipped if their image files are absent)
5. Build Windows Executable (.exe) & package: `python build_exe.py` (run from a working copy; the build bootstrap may add missing demo records and retrain the local model)
6. Output final archive: `PhungTuanKiet_20232355_pythonFinal.zip`

## 8.2 End-to-End Workflow Demonstration (Input -> Process -> Output)

The workflow begins in the Employee Directory. The administrator can enter a staff member's details, select a department, and save the profile, or import several profiles from the supplied `import.csv` template. The selected filename must be exactly `import.csv`. The importer maps department names or codes, validates each row, inserts new employee codes, and updates existing codes without resetting their face-enrolment state. Invalid rows are reported and skipped, and the directory refreshes after processing.

Next, the administrator opens Face Enrolment, selects an imported employee, and follows the prompts to capture straight, left, and right-facing samples, or imports suitable portrait images. After collecting samples, the administrator trains the local model. The employee is then shown as enrolled in the directory.

For daily attendance, the employee uses the terminal in `SMART_AUTO` mode. The application checks that one face is visible, compares it with enrolled samples, and applies the configured attendance rules. It processes an employee once while that face remains continuously visible; the person must leave the camera view for two seconds before another live attempt. The first accepted attendance scan starts the day's record and a later appearance can complete it as check-out, subject to the five-minute cooldown. A new calendar day starts a new record while prior history remains intact.

Finally, an administrator opens Reports, filters the records by date, department, or status, reviews the results, and exports the selected attendance information to CSV when needed. The built-in User guide provides a short walkthrough of these screens and actions.

## 8.3 Oral Examination Defense Guide & Examiner Q&A Defense

### Question 1: "Why did you choose OpenCV's LBPH Face Recognizer instead of deep learning (e.g., dlib, FaceNet, or InsightFace)?"
> **Defense Answer**:  
> *"LBPH is included with OpenCV's contrib package, works locally, and is suitable for a small desktop demonstration without a GPU. It is not as robust as modern deep-learning systems, so we treat its result as a practical match check and do not claim a formal accuracy rate."*

### Question 2: "What checks help reduce group scans and accidental repeat punch-ins?"
> **Defense Answer**:  
> *"The terminal rejects frames with no face or multiple faces, and processes a recognized face only once while it remains in view. It re-arms after the face leaves for two seconds. A separate attendance event is also subject to a five-minute cooldown. These checks reduce repeated scans, but the application does not include liveness detection or guarantee identity."*

### Question 3: "How does the punctuality logic handle the 15-minute grace period?"
> **Defense Answer**:  
> *"The configured shift starts at 08:30 and allows a 15-minute grace period. A check-in by 08:45 is marked ON_TIME; a later check-in is marked LATE. The record shows the lateness from the scheduled start, so HR can review the result with the employee."*

### Question 4: "How does the system ensure data persistence and referential integrity across restarts?"
> **Defense Answer**:  
> *"Employee, department, attendance, and scan-history records are stored in `data/hrm_attendance.db`. The trained model and its employee-label mapping are kept as files in the data folder and loaded by the application when available. Operators can retrain the model after updating face samples."*

---

# CHAPTER 9: CONCLUSION & FUTURE ENHANCEMENTS

## 9.1 Summary of Project Contributions
The developed software satisfies all requirements of **Topic 29** for course **IIT3241 (Exam Code: CSPY01)**:
1. **Employee and Department Management**: Create, update, search, and remove HR profiles with field checks and confirmation prompts.
2. **Face Scanning Options**: Live webcam scanning and static-image testing.
3. **Rigorous Shift & Cooldown Business Rules**: Punctuality classification, grace period cutoff, minute-level late tracking, and anti-duplicate cooldown.
4. **Scan History**: Save successful and rejected attempts so an administrator can review routine issues and troubleshoot the terminal.
5. **Reports and Tests**: Filter attendance records, export CSV summaries, and verify core behavior with an automated test suite.

## 9.2 Limitations of Classical Computer Vision
This project uses a traditional recognition method intended for a local desktop application. Results can vary with lighting, camera placement, face angle, and the number and quality of enrolment samples. The available test run checks application logic but does not measure recognition accuracy on an independent image set. Facial accessories or strong changes in appearance may also prevent a match.

## 9.3 Roadmap for Future Extensions
1. **Deep Learning Lightweight Pipeline**: Introducing MobileFaceNet or MediaPipe FaceMesh embeddings for enhanced pose invariance.
2. **Liveness Detection**: Evaluating a liveness check as a separate enhancement; it is not part of the current application.
3. **Automated Payroll Generation**: Connecting attendance work hours directly to gross wage calculations, automated tax withholdings, and pay slip PDF exports.

---

# REFERENCES

1. Ojala, T., Pietikäinen, M., & Mäenpää, T. (2002). *Multiresolution gray-scale and rotation invariant texture classification with local binary patterns*. IEEE Transactions on Pattern Analysis and Machine Intelligence, 24(7), 971–987.
2. Viola, P., & Jones, M. (2001). *Rapid object detection using a boosted cascade of simple features*. Proceedings of the 2001 IEEE Computer Society Conference on Computer Vision and Pattern Recognition (CVPR 2001), 1, I–511.
3. Bradski, G. (2000). *The OpenCV Library*. Dr. Dobb's Journal of Software Tools.
4. Python Software Foundation. (2024). *Python 3.12 Documentation: sqlite3 — A DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
5. Python Software Foundation. (2024). *Tkinter — Python interface to Tcl/Tk*. https://docs.python.org/3/library/tkinter.html
6. Lundh, F., & Ellis, D. (2024). *Pillow (PIL Fork) Documentation*. https://pillow.readthedocs.io/
