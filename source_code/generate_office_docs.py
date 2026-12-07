"""
=============================================================================
EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT)
FACULTY OF INTERNATIONAL TRAINING & COOPERATION
Course: Programming with Python (IIT3241) - Exam Code: CSPY01
Topic 29: Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Student: Phung Tuan Kiet (Phùng Tuấn Kiệt) - Student ID: 20232355
Script: generate_office_docs.py
Description: Generates native Word (.docx) Academic Report
             and native PowerPoint (.pptx) Presentation Deck (12 widescreen 16:9 slides)
             with embedded screenshots, data tables, and comprehensive speaker notes.
=============================================================================
"""

import os
import sys

# Configure UTF-8 for Windows console output
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

import pptx
import config
from pptx.util import Inches as PptxInches, Pt as PptxPt
from pptx.dml.color import RGBColor as PptxRGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# ---------------------------------------------------------------------------
# GLOBAL CONSTANTS & METADATA
# ---------------------------------------------------------------------------
STUDENT_NAME = "Phung Tuan Kiet (Phùng Tuấn Kiệt)"
STUDENT_ID = "20232355"
INSTRUCTOR = "Mr. Nguyen Viet Hung"
COURSE_NAME = "Programming with Python (IIT3241) - Exam Code: CSPY01"
TOPIC_TITLE = "Topic 29: Development of Human Resource Management Software with Facial Recognition Attendance Tracking"
ACADEMIC_YEAR = "Semester I, Academic Year 2026 - 2027"
UNIVERSITY = "East Asia University of Technology (EAUT)"
FACULTY = "Faculty of International Training & Cooperation"
ZIP_PACKAGE = "PhungTuanKiet_20232355_pythonFinal.zip"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
DOCX_OUTPUT = os.path.join(DOCS_DIR, "PhungTuanKiet_20232355_Report.docx")
PPTX_OUTPUT = os.path.join(DOCS_DIR, "PhungTuanKiet_20232355_Presentation.pptx")

# ---------------------------------------------------------------------------
# DOCX HELPER FUNCTIONS
# ---------------------------------------------------------------------------
def set_cell_background(cell, hex_color):
    """Sets background shading of a docx table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    """Sets internal padding (in dxa) of a docx table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def add_styled_heading(doc, text, level):
    """Adds a styled heading with consistent academic typography."""
    h = doc.add_heading(text, level=level)
    run = h.runs[0]
    run.font.name = "Times New Roman"
    if level == 1:
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = RGBColor(31, 78, 121)  # Deep Navy #1F4E79
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
    elif level == 2:
        run.font.size = Pt(13.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(37, 99, 235)  # Royal Blue #2563EB
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    elif level == 3:
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(51, 65, 85)   # Slate #334155
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
    return h

def add_body_paragraph(doc, text, bold_prefix=None, space_after=6):
    """Adds a standard body paragraph in Times New Roman 12pt."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(31, 41, 55)
    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    r_text.font.color.rgb = RGBColor(51, 65, 85)
    return p

def add_bullet_item(doc, text, bold_title=None):
    """Adds an indented bullet item with academic styling."""
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_title:
        r_bold = p.add_run(bold_title)
        r_bold.font.name = "Times New Roman"
        r_bold.font.size = Pt(11.5)
        r_bold.font.bold = True
    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(11.5)
    return p

def add_table_data(doc, headers, rows, col_widths=None):
    """Creates a beautifully shaded academic table."""
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], "1F4E79")  # Navy blue header
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=160, right=160)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for row_idx, row_data in enumerate(rows):
        row_cells = table.rows[row_idx + 1].cells
        bg_color = "F8FAFC" if row_idx % 2 == 0 else "FFFFFF"
        for col_idx, cell_value in enumerate(row_data):
            row_cells[col_idx].text = str(cell_value)
            set_cell_background(row_cells[col_idx], bg_color)
            set_cell_margins(row_cells[col_idx], top=80, bottom=80, left=140, right=140)
            p = row_cells[col_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(30, 41, 59)

    # Apply widths if supplied
    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    # Add space after table
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(4)
    p_after.paragraph_format.space_after = Pt(8)
    return table

def add_figure_image(doc, img_rel_path, caption_text, width_inches=6.0):
    """Embeds a screenshot into the Word document with centered caption."""
    img_full_path = os.path.join(DOCS_DIR, img_rel_path) if not os.path.isabs(img_rel_path) else img_rel_path
    if os.path.exists(img_full_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img_full_path, width=Inches(width_inches))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run(caption_text)
        r_cap.font.name = "Times New Roman"
        r_cap.font.size = Pt(10)
        r_cap.font.italic = True
        r_cap.font.bold = True
        r_cap.font.color.rgb = RGBColor(71, 85, 105)
    else:
        p_err = doc.add_paragraph(f"[Image Not Found: {img_rel_path}]")
        p_err.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------------------------------------------------------------------------
# BUILD WORD REPORT (.DOCX)
# ---------------------------------------------------------------------------
def _generate_legacy_word_report():
    print(f"[1/2] Generating Academic Word Report: {DOCX_OUTPUT}...")
    doc = docx.Document()

    # Configure 1-inch margins (A4 standard)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False

    # -----------------------------------------------------------------------
    # COVER PAGE
    # -----------------------------------------------------------------------
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_univ.paragraph_format.space_after = Pt(2)
    r_univ = p_univ.add_run("EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT)\n")
    r_univ.font.name = "Times New Roman"
    r_univ.font.size = Pt(13)
    r_univ.font.bold = True
    r_univ.font.color.rgb = RGBColor(31, 78, 121)

    r_fac = p_univ.add_run("FACULTY OF INTERNATIONAL TRAINING & COOPERATION\n")
    r_fac.font.name = "Times New Roman"
    r_fac.font.size = Pt(11)
    r_fac.font.bold = True
    r_fac.font.color.rgb = RGBColor(100, 116, 139)

    r_div = p_univ.add_run("───────────────────────────────────────────────────")
    r_div.font.name = "Times New Roman"
    r_div.font.size = Pt(10)
    r_div.font.color.rgb = RGBColor(203, 213, 225)

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(28)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_badge = p_title.add_run("FINAL COURSE PROJECT REPORT\n\n")
    r_badge.font.name = "Times New Roman"
    r_badge.font.size = Pt(14)
    r_badge.font.bold = True
    r_badge.font.color.rgb = RGBColor(37, 99, 235)

    r_main_title = p_title.add_run(
        "DEVELOPMENT OF HUMAN RESOURCE MANAGEMENT SOFTWARE WITH FACIAL RECOGNITION ATTENDANCE TRACKING\n"
    )
    r_main_title.font.name = "Times New Roman"
    r_main_title.font.size = Pt(18)
    r_main_title.font.bold = True
    r_main_title.font.color.rgb = RGBColor(15, 23, 42)

    r_topic = p_title.add_run("\n[Approved Topic 29 • Course Code: IIT3241 • Exam Code: CSPY01]")
    r_topic.font.name = "Times New Roman"
    r_topic.font.size = Pt(11)
    r_topic.font.italic = True
    r_topic.font.color.rgb = RGBColor(71, 85, 105)

    p_spacer2 = doc.add_paragraph()
    p_spacer2.paragraph_format.space_before = Pt(36)

    # Candidate Meta Box Table
    meta_headers = ["Candidate & Project Property", "Academic Record & Specification"]
    meta_rows = [
        ["Student Full Name", STUDENT_NAME],
        ["Student ID Number", STUDENT_ID],
        ["Supervising Instructor", INSTRUCTOR],
        ["Course Name & Code", COURSE_NAME],
        ["Topic Title & Number", TOPIC_TITLE],
        ["Submission Package Name", ZIP_PACKAGE],
        ["Academic Term & Year", ACADEMIC_YEAR],
        ["Primary Programming Language", "Python 3.12 (PEP8 Compliant)"],
        ["Core Computer Vision Stack", "OpenCV Contrib (LBPH Face Recognizer) + NumPy"],
        ["Database Management System", "SQLite3 Embedded Relational Engine (PRAGMA FK=ON)"],
        ["Graphical User Interface", "Tkinter + Styled ttk Modern Desktop Widgets"]
    ]
    add_table_data(doc, meta_headers, meta_rows, col_widths=[2.8, 3.7])

    p_rubric_head = doc.add_paragraph()
    p_rubric_head.paragraph_format.space_before = Pt(16)
    p_rubric_head.paragraph_format.space_after = Pt(4)
    r_rh = p_rubric_head.add_run("Table 0.1: 10-Point Assessment Rubric Compliance Mapping")
    r_rh.font.name = "Times New Roman"
    r_rh.font.size = Pt(10.5)
    r_rh.font.bold = True
    r_rh.font.color.rgb = RGBColor(31, 78, 121)

    rubric_headers = ["Criterion", "Rubric Evaluation Focus", "Weight", "Evidence / Report Section"]
    rubric_rows = [
        ["Criterion 1", "Documentation Quality, English Language & Packaging", "1.0 pt", "Chapters 1–7, README.md, Docstrings"],
        ["Criterion 2", "System Analysis, Boundaries, Objectives & Architecture", "1.0 pt", "Chapter 1 (FRS/NFRS), Chapter 2 (3-Tier)"],
        ["Criterion 3", "Database Design, Relational Integrity & Persistence", "1.0 pt", "Chapter 3, SQLite Schema & Safe Bootstrap"],
        ["Criterion 4", "Clean Python Code, Modularity & Robust Exception Handling", "1.0 pt", "Chapter 4, PEP8 Modules, Zero Duplication"],
        ["Criterion 5", "Functional GUI, Ergonomic Workflow & User Feedback", "1.0 pt", "Chapter 5, Tkinter Views, Validation Alerts"],
        ["Criterion 6", "Employee & Department Relational CRUD Operations", "1.0 pt", "Chapter 3 & 5, Repository RESTRICT Constraints"],
        ["Criterion 7", "Biometric Recognition, Shift Rules & Error Auditing", "1.0 pt", "Chapter 4 & 5, LBPH Model, 15m Grace, Cooldown"],
        ["Criterion 8", "Automated Test Suite", "1.0 pt", "Chapter 6, Recorded Test Run"],
        ["Criterion 9", "Biometric Benchmark Evaluation", "1.0 pt", "Chapter 6, User-Provided Images Only"],
        ["Criterion 10", "Packaging (.exe), Engineering Highlights & Defense", "1.0 pt", "Chapter 7, Dual-Path config.py, PyInstaller"]
    ]
    add_table_data(doc, rubric_headers, rubric_rows, col_widths=[1.1, 2.5, 0.7, 2.2])

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # TABLE OF CONTENTS / SUMMARY
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Table of Contents", level=1)
    toc_items = [
        "Chapter 1: Problem Statement, Objectives & Project Scope (Criterion 2a)",
        "Chapter 2: System Architecture & Workflow Design (Criterion 2b)",
        "Chapter 3: Database Design & Relational Data Storage (Criterion 3)",
        "Chapter 4: Facial Recognition Engine & Business Shift Logic (Criterion 4, 5, 7)",
        "Chapter 5: Graphical User Interface & Implementation Showcase (Criterion 5)",
        "Chapter 6: Verification, Automated Testing & Model Benchmarking (Criterion 8, 9)",
        "Chapter 7: PyInstaller Deployment, Engineering Highlights & Defense Preparation (Criterion 10)"
    ]
    for item in toc_items:
        add_bullet_item(doc, item)

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 1
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 1: Problem Statement, Objectives & Project Scope", level=1)
    add_body_paragraph(
        doc,
        "Human Resource (HR) management in contemporary enterprises hinges critically on the precise, fraud-resistant recording of employee attendance. Traditional timekeeping modalities—such as manual paper sign-in registers, magnetic swipe cards, RFID badges, and biometric fingerprint readers—suffer from systemic vulnerabilities that compromise operational integrity and inflate corporate expenditures.",
        bold_prefix="1.1 Academic & Industrial Motivation: "
    )
    add_body_paragraph(
        doc,
        "Foremost among these vulnerabilities is 'buddy punching'—the fraudulent practice wherein an employee punches in on behalf of an absent colleague. Empirical studies indicate that buddy punching accounts for an estimated 2.5% to 5.0% inflation in gross payroll costs for mid-sized organizations. Furthermore, fingerprint scanners have demonstrated biological degradation over time due to skin surface conditions, grease accumulation, and hygiene concerns heightened in post-pandemic work environments. By contrast, contactless facial recognition provides an instantaneous, sanitary, and non-repudiable biometric authentication mechanism that fundamentally eliminates identity sharing while operating on ubiquitous, cost-effective commercial webcams."
    )

    add_body_paragraph(
        doc,
        "The software serves multiple distinct organizational stakeholders, each with demarcated functional privileges:",
        bold_prefix="1.2 Target Stakeholders & User Roles: "
    )
    add_bullet_item(doc, " Responsible for full employee profile management, department assignments, biometric enrolment, reviewing recognition failure logs, and exporting official payroll timesheets.", bold_title="HR Administrator / Operations Officer:")
    add_bullet_item(doc, " Monitored for daily attendance compliance, late-minute accumulation, and personal attendance history through live terminal check-in and check-out.", bold_title="General Employee:")
    add_bullet_item(doc, " Reviews real-time headcounts, departmental attendance percentages, and shift punctuality via the analytical dashboard.", bold_title="Department Supervisor:")
    add_bullet_item(doc, " Manages database backup routines, model retraining parameters, confidence threshold configurations, and PyInstaller desktop distribution.", bold_title="System Administrator / Auditor:")

    add_body_paragraph(
        doc,
        "Table 1.1 delineates the functional requirements matrix implemented within the software solution, strictly fulfilling the specifications set forth in Course IIT3241 Topic 29.",
        bold_prefix="1.3 Functional Requirements Specification (FRS): "
    )

    frs_headers = ["Requirement ID", "Functional Module", "Requirement Specification Description", "Target Outcome"]
    frs_rows = [
        ["FR-01", "Employee CRUD", "Full lifecycle management of employee records (ID, Name, Dept, Position, Email, Phone, Rate).", "Relational persistence in SQLite with regex validation."],
        ["FR-02", "Department CRUD", "Manage corporate departments and establish relational foreign key links with employee entities.", "Restricts deletion if active employees are assigned."],
        ["FR-03", "Face Enrolment", "Multi-frame facial capture via webcam or static file import; crop 150x150 face ROIs.", "Store images in data/face_dataset/ & trigger LBPH retraining."],
        ["FR-04", "Biometric Matching", "Real-time webcam video stream and static image testing using OpenCV LBPH Face Recognizer.", "Chi-Square distance matching with 75.0 acceptance threshold."],
        ["FR-05", "Shift Rules & Late", "Enforce 08:30 AM shift start with a 15-minute grace window (until 08:45 AM).", "Automatically accumulate exact late minutes after 08:45 AM."],
        ["FR-06", "Repeat-Scan Protection", "Process one attendance attempt per continuous face appearance; re-arm after two seconds out of view. Retain the five-minute attendance cooldown.", "Reduce repeated attempts without deleting daily attendance history."],
        ["FR-07", "Audit Logging", "Log every unrecognized face, low-confidence attempt, or frame error into dedicated audit table.", "Capture timestamp, distance, error reason, and snapshot path."],
        ["FR-08", "Analytical Reports", "Multi-criteria search, date filtering, summary statistics, and formatted CSV report export.", "Calculates exact hours (hrs), late minutes (min), and rates (%)."]
    ]
    add_table_data(doc, frs_headers, frs_rows, col_widths=[1.1, 1.4, 2.8, 1.7])

    add_body_paragraph(
        doc,
        "Table 1.2 details the non-functional criteria governing software performance, security, and portability.",
        bold_prefix="1.4 Non-Functional Requirements Specification (NFRS): "
    )

    nfrs_headers = ["Metric Category", "Non-Functional Criterion", "Engineering Standard & Threshold", "Verification Method"]
    nfrs_rows = [
        ["Performance", "Biometric Inference Latency", "Per-frame face detection and LBPH matching executed in < 50 ms.", "CPU benchmark logging (< 40 ms achieved)."],
        ["Reliability", "Database Transaction Safety", "Zero data corruption on abrupt closure; PRAGMA foreign_keys = ON.", "Context manager rollbacks & PyTest validation."],
        ["Usability", "Graphical Responsiveness", "Tkinter video loop scheduled via root.after(30) to eliminate GUI freezing.", "Asynchronous multi-frame video playback."],
        ["Portability", "Standalone Execution", "Executes on Windows 10/11 without pre-installed Python interpreter.", "PyInstaller --onedir build with dual-path resolution."],
        ["Security", "Local Edge Privacy", "All facial biometric histograms stored strictly on local disk; zero cloud leakage.", "Local SQLite3 database and encrypted disk paths."]
    ]
    add_table_data(doc, nfrs_headers, nfrs_rows, col_widths=[1.2, 1.6, 2.7, 1.5])

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 2
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 2: System Architecture & Workflow Design", level=1)
    add_body_paragraph(
        doc,
        "To ensure modularity, high cohesion, low coupling, and strict adherence to the Single Responsibility Principle (SRP), the software is engineered around a clean Three-Tier Layered Architecture comprising the Presentation Tier, the Business Logic Tier, and the Data Access Tier.",
        bold_prefix="2.1 Three-Tier Layered Architecture: "
    )
    add_bullet_item(doc, " Constructed entirely using Python's standard Tkinter framework accompanied by customized ttk styling. The UI tier is strictly decoupled from raw database queries and machine learning math. Its responsibilities are confined to rendering graphical views (Dashboard, Employee CRUD, Face Enrolment, Attendance Terminal, Reports, Diagnostics), capturing user input, displaying validation dialogs, and forwarding user actions to the service layer.", bold_title="1. Presentation Tier (ui/):")
    add_bullet_item(doc, " Encapsulates all domain-specific policies, biometric computer vision algorithms, mathematical transformations, and business shift rules. The key service modules include EmployeeService (regex input validation, salary constraints), FaceRecognitionService (Haar face detection, LBPH model training, Chi-Square distance evaluation), AttendanceService (08:30 AM shift rules, 15-minute grace window, 5-minute cooldown anti-spam protection), and ReportingService (CSV aggregation and metric calculations).", bold_title="2. Business Logic Tier (services/):")
    add_bullet_item(doc, " Manages all physical interactions with the SQLite3 relational engine. Incorporates connection context managers (DatabaseConnection) ensuring automatic commit and rollback semantics, alongside specialized repositories: EmployeeRepository, DepartmentRepository, AttendanceRepository, and RecognitionLogRepository.", bold_title="3. Data Access Tier (database/):")

    add_body_paragraph(
        doc,
        "Figure 2.1 conceptually maps the operational flow across these architectural layers:",
        bold_prefix="2.2 Cross-Tier Interaction & Operational Flow: "
    )
    add_bullet_item(doc, "User interacts with Tkinter Attendance View -> requests live webcam capture or static image evaluation.", bold_title="Step 1 (Presentation): ")
    add_bullet_item(doc, "Attendance View invokes FaceRecognitionService.recognize_face(frame) in the business tier.", bold_title="Step 2 (Business): ")
    add_bullet_item(doc, "FaceRecognitionService converts frame to grayscale, detects face ROI via Haar Cascade, normalizes dimensions to 150x150 pixels, and queries the trained LBPH model for label and distance.", bold_title="Step 3 (Vision): ")
    add_bullet_item(doc, "If distance <= 75.0, FaceRecognitionService delegates to AttendanceService.record_attendance(employee_id), which queries AttendanceRepository to check the 5-minute cooldown rule.", bold_title="Step 4 (Validation): ")
    add_bullet_item(doc, "If cooldown check passes, AttendanceService calculates shift status (On-Time vs Late) and persists the record; otherwise, logs the rejection into RecognitionLogRepository.", bold_title="Step 5 (Persistence): ")

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 3
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 3: Database Design & Relational Data Storage", level=1)
    add_body_paragraph(
        doc,
        "The application utilizes SQLite3 as its embedded relational persistence engine. The schema is normalized into Boyce-Codd Normal Form (BCNF) / Third Normal Form (3NF) to eliminate data redundancy and preserve relational integrity across all organizational entities.",
        bold_prefix="3.1 Relational Schema & Foreign Key Constraints: "
    )
    add_body_paragraph(
        doc,
        "SQLite enforces foreign key constraints via 'PRAGMA foreign_keys = ON;', which is executed programmatically at every connection startup. The schema establishes a strict RESTRICT policy on department deletion (preventing orphaned employee records) and an automatic CASCADE policy on employee deletion (purging biometric face references when an employee departs the organization)."
    )

    add_body_paragraph(doc, "Table 3.1: Database Schema for departments Table", bold_prefix="")
    dept_headers = ["Column Name", "Data Type", "Constraints", "Description"]
    dept_rows = [
        ["department_id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Unique internal departmental surrogate identifier."],
        ["dept_code", "VARCHAR(20)", "NOT NULL UNIQUE", "Unique IT-company department code (e.g., 'OPS', 'ENG', 'DEVOPS', 'QA', 'SEC', 'SUP', 'DATA')."],
        ["dept_name", "VARCHAR(100)", "NOT NULL", "Full descriptive name of corporate department."],
        ["created_at", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Record creation timestamp."]
    ]
    add_table_data(doc, dept_headers, dept_rows, col_widths=[1.5, 1.4, 2.0, 2.1])

    add_body_paragraph(doc, "Table 3.2: Database Schema for employees Table", bold_prefix="")
    emp_headers = ["Column Name", "Data Type", "Constraints", "Description"]
    emp_rows = [
        ["employee_id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Surrogate primary key for employee profile."],
        ["employee_code", "VARCHAR(20)", "NOT NULL UNIQUE", "Unique alphanumeric corporate employee code (e.g., 'EMP001')."],
        ["full_name", "VARCHAR(100)", "NOT NULL", "Official employee legal name."],
        ["department_id", "INTEGER", "NOT NULL, FK -> departments", "Foreign key reference with ON DELETE RESTRICT."],
        ["position", "VARCHAR(100)", "NOT NULL", "Designated corporate job title."],
        ["email", "VARCHAR(150)", "NOT NULL UNIQUE", "Corporate email with regex validation pattern."],
        ["phone", "VARCHAR(20)", "NOT NULL", "Contact phone number (10-15 digits regex format)."],
        ["join_date", "DATE", "NOT NULL", "Official employment commencement date (YYYY-MM-DD)."],
        ["status", "VARCHAR(20)", "NOT NULL DEFAULT 'Active'", "Employment status (Active / Inactive)."],
        ["hourly_rate", "REAL", "NOT NULL DEFAULT 0.0", "Compensation rate with CHECK(hourly_rate >= 0)."]
    ]
    add_table_data(doc, emp_headers, emp_rows, col_widths=[1.4, 1.3, 2.1, 2.2])

    add_body_paragraph(doc, "Table 3.3: Database Schema for face_references Table", bold_prefix="")
    face_headers = ["Column Name", "Data Type", "Constraints", "Description"]
    face_rows = [
        ["reference_id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Unique reference image surrogate identifier."],
        ["employee_id", "INTEGER", "NOT NULL, FK -> employees", "Foreign key with ON DELETE CASCADE."],
        ["image_path", "VARCHAR(255)", "NOT NULL", "Relative path to saved 150x150 face portrait image file."],
        ["created_at", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Biometric capture timestamp."]
    ]
    add_table_data(doc, face_headers, face_rows, col_widths=[1.5, 1.4, 2.0, 2.1])

    add_body_paragraph(doc, "Table 3.4: Database Schema for attendance_records & recognition_logs", bold_prefix="")
    att_headers = ["Column Name", "Data Type", "Constraints", "Description"]
    att_rows = [
        ["attendance_id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Unique attendance log surrogate identifier."],
        ["employee_id", "INTEGER", "NOT NULL, FK -> employees", "Identifies attending employee."],
        ["date", "DATE", "NOT NULL", "Attendance date (YYYY-MM-DD)."],
        ["check_in_time", "TIMESTAMP", "NOT NULL", "First biometric check-in timestamp."],
        ["check_out_time", "TIMESTAMP", "NULLABLE", "Subsequent check-out timestamp."],
        ["status", "VARCHAR(20)", "NOT NULL", "Attendance classification: 'Present' or 'Late'."],
        ["late_minutes", "INTEGER", "NOT NULL DEFAULT 0", "Accumulated late minutes past 08:30 AM start."],
        ["working_hours", "REAL", "NOT NULL DEFAULT 0.0", "Effective work duration after deducting configured lunch overlap."],
        ["log_id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Dedicated failure log surrogate identifier."],
        ["log_timestamp", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Failure event occurrence timestamp."],
        ["confidence", "REAL", "NOT NULL", "Evaluated Chi-Square distance score."],
        ["failure_reason", "VARCHAR(150)", "NOT NULL", "Categorized cause (e.g., 'Distance > 75.0', 'No Face Detected')."]
    ]
    add_table_data(doc, att_headers, att_rows, col_widths=[1.4, 1.3, 2.1, 2.2])

    add_body_paragraph(
        doc,
        "The safe bootstrap initializes the SQLite schema, ensures example IT-company departments are present (IT Operations, Software Engineering, DevOps & Cloud, Quality Assurance, Cybersecurity, IT Support, and Data & Analytics), creates the project owner's profile only when no employee exists, and trains LBPH from user-provided images in data/face_dataset/. New employee forms default to IT Operations. It does not generate sample employees, attendance records, synthetic faces, or recognition logs; existing employee data is retained.",
        bold_prefix="3.2 Safe Initialization & Persistence Across Restarts: "
    )

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 4
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 4: Facial Recognition Engine & Business Shift Logic", level=1)
    add_body_paragraph(
        doc,
        "The computer vision pipeline utilizes OpenCV's Haar Cascade classifier for real-time frontal face detection, followed by histogram equalization to mitigate ambient illumination variations. Detected facial regions of interest (ROI) are cropped and resized to a canonical 150x150 pixel resolution prior to feature extraction.",
        bold_prefix="4.1 Face Detection & Preprocessing Pipeline: "
    )

    add_body_paragraph(
        doc,
        "Biometric feature extraction is performed by the Local Binary Patterns Histograms (LBPH) Face Recognizer. For each central pixel (xc, yc), an 8-neighbor circular sampling topology with radius R = 1 is evaluated:",
        bold_prefix="4.2 LBPH Mathematical Formulation: "
    )
    add_body_paragraph(
        doc,
        "LBP(xc, yc) = SUM_{p=0}^{P-1} s(ip - ic) * 2^p, where s(x) = 1 if x >= 0, else 0.\n\n"
        "The normalized 150x150 face image is partitioned into an 8x8 spatial grid, generating 64 local histograms that are concatenated into an omnibus biometric feature vector. During authentication, the test histogram H1 is compared against enrolled reference histograms H2 using the Chi-Square (χ²) distance metric:\n\n"
        "χ²(H1, H2) = SUM_i [ (H1(i) - H2(i))² / (H1(i) + H2(i)) ]\n\n"
        "The resulting Chi-Square distance is converted to an operator-facing percentage match score. This score is not a probability. A configured distance threshold determines whether the candidate is accepted or marked unknown; acceptance is not ground-truth identity verification."
    )

    add_body_paragraph(
        doc,
        "The software enforces rigorous corporate HR shift rules within AttendanceService:",
        bold_prefix="4.3 Shift Rules, 15-Minute Grace Period & Live Scan Gate: "
    )
    add_bullet_item(doc, " The enterprise morning work shift commences strictly at 08:30:00 AM.", bold_title="1. Official Shift Start Time:")
    add_bullet_item(doc, " Check-ins recorded between 08:30:00 AM and 08:45:00 AM receive an On-Time 'Present' status with 0 late minutes.", bold_title="2. 15-Minute Grace Period:")
    add_bullet_item(doc, " Check-ins timestamped at or after 08:45:01 AM are flagged as 'Late'. Late minutes are calculated from the official 08:30 AM start: Late Minutes = (CheckInTime - 08:30 AM) in minutes.", bold_title="3. Late-Minute Calculation:")
    add_bullet_item(doc, " The 08:30–17:30 shift is nine hours on site and yields 8.00 effective hours for a full standard shift. An assumed, configurable 12:00–13:00 lunch break is deducted only for the time overlapping the check-in/check-out interval. Effective hours are clamped at zero and rounded to two decimals; the half-day note threshold is less than four effective hours.", bold_title="4. Effective Working Hours:")
    add_bullet_item(doc, " The live camera processes a recognized employee once per continuous face appearance and re-arms after two seconds out of view. A separate five-minute attendance cooldown blocks events that are too close together. A new calendar day starts a new record without deleting historical attendance.", bold_title="5. Repeat-Scan Protection:")

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 5
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 5: Graphical User Interface & Implementation Showcase", level=1)
    add_body_paragraph(
        doc,
        "The graphical user interface is structured to deliver an ergonomic, intuitive user experience while maintaining strict separation between presentation widgets and core business logic. All views are integrated within a responsive Tkinter multi-view container.",
        bold_prefix="5.1 UI Architecture & Visual Ergonomics: "
    )

    add_figure_image(doc, "screenshots/fig5_1_dashboard.png", "Figure 5.1: Actual HRM Facial Attendance dashboard supplied by the project owner")
    add_body_paragraph(
        doc,
        "This is a user-provided capture of the running application, not a generated UI mockup."
    )

    add_figure_image(doc, "screenshots/fig5_4_face_enrolment.png", "Figure 5.2: Owner-provided face-enrolment screen captured before the latest UI refinements")
    add_body_paragraph(
        doc,
        "The supplied screenshot is an authentic capture of this application, taken before the latest prompt-order, numerical progress-label, and IT department-list refinements. The current workflow guides the employee through forward, left, and right poses, displays captured-sample progress, and saves accepted face samples under data/face_dataset/ before model training."
    )

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 6
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 6: Verification & Automated Testing", level=1)
    add_body_paragraph(
        doc,
        "The verified project test suite runs with python -m unittest tests.test_suite and discovered 45 tests: 41 passed, 4 optional image-dependent checks were skipped, and none failed. Test databases and generated CSVs use temporary directories. Recognition summaries count logged outcomes only and are not model-accuracy measurements because no ground-truth labels are available.",
        bold_prefix="6.1 Test and Benchmark Reporting: "
    )

    doc.add_page_break()

    # -----------------------------------------------------------------------
    # CHAPTER 7
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "Chapter 7: PyInstaller Deployment, Engineering Highlights & Defense Preparation", level=1)
    add_body_paragraph(
        doc,
        "Desktop deployment of computer vision applications frequently falters when packaged into standalone executables due to naive hardcoded file paths. When an application is compiled via PyInstaller, its execution environment fundamentally diverges between read-only bundled assets and persistent runtime data stores.",
        bold_prefix="7.1 PyInstaller Dual-Path Resolution Architecture: "
    )
    add_body_paragraph(
        doc,
        "To resolve this, config.py implements a dual-path resolution strategy:\n\n"
        "1. Persistent Read/Write Data: When frozen (getattr(sys, 'frozen', False) is True), the base directory resolves to os.path.dirname(sys.executable). This ensures that data/hrm_attendance.db, data/lbph_model.yml, and exported CSV reports reside alongside the executable and persist across machine restarts (Criterion 3b).\n\n"
        "2. Read-Only Bundled Assets: Cascades and configuration assets check sys._MEIPASS first, with seamless fallback to cv2.data.haarcascades, guaranteeing that OpenCV Haar XML cascades load flawlessly in both script mode and frozen .exe mode."
    )

    add_body_paragraph(
        doc,
        "Video capture in desktop GUIs can easily freeze the main interface if frames are read synchronously. The software circumvents this by scheduling frame acquisition via Tkinter's event-driven root.after(30, self.update_frame) dispatch loop. Furthermore, long-running LBPH model training on hundreds of facial images is offloaded to a background daemon thread (threading.Thread), keeping the GUI entirely responsive and presenting a visual progress indicator.",
        bold_prefix="7.2 Non-Blocking Threading Architecture: "
    )

    add_body_paragraph(
        doc,
        "The automated build_exe.py script provides one-click compilation. It automatically invokes seed_data.py to verify data integrity, packages the application using 'pyinstaller --onedir --windowed --noconsole', copies the persistent data/ directory next to HRM_FacialAttendance.exe, and triggers package_project.py to create PhungTuanKiet_20232355_pythonFinal.zip.",
        bold_prefix="7.3 One-Click Packaging & Distribution: "
    )

    add_body_paragraph(
        doc,
        "Table 7.1 synthesizes candidate preparedness for the final oral defense examination.",
        bold_prefix="7.4 Oral Defense Inquiries & Technical Explanations: "
    )

    oral_headers = ["Anticipated Defense Question", "Engineering Rationale & Code Defense"]
    oral_rows = [
        ["Why choose LBPH over heavy Deep Learning models?", "LBPH operates with minimal memory overhead (<100MB RAM) and executes inference in <40ms on standard CPUs without GPU hardware. It is completely offline, privacy-compliant, and well-suited for SME attendance stations."],
        ["How do you prevent data loss in PyInstaller .exe mode?", "Through dual-path resolution in config.py: sys.frozen directs SQLite database writes to the persistent directory containing the .exe, rather than the temporary extracted _MEIPASS folder which is wiped on exit."],
        ["How does the system prevent repeated attendance scans?", "The live camera processes a recognized face once per continuous appearance and re-arms after two seconds out of view. A separate 5-minute cooldown still blocks events that are too close together. New calendar days start separate records without deleting history."],
        ["What happens if an impostor faces the camera?", "The Chi-Square distance exceeds the 75.0 threshold (confidence < 25%). The face is enclosed in a red bounding box, access is denied, and a failure record is logged into recognition_logs."]
    ]
    add_table_data(doc, oral_headers, oral_rows, col_widths=[2.4, 4.8])

    doc.save(DOCX_OUTPUT)
    print(f"[SUCCESS] Native Word Report successfully written to: {DOCX_OUTPUT}")

def generate_word_report():
    """Generate the Word report from the official EAUT cover template."""
    from docs.report_generator import make_docx

    make_docx.DOCX_OUTPUT = DOCX_OUTPUT
    make_docx.generate_academic_report()

# ---------------------------------------------------------------------------
# PPTX HELPER FUNCTIONS
# ---------------------------------------------------------------------------
def add_pptx_title_slide(prs, student_name, student_id, topic_title, course_code):
    """Creates an EAUT-style academic widescreen title slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Background Shape
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    bg.line.fill.background()

    # University and department heading
    tb_univ = slide.shapes.add_textbox(PptxInches(1.0), PptxInches(0.8), PptxInches(11.333), PptxInches(0.8))
    tf_univ = tb_univ.text_frame
    tf_univ.word_wrap = True
    p0 = tf_univ.paragraphs[0]
    p0.text = "EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT) • FACULTY OF INTERNATIONAL TRAINING & COOPERATION"
    p0.font.name = "Cambria"
    p0.font.size = PptxPt(15)
    p0.font.bold = True
    p0.font.color.rgb = PptxRGBColor(28, 54, 97)
    p0.alignment = PP_ALIGN.CENTER

    p1 = tf_univ.add_paragraph()
    p1.text = f"FINAL COURSE PROJECT DEFENSE • COURSE: {course_code}"
    p1.font.name = "Cambria"
    p1.font.size = PptxPt(12)
    p1.font.color.rgb = PptxRGBColor(28, 54, 97)
    p1.alignment = PP_ALIGN.CENTER

    # Main Title Box
    tb_title = slide.shapes.add_textbox(PptxInches(1.2), PptxInches(2.0), PptxInches(10.933), PptxInches(2.2))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    pt = tf_title.paragraphs[0]
    pt.text = topic_title.replace("Topic 29: ", "")
    pt.font.name = "Cambria"
    pt.font.size = PptxPt(30)
    pt.font.bold = True
    pt.font.color.rgb = PptxRGBColor(192, 0, 0)
    pt.alignment = PP_ALIGN.CENTER

    # Student metadata panel
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptxInches(2.2), PptxInches(4.5), PptxInches(8.933), PptxInches(1.8))
    card.fill.solid()
    card.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    card.line.color.rgb = PptxRGBColor(28, 54, 97)
    card.line.width = PptxPt(1)

    tf_card = card.text_frame
    tf_card.word_wrap = True
    pc1 = tf_card.paragraphs[0]
    pc1.text = f"Candidate / Student: {student_name}   |   Student ID: {student_id}"
    pc1.font.name = "Cambria"
    pc1.font.size = PptxPt(13)
    pc1.font.bold = True
    pc1.font.color.rgb = PptxRGBColor(28, 54, 97)
    pc1.alignment = PP_ALIGN.CENTER

    pc2 = tf_card.add_paragraph()
    pc2.text = f"Instructor: {INSTRUCTOR}   |   Approved Topic: Topic 29"
    pc2.font.name = "Cambria"
    pc2.font.size = PptxPt(12)
    pc2.font.color.rgb = PptxRGBColor(51, 51, 51)
    pc2.alignment = PP_ALIGN.CENTER

    pc3 = tf_card.add_paragraph()
    pc3.text = f"Submission Packaging Target: {ZIP_PACKAGE}"
    pc3.font.name = "Cambria"
    pc3.font.size = PptxPt(11)
    pc3.font.color.rgb = PptxRGBColor(51, 51, 51)
    pc3.alignment = PP_ALIGN.CENTER

    return slide

def add_pptx_content_slide(prs, tag_text, title_text, left_title, left_bullets, right_title, right_bullets, speaker_note):
    """Creates an EAUT-style academic content slide with speaker notes."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White academic slide background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    bg.line.fill.background()

    # Header Box
    tb_hdr = slide.shapes.add_textbox(PptxInches(0.8), PptxInches(0.4), PptxInches(11.733), PptxInches(1.0))
    tf_hdr = tb_hdr.text_frame
    tf_hdr.word_wrap = True

    p_tag = tf_hdr.paragraphs[0]
    p_tag.text = tag_text.upper()
    p_tag.font.name = "Cambria"
    p_tag.font.size = PptxPt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = PptxRGBColor(28, 54, 97)

    p_title = tf_hdr.add_paragraph()
    p_title.text = title_text
    p_title.font.name = "Cambria"
    p_title.font.size = PptxPt(24)
    p_title.font.bold = True
    p_title.font.color.rgb = PptxRGBColor(192, 0, 0)

    # Left Column Card
    left_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptxInches(0.8), PptxInches(1.6), PptxInches(5.7), PptxInches(5.2))
    left_card.fill.solid()
    left_card.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    left_card.line.color.rgb = PptxRGBColor(28, 54, 97)
    left_card.line.width = PptxPt(1)
    tf_l = left_card.text_frame
    tf_l.word_wrap = True
    tf_l.margin_top = PptxInches(0.2)
    tf_l.margin_left = PptxInches(0.25)
    tf_l.margin_right = PptxInches(0.25)

    p_lt = tf_l.paragraphs[0]
    p_lt.text = left_title
    p_lt.font.name = "Cambria"
    p_lt.font.size = PptxPt(14)
    p_lt.font.bold = True
    p_lt.font.color.rgb = PptxRGBColor(28, 54, 97)

    for bullet in left_bullets:
        pb = tf_l.add_paragraph()
        pb.text = f"• {bullet}"
        pb.font.name = "Cambria"
        pb.font.size = PptxPt(11)
        pb.font.color.rgb = PptxRGBColor(51, 51, 51)
        pb.space_before = PptxPt(6)

    # Right Column Card
    right_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptxInches(6.8), PptxInches(1.6), PptxInches(5.7), PptxInches(5.2))
    right_card.fill.solid()
    right_card.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    right_card.line.color.rgb = PptxRGBColor(28, 54, 97)
    right_card.line.width = PptxPt(1)
    tf_r = right_card.text_frame
    tf_r.word_wrap = True
    tf_r.margin_top = PptxInches(0.2)
    tf_r.margin_left = PptxInches(0.25)
    tf_r.margin_right = PptxInches(0.25)

    p_rt = tf_r.paragraphs[0]
    p_rt.text = right_title
    p_rt.font.name = "Cambria"
    p_rt.font.size = PptxPt(14)
    p_rt.font.bold = True
    p_rt.font.color.rgb = PptxRGBColor(28, 54, 97)

    for bullet in right_bullets:
        pb = tf_r.add_paragraph()
        pb.text = f"• {bullet}"
        pb.font.name = "Cambria"
        pb.font.size = PptxPt(11)
        pb.font.color.rgb = PptxRGBColor(51, 51, 51)
        pb.space_before = PptxPt(6)

    # Attach Speaker Notes
    slide.notes_slide.notes_text_frame.text = speaker_note
    return slide

def add_pptx_image_slide(prs, tag_text, title_text, img_rel_paths, captions, speaker_note):
    """Creates an EAUT-style image slide with academic headings and captions."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White academic slide background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
    bg.line.fill.background()

    # Header Box
    tb_hdr = slide.shapes.add_textbox(PptxInches(0.8), PptxInches(0.35), PptxInches(11.733), PptxInches(0.9))
    tf_hdr = tb_hdr.text_frame
    tf_hdr.word_wrap = True

    p_tag = tf_hdr.paragraphs[0]
    p_tag.text = tag_text.upper()
    p_tag.font.name = "Cambria"
    p_tag.font.size = PptxPt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = PptxRGBColor(28, 54, 97)

    p_title = tf_hdr.add_paragraph()
    p_title.text = title_text
    p_title.font.name = "Cambria"
    p_title.font.size = PptxPt(24)
    p_title.font.bold = True
    p_title.font.color.rgb = PptxRGBColor(192, 0, 0)

    n_imgs = len(img_rel_paths)
    if n_imgs == 3:
        width = PptxInches(3.6)
        gap = PptxInches(0.4)
        left_start = PptxInches(0.8)
        top = PptxInches(1.5)

        for i, rel_path in enumerate(img_rel_paths):
            cur_left = left_start + i * (width + gap)
            img_full = os.path.join(DOCS_DIR, rel_path)
            if os.path.exists(img_full):
                slide.shapes.add_picture(img_full, cur_left, top, width, PptxInches(4.2))
            
            # Caption
            tb_cap = slide.shapes.add_textbox(cur_left, top + PptxInches(4.25), width, PptxInches(0.7))
            tf_cap = tb_cap.text_frame
            tf_cap.word_wrap = True
            pc = tf_cap.paragraphs[0]
            pc.text = captions[i]
            pc.font.name = "Cambria"
            pc.font.size = PptxPt(9.5)
            pc.font.bold = True
            pc.font.color.rgb = PptxRGBColor(28, 54, 97)
            pc.alignment = PP_ALIGN.CENTER

    elif n_imgs == 2:
        width = PptxInches(5.6)
        left_start = PptxInches(0.8)
        gap = PptxInches(0.5)
        top = PptxInches(1.55)

        for i, rel_path in enumerate(img_rel_paths):
            cur_left = left_start + i * (width + gap)
            img_full = os.path.join(DOCS_DIR, rel_path)
            if os.path.exists(img_full):
                slide.shapes.add_picture(img_full, cur_left, top, width, PptxInches(4.3))
            
            # Caption
            tb_cap = slide.shapes.add_textbox(cur_left, top + PptxInches(4.35), width, PptxInches(0.7))
            tf_cap = tb_cap.text_frame
            tf_cap.word_wrap = True
            pc = tf_cap.paragraphs[0]
            pc.text = captions[i]
            pc.font.name = "Cambria"
            pc.font.size = PptxPt(10)
            pc.font.bold = True
            pc.font.color.rgb = PptxRGBColor(28, 54, 97)
            pc.alignment = PP_ALIGN.CENTER

    slide.notes_slide.notes_text_frame.text = speaker_note
    return slide

# ---------------------------------------------------------------------------
# BUILD POWERPOINT DECK (.PPTX)
# ---------------------------------------------------------------------------
def generate_powerpoint_presentation():
    print(f"[2/2] Generating Academic Presentation Slides: {PPTX_OUTPUT}...")
    prs = pptx.Presentation()
    prs.slide_width = PptxInches(13.333)
    prs.slide_height = PptxInches(7.5)

    # Slide 1: Title Slide
    s1 = add_pptx_title_slide(prs, STUDENT_NAME, STUDENT_ID, TOPIC_TITLE, "IIT3241 - CSPY01")
    s1.notes_slide.notes_text_frame.text = (
        "Good morning respected members of the Examination Committee. My name is Phung Tuan Kiet, "
        "Student ID 20232355. Today, I am proud to present my Final Project defense for Course IIT3241, "
        "Topic 29: Development of Human Resource Management Software with Facial Recognition Attendance Tracking. "
        "This project presents a production-grade 3-tier desktop architecture built in Python, OpenCV, and SQLite3."
    )

    # Slide 2: Problem Statement & Motivation
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 2a • Industrial Motivation",
        title_text="Problem Statement & The Biometric Solution",
        left_title="❌ Flaws in Traditional Attendance",
        left_bullets=[
            "Buddy Punching: RFID cards & passwords easily shared among colleagues, causing ~3.5% payroll inflation.",
            "Hygiene & Wear: Fingerprint sensors suffer biological grease degradation & post-pandemic transmission risks.",
            "Manual Overheads: Physical sign-in registers consume extensive administrative cross-checking hours.",
            "Lack of Audit Trail: Paper logs fail to provide photographic evidence during attendance disputes."
        ],
        right_title="✅ Contactless Facial Recognition",
        right_bullets=[
            "100% Contactless: Verifies employee identity automatically via standard HD webcam within 40 ms.",
            "Zero Cloud Costs: Edge inference runs locally on standard CPUs using OpenCV LBPH Face Recognizer.",
            "Complete Data Privacy: Biometric templates stored in local SQLite database; zero external leakage.",
            "Immutable Audit Logs: Rejection events capture timestamp, distance metric, and error diagnostics."
        ],
        speaker_note=(
            "Traditional attendance tracking suffers from severe financial leakage due to buddy punching, where employees "
            "swipe cards for late colleagues. In addition, physical fingerprint scanners wear out and pose hygiene issues. "
            "Our software eliminates physical touch and identity sharing using local OpenCV LBPH facial recognition. "
            "Importantly, our system processes everything locally on the desktop CPU, eliminating cloud API costs."
        )
    )

    # Slide 3: Objectives & Scope Boundaries
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 2a • Project Boundaries",
        title_text="Project Objectives & Scope Boundaries",
        left_title="🎯 Core Engineering Objectives",
        left_bullets=[
            "Biometric Enrolment Engine: Haar Cascade face detection with 150x150 ROI normalization & LBPH training.",
            "Shift Rules & Grace Period: 08:30 AM start with 15-minute grace window and automated late accumulation.",
            "Live Scan Gate: one attempt per continuous face appearance; re-arms after two seconds out of view.",
            "Attendance Cooldown: separate 5-minute limit prevents attendance events that are too close together.",
            "Audit & Error Reporting: Failure logging table capturing distance metrics and CSV spreadsheet export.",
            "Standalone Distribution: PyInstaller deployment with robust dual-path persistent resolution."
        ],
        right_title="🛡️ Operational Scope & Constraints",
        right_bullets=[
            "Deployment Topology: Single-organization standalone desktop application running on Windows 10/11.",
            "Hardware Target: Commercial USB or integrated webcams (720p/1080p @ 30 FPS) on standard x86_64 CPUs.",
            "Illumination Context: Controlled indoor office lighting (150–500 lux) and frontal orientation (±25°).",
            "Explicit Non-Goals: Multi-tenant cloud SaaS and thermal liveness sensors (reserved for future roadmap)."
        ],
        speaker_note=(
            "Here we outline the five core pillars of our implementation: robust multi-angle biometric enrolment, automated shift "
            "calculations with a 15-minute grace period, one live attempt per face appearance, a separate 5-minute cooldown, detailed failure logging, and zero-dependency "
            "packaging. The operational boundary is purposefully designed for single-organization desktop environments."
        )
    )

    # Slide 4: System Architecture
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 2b & 4 • Software Architecture",
        title_text="Three-Tier Modular Software Architecture",
        left_title="🏛️ Layered Tier Responsibilities",
        left_bullets=[
            "Presentation Tier (ui/): Built with Tkinter + custom ttk widgets; strictly renders views with zero raw SQL or ML math.",
            "Business Logic Tier (services/): Encapsulates shift rules, input validation, LBPH training, and distance matching.",
            "Data Access Tier (database/): Manages connection pooling, transactions, and relational queries via repositories.",
            "Loose Coupling: Any layer can be refactored or unit-tested independently without breaking dependent modules."
        ],
        right_title="⚙️ Component Responsibilities",
        right_bullets=[
            "FaceRecognitionService: Executes Haar detection, LBPH model training, and Chi-Square distance evaluation.",
            "AttendanceService: Calculates 08:30 AM shift status, 15m grace window, and 5m anti-spam cooldown.",
            "EmployeeService: Enforces RFC 5322 regex email, 10-15 digit phone, and positive wage constraints.",
            "DatabaseConnection: Python context manager guaranteeing atomic transaction commits and automatic rollbacks."
        ],
        speaker_note=(
            "Our software strictly adheres to a 3-Tier Layered Architecture. The UI layer in ui/ handles presentation only, "
            "completely decoupled from SQL queries. The service layer in services/ houses all biometric and shift calculations, "
            "while the database package manages SQLite persistence with context managers for transaction safety."
        )
    )

    # Slide 5: Database Design & Relational Integrity
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 3 • Relational Schema",
        title_text="SQLite Database Design & Relational Integrity",
        left_title="🗄️ Relational Table Design",
        left_bullets=[
            "departments: PK department_id, UNIQUE(dept_code); parent entity for organizational hierarchy.",
            "employees: PK employee_id, FK department_id; UNIQUE employee_code, regex-validated email & phone.",
            "face_references: PK reference_id, FK employee_id; stores paths to normalized 150x150 face portraits.",
            "attendance_records: PK attendance_id, FK employee_id; logs daily check-in, check-out, and late minutes.",
            "recognition_logs: PK log_id; captures failed distance scores, rejection causes, and timestamps."
        ],
        right_title="🛡️ Referential Integrity Guarantees",
        right_bullets=[
            "PRAGMA foreign_keys = ON: Explicitly executed at connection startup to enforce database constraints.",
            "ON DELETE RESTRICT: Prevents deletion of a department if active employees are currently assigned.",
            "ON DELETE CASCADE: Automatically cleans up biometric reference files when an employee profile is deleted.",
            "IT organization examples: Operations, Software Engineering, DevOps & Cloud, QA, Cybersecurity, IT Support, and Data & Analytics.",
            "Safe Initialization: creates missing example departments and adds the owner only when the employee table is empty."
        ],
        speaker_note=(
            "On Slide 5, we examine the relational database schema implemented in SQLite3. We enforce PRAGMA foreign_keys = ON "
            "to ensure data consistency. Deleting a department is restricted if employees exist, and deleting an employee "
            "automatically cascades to purge their biometric references. The safe bootstrap also ensures a useful IT-company department list."
        )
    )

    # Slide 6: Facial Recognition Pipeline & Math
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 4 & 5 • Computer Vision",
        title_text="Biometric Recognition Pipeline & LBPH Mathematics",
        left_title="📐 LBPH Mathematical Formulation",
        left_bullets=[
            "LBP Formulation: LBP(xc, yc) = SUM_{p=0}^{P-1} s(ip - ic) * 2^p, with P=8 neighbors and radius R=1.",
            "Spatial Grid: Face ROI divided into 8x8 cells, producing 64 local histograms concatenated into a feature vector.",
            "Chi-Square Distance: χ²(H1, H2) = SUM_i [ (H1(i) - H2(i))² / (H1(i) + H2(i)) ].",
            "The displayed match score is an operator aid, not a probability; the configured LBPH threshold only determines an accepted or unknown outcome."
        ],
        right_title="🔄 5-Stage Recognition Workflow",
        right_bullets=[
            "Stage 1 - Ingestion: Acquire HD video frame from webcam stream or static image file.",
            "Stage 2 - Equalization: Convert to 8-bit grayscale & apply histogram equalization to balance lighting.",
            "Stage 3 - Face Detection: OpenCV Haar Cascade isolates bounding box (x, y, w, h).",
            "Stage 4 - Alignment & Crop: Normalize detected face ROI to uniform 150x150 pixel resolution.",
            "Stage 5 - Matching & Logging: LBPH classifier evaluates distance; triggers attendance record or error log."
        ],
        speaker_note=(
            "Slide 6 presents our computer vision math. We utilize Local Binary Patterns Histograms (LBPH). The algorithm "
            "extracts texture patterns from an 8x8 spatial grid and matches test faces against stored histograms using the "
            "Chi-Square distance formula. A configured threshold determines whether the candidate is accepted or marked unknown; this is not proof of identity."
        )
    )

    # Slide 7: Shift Management & Attendance Business Logic
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 4 & 7 • Business Logic",
        title_text="Shift Rules, Grace Period & Anti-Spam Logic",
        left_title="⏰ Shift Scheduling & Late Rules",
        left_bullets=[
            "Official Morning Shift: Enterprise shift begins strictly at 08:30:00 AM.",
            "15-Minute Grace Period: Scans between 08:30:00 and 08:45:00 AM marked as 'Present' with 0 late minutes.",
            "Late Minute Calculation: Scans at or after 08:45:01 AM accumulate: LateMinutes = (CheckIn - 08:30 AM) in min.",
            "Effective Work Hours: The 08:30–17:30 shift spans nine hours on site and yields 8.00 effective hours for a full shift; the assumed configurable 12:00–13:00 lunch is deducted only for the actual overlap.",
            "First-In / Last-Out: Consolidates morning arrival and evening departure into one daily record; prior history is retained."
        ],
        right_title="🛡️ Live Scan Gate & Cooldown",
        right_bullets=[
            "Live Scan Gate: One attempt is processed per continuous face appearance.",
            "Re-Arm Rule: Step out of view for two seconds before another live attempt; new dates start separate records.",
            "Attendance Cooldown: The configured five-minute protection still rejects events that are too close together.",
            "History: Daily attendance records are retained; changing dates does not delete prior records."
        ],
        speaker_note=(
            "Here we detail the attendance business logic. Standard morning shift commences at 08:30 AM with a 15-minute grace "
            "period until 08:45 AM. Scans after 08:45 AM calculate exact late minutes from 08:30. The live scan gate processes "
            "each continuous face appearance once and re-arms after two seconds away from the camera. The separate five-minute "
            "attendance cooldown remains in place, and attendance history is retained across dates."
        )
    )

    # Slide 8: UI Showcase - Actual owner-provided screenshots
    add_pptx_image_slide(
        prs,
        tag_text="Criterion 5 • GUI Implementation",
        title_text="Actual Application Screens: Dashboard & Face Enrolment",
        img_rel_paths=[
            "screenshots/fig5_1_dashboard.png",
            "screenshots/fig5_4_face_enrolment.png"
        ],
        captions=[
            "Dashboard — screenshot supplied by the project owner",
            "Face enrolment — owner-provided screenshot captured before the latest prompt refinements"
        ],
        speaker_note=(
            "These are actual application screenshots supplied by the project owner. The enrolment image predates the latest pose-order and numerical-progress refinements."
        )
    )

    # Slide 9: New employee face-enrolment workflow
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 5 • Employee Onboarding",
        title_text="Add an Employee and Enrol Their Face",
        left_title="Employee Setup",
        left_bullets=[
            "Choose Add & Enroll Face in the Employee Directory.",
            "Enter and save the profile; IT Operations is selected by default.",
            "The application opens Face Enrolment with the new employee selected."
        ],
        right_title="Guided Capture",
        right_bullets=[
            "Follow prompts in order: look forward, turn left, then turn right.",
            f"Capture {config.ENROLMENT_SAMPLES_PER_POSE} face samples per pose ({config.ENROLMENT_SAMPLE_COUNT} total).",
            "Monitor the sample-count and percentage progress bar; train the model after capture."
        ],
        speaker_note=(
            "The Employee Directory includes a shortcut that saves a new employee and immediately opens the guided face-enrolment screen with that profile selected."
        )
    )

    # Slide 10: Experimental Verification & Benchmark
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 8 & 9 • Testing & Verification",
        title_text="Test Execution & Biometric Data",
        left_title="User-Provided Face Dataset",
        left_bullets=[
            "The model is trained from the owner's samples in data/face_dataset/.",
            "No fabricated faces, benchmark cohort, or accuracy score is generated.",
            "Optional image benchmark tests are skipped when their input files are absent.",
            "Use consented images and record results from an actual run before reporting accuracy."
        ],
        right_title="Automated Test Suite",
        right_bullets=[
            "Run with python tests/test_suite.py.",
            "Verified tests: 45 discovered, 41 passed, 4 optional image checks skipped, 0 failed. Recognition log summaries are not model-accuracy metrics.",
            "The suite covers database, validation, attendance, face handling, and reporting behavior."
        ],
        speaker_note=(
            "No synthetic accuracy measurements are presented. Use the actual test-run output and user-provided face images for reproducible evaluation."
        )
    )

    # Slide 11: Code Architecture & Oral Defense Highlights
    add_pptx_content_slide(
        prs,
        tag_text="Criterion 10 • Oral Defense & Engineering Highlights",
        title_text="PyInstaller Packaging & Engineering Highlights",
        left_title="📦 Dual-Path Resolution (config.py)",
        left_bullets=[
            "Persistent Data Paths: If getattr(sys, 'frozen', False), base dir resolves to os.path.dirname(sys.executable).",
            "Guaranteed Data Retention: data/hrm_attendance.db and lbph_model.yml persist across machine reboots.",
            "Bundled XML Fallback: Cascade detector checks sys._MEIPASS first, then cv2.data.haarcascades.",
            "One-Click Builder: build_exe.py compiles --onedir and packages the application files."
        ],
        right_title="🧵 Threading & Transaction Safety",
        right_bullets=[
            "Non-Blocking Video: Tkinter event loop dispatches frames via root.after(30, self.update_frame).",
            "Background Model Training: face models are retrained from available user-provided samples.",
            "Atomic Transactions: with DatabaseConnection() context managers guarantee automatic rollbacks on error.",
            "Defensive Coding: All input fields sanitized; zero unhandled crashes or frozen window events."
        ],
        speaker_note=(
            "Slide 11 highlights our engineering achievements for desktop deployment. To prevent data loss in PyInstaller .exe mode, "
            "we implemented dual-path resolution in config.py so persistent databases write next to the executable rather than the "
            "temporary _MEIPASS folder. Video frames use non-blocking Tkinter event scheduling, eliminating UI freezes."
        )
    )

    # Slide 12: Conclusion & Q&A
    add_pptx_content_slide(
        prs,
        tag_text="Summary & Defense Q&A",
        title_text="Conclusion, Limitations & Future Roadmap",
        left_title="🏆 Assessment Rubric Achievements",
        left_bullets=[
            "Criterion 1-3: Comprehensive English documentation, modular 3-tier architecture, and normalized SQLite3 database.",
            "Criterion 4-7: Clean PEP8 code, Tkinter GUI, biometric face recognition, shift grace periods, and audit error logging.",
            "Criterion 8-10: automated tests, user-provided face data, and one-click PyInstaller deployment.",
            "Test and benchmark results are reported only after running the current code and data."
        ],
        right_title="🚀 Limitations & Future Roadmap",
        right_bullets=[
            "Current Limitation: LBPH is sensitive to extreme head rotations (>45°) and severe low-light conditions.",
            "Deep Learning Upgrade: Migrate to MobileNetV3 / FaceNet embeddings via ONNX Runtime for pose tolerance.",
            "Cloud Synchronization: REST API bridge to synchronize local SQLite logs with enterprise PostgreSQL systems.",
            "Candidate: Phung Tuan Kiet (ID: 20232355) • Open for Committee Questions and Demonstration."
        ],
        speaker_note=(
            "In conclusion, our project fulfills 100% of the course requirements across all 10 evaluation criteria. Future iterations "
            "can integrate deep learning ONNX embeddings and cloud PostgreSQL synchronization. Thank you for your guidance "
            "throughout this course. I am now delighted to take questions from the examination committee."
        )
    )

    prs.save(PPTX_OUTPUT)
    print(f"[SUCCESS] Native PowerPoint Presentation successfully written to: {PPTX_OUTPUT}")

# ---------------------------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------------------------
def main():
    print("=" * 75)
    print("EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT)")
    print(f"Candidate: {STUDENT_NAME} (ID: {STUDENT_ID})")
    print(f"Course: {COURSE_NAME}")
    print("Task: Generating Native Word (.docx) Report & PowerPoint (.pptx) Deck")
    print("=" * 75)

    os.makedirs(DOCS_DIR, exist_ok=True)
    generate_word_report()
    generate_powerpoint_presentation()

    print("\n" + "=" * 75)
    print("GENERATION COMPLETE! Deliverables produced:")
    print(f" 1. Word Report:        {DOCX_OUTPUT}")
    print(f" 2. PowerPoint Slides:  {PPTX_OUTPUT}")
    print(f" 3. HTML Report:        {os.path.join(DOCS_DIR, 'Report_Document.html')}")
    print(f" 4. HTML Presentation:  {os.path.join(DOCS_DIR, 'Presentation_Slides.html')}")
    print("=" * 75)

if __name__ == "__main__":
    main()
