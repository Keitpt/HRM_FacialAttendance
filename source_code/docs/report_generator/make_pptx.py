"""
=============================================================================
EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT)
FACULTY OF INTERNATIONAL TRAINING & COOPERATION
Course: Programming with Python (IIT3241) - Exam Code: CSPY01
Topic 29: Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Student: PHÙNG TUẤN KIỆT - Student ID: 20232355 - Class: DCIT.14.3
Instructor: NGUYỄN VIẾT HÙNG

Script: make_pptx.py
Description: Generates a complete 12-slide 16:9 widescreen presentation deck
             saved to 'docs/PhungTuanKiet_20232355_Presentation.pptx' with
             executive styling, cards, metrics, and comprehensive speaker notes.
=============================================================================
"""

import os
import sys

# Configure UTF-8 for console output
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

# ---------------------------------------------------------------------------
# GLOBAL CONSTANTS & METADATA
# ---------------------------------------------------------------------------
STUDENT_NAME = "PHÙNG TUẤN KIỆT"
STUDENT_ID = "20232355"
STUDENT_CLASS = "DCIT.14.3"
COURSE_NAME = "Programming with Python (IIT3241)"
EXAM_CODE = "CSPY01"
INSTRUCTOR = "NGUYỄN VIẾT HÙNG"
TOPIC_TITLE = "Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking"
ACADEMIC_YEAR = "Academic Year 2026 - 2027"
UNIVERSITY = "East Asia University of Technology (EAUT)"
FACULTY = "Faculty of International Training & Cooperation"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = BASE_DIR
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
PPTX_OUTPUT = os.path.join(BASE_DIR, "PhungTuanKiet_20232355_Presentation.pptx")

# Executive Color Palette
C_DEEP_NAVY = RGBColor(15, 44, 89)      # #0F2C59 (Main titles, primary cards)
C_ROYAL_BLUE = RGBColor(37, 99, 235)    # #2563EB (Accent blue, active tags)
C_DARK = RGBColor(15, 23, 42)           # #0F172A (Body dark)
C_SLATE = RGBColor(51, 65, 85)          # #334155 (Subtext)
C_MUTED = RGBColor(100, 116, 139)       # #64748B (Notes, borders)
C_LIGHT_BG = RGBColor(248, 250, 252)    # #F8FAFC (Slide canvas background)
C_WHITE = RGBColor(255, 255, 255)       # #FFFFFF (Card background)
C_BORDER = RGBColor(226, 232, 240)      # #E2E8F0 (Card border line)
C_GREEN = RGBColor(5, 150, 105)         # #059669 (Success / PASS)
C_AMBER = RGBColor(217, 119, 6)         # #D97706 (Warning / Cooldown)
C_RED = RGBColor(220, 38, 38)           # #DC2626 (Error / Intruder)

# ---------------------------------------------------------------------------
# PPTX HELPER FUNCTIONS
# ---------------------------------------------------------------------------
def set_shape_flat_color(shape, bg_rgb, border_rgb=None, border_width_pt=1):
    """Configures flat solid fill and optional border on a pptx shape."""
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_rgb
    if border_rgb:
        shape.line.color.rgb = border_rgb
        shape.line.width = Pt(border_width_pt)
    else:
        shape.line.fill.background()

def add_header(slide, slide_num, category_tag, slide_title, subtitle=None):
    """Adds a standard executive header banner to any content slide."""
    # Top banner background bar
    banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    set_shape_flat_color(banner, C_DEEP_NAVY)

    # Category Pill Tag
    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.12), Inches(6.0), Inches(0.3))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = category_tag.upper()
    p_tag.font.name = "Calibri"
    p_tag.font.size = Pt(9.5)
    p_tag.font.bold = True
    p_tag.font.color.rgb = RGBColor(147, 197, 253)  # Soft Blue Tag

    # Title Text
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(10.5), Inches(0.55))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = slide_title
    p_title.font.name = "Georgia"
    p_title.font.size = Pt(20)
    p_title.font.bold = True
    p_title.font.color.rgb = C_WHITE

    if subtitle:
        p_sub = tf_title.add_paragraph()
        p_sub.text = subtitle
        p_sub.font.name = "Calibri"
        p_sub.font.size = Pt(11)
        p_sub.font.color.rgb = RGBColor(226, 232, 240)

    # Slide Number & Candidate indicator on right
    num_box = slide.shapes.add_textbox(Inches(10.0), Inches(0.25), Inches(2.6), Inches(0.6))
    tf_num = num_box.text_frame
    p_num = tf_num.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    p_num.text = f"Slide {slide_num:02d} / 12"
    p_num.font.name = "Calibri"
    p_num.font.size = Pt(11)
    p_num.font.bold = True
    p_num.font.color.rgb = RGBColor(191, 219, 254)

    p_cand = tf_num.add_paragraph()
    p_cand.alignment = PP_ALIGN.RIGHT
    p_cand.text = f"{STUDENT_NAME} ({STUDENT_ID})"
    p_cand.font.name = "Calibri"
    p_cand.font.size = Pt(9.5)
    p_cand.font.color.rgb = RGBColor(148, 163, 184)

    # Thin accent line beneath header
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.15), Inches(13.333), Inches(0.04))
    set_shape_flat_color(line, C_ROYAL_BLUE)

def add_card(slide, left_in, top_in, width_in, height_in, bg_rgb=C_WHITE, border_rgb=C_BORDER):
    """Creates a styled card container shape."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_in), Inches(top_in), Inches(width_in), Inches(height_in))
    set_shape_flat_color(card, bg_rgb, border_rgb, border_width_pt=1.2)
    return card

def add_bullet_points(text_frame, items):
    """
    Adds structured bullet items to a text frame.
    Each item is a tuple: (bold_prefix, text_content, optional_color)
    """
    for idx, item in enumerate(items):
        bold_prefix = item[0]
        text_content = item[1]
        accent_color = item[2] if len(item) > 2 else C_ROYAL_BLUE

        p = text_frame.add_paragraph() if idx > 0 or len(text_frame.paragraphs[0].text) > 0 else text_frame.paragraphs[0]
        p.space_after = Pt(7)
        p.line_spacing = 1.15

        # Bullet mark
        r_bullet = p.add_run()
        r_bullet.text = "▪ "
        r_bullet.font.name = "Calibri"
        r_bullet.font.size = Pt(11)
        r_bullet.font.bold = True
        r_bullet.font.color.rgb = accent_color

        if bold_prefix:
            r_bold = p.add_run()
            r_bold.text = bold_prefix + " "
            r_bold.font.name = "Calibri"
            r_bold.font.size = Pt(11)
            r_bold.font.bold = True
            r_bold.font.color.rgb = C_DARK

        r_text = p.add_run()
        r_text.text = text_content
        r_text.font.name = "Calibri"
        r_text.font.size = Pt(10.5)
        r_text.font.color.rgb = C_SLATE

def add_speaker_note(slide, note_text):
    """Attaches formal oral defense speaker notes to the slide."""
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = note_text.strip()

def add_image_or_placeholder(slide, left_in, top_in, width_in, height_in, preferred_filename, placeholder_title):
    """Embeds screenshot if found, or draws a styled placeholder box."""
    possible_paths = [
        os.path.join(SCREENSHOTS_DIR, preferred_filename),
        os.path.join(DOCS_DIR, preferred_filename),
        os.path.join(BASE_DIR, "HRM_FacialAttendance", "docs", "screenshots", preferred_filename)
    ]
    img_path = None
    for p in possible_paths:
        if os.path.exists(p) and os.path.isfile(p):
            img_path = p
            break

    if img_path:
        # Add frame border behind image
        border_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left_in - 0.05), Inches(top_in - 0.05), Inches(width_in + 0.1), Inches(height_in + 0.1))
        set_shape_flat_color(border_box, C_WHITE, C_ROYAL_BLUE, border_width_pt=1.5)
        with Image.open(img_path) as screenshot:
            aspect_ratio = screenshot.width / screenshot.height
        image_width = min(width_in, height_in * aspect_ratio)
        image_height = image_width / aspect_ratio
        image_left = left_in + (width_in - image_width) / 2
        image_top = top_in + (height_in - image_height) / 2
        slide.shapes.add_picture(
            img_path,
            Inches(image_left),
            Inches(image_top),
            width=Inches(image_width),
            height=Inches(image_height),
        )
    else:
        # Clean Placeholder Box
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left_in), Inches(top_in), Inches(width_in), Inches(height_in))
        set_shape_flat_color(box, RGBColor(241, 245, 249), C_MUTED, border_width_pt=1.2)
        tf = box.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = f"📷 [ SCREENSHOT PLACEHOLDER ]\n"
        p1.font.name = "Calibri"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = C_DEEP_NAVY

        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = f"{placeholder_title}\n(Target File: docs/screenshots/{preferred_filename})"
        p2.font.name = "Calibri"
        p2.font.size = Pt(10)
        p2.font.color.rgb = C_SLATE

# ---------------------------------------------------------------------------
# PRESENTATION GENERATOR (12 SLIDES)
# ---------------------------------------------------------------------------
def generate_powerpoint_presentation():
    print("=" * 75)
    print("EAST ASIA UNIVERSITY OF TECHNOLOGY - PRESENTATION SLIDE GENERATOR")
    print(f"Candidate: {STUDENT_NAME} ({STUDENT_ID}) | Class: {STUDENT_CLASS}")
    print(f"Topic: {TOPIC_TITLE}")
    print("=" * 75)

    prs = Presentation()
    # Configure 16:9 Widescreen Layout (13.333 x 7.5 Inches)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =======================================================================
    # SLIDE 1: TITLE SLIDE
    # =======================================================================
    print("[Slide 01/12] Creating Title Slide...")
    s1 = prs.slides.add_slide(blank_layout)

    # Full Background: Deep Navy
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    set_shape_flat_color(bg1, C_DEEP_NAVY)

    # Decorative geometric accent block
    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(0.18), Inches(5.8))
    set_shape_flat_color(accent_bar, C_ROYAL_BLUE)

    # University & Faculty Header Text
    t_box1 = s1.shapes.add_textbox(Inches(1.2), Inches(0.8), Inches(11.2), Inches(1.1))
    tf1 = t_box1.text_frame
    p_u = tf1.paragraphs[0]
    p_u.text = UNIVERSITY.upper()
    p_u.font.name = "Georgia"
    p_u.font.size = Pt(15)
    p_u.font.bold = True
    p_u.font.color.rgb = RGBColor(191, 219, 254)

    p_f = tf1.add_paragraph()
    p_f.text = FACULTY.upper()
    p_f.font.name = "Calibri"
    p_f.font.size = Pt(11)
    p_f.font.bold = True
    p_f.font.color.rgb = RGBColor(148, 163, 184)

    # Course Badge Pill
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(2.0), Inches(4.5), Inches(0.42))
    set_shape_flat_color(badge, RGBColor(30, 58, 138), RGBColor(96, 165, 250), border_width_pt=1)
    b_tf = badge.text_frame
    b_p = b_tf.paragraphs[0]
    b_p.text = "FINAL COURSE PROJECT DEFENSE • PYTHON IIT3241 (CSPY01)"
    b_p.font.name = "Calibri"
    b_p.font.size = Pt(9.5)
    b_p.font.bold = True
    b_p.font.color.rgb = RGBColor(239, 246, 255)

    # Main Project Title
    t_title = s1.shapes.add_textbox(Inches(1.2), Inches(2.55), Inches(11.2), Inches(2.0))
    tf_m = t_title.text_frame
    tf_m.word_wrap = True
    p_m1 = tf_m.paragraphs[0]
    p_m1.text = "HUMAN RESOURCE MANAGEMENT SOFTWARE WITH FACIAL RECOGNITION ATTENDANCE TRACKING"
    p_m1.font.name = "Georgia"
    p_m1.font.size = Pt(25)
    p_m1.font.bold = True
    p_m1.font.color.rgb = C_WHITE

    p_m2 = tf_m.add_paragraph()
    p_m2.text = "Approved Topic 29 • Real-Time Computer Vision & Relational Shift Engineering"
    p_m2.font.name = "Calibri"
    p_m2.font.size = Pt(13)
    p_m2.font.color.rgb = RGBColor(147, 197, 253)

    # Candidate & Supervisor Metadata Card
    card_meta = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(4.7), Inches(10.8), Inches(1.8))
    set_shape_flat_color(card_meta, RGBColor(17, 24, 39), RGBColor(55, 65, 81), border_width_pt=1.2)
    tf_c = card_meta.text_frame
    tf_c.word_wrap = True
    
    p_c1 = tf_c.paragraphs[0]
    p_c1.text = f"Candidate / Student:  {STUDENT_NAME}     |     Student ID: {STUDENT_ID}     |     Class: {STUDENT_CLASS}"
    p_c1.font.name = "Calibri"
    p_c1.font.size = Pt(12.5)
    p_c1.font.bold = True
    p_c1.font.color.rgb = RGBColor(254, 240, 138)  # Yellow Accent

    p_c2 = tf_c.add_paragraph()
    p_c2.text = f"Supervising Instructor:  {INSTRUCTOR}     |     Academic Term: {ACADEMIC_YEAR}"
    p_c2.font.name = "Calibri"
    p_c2.font.size = Pt(11.5)
    p_c2.font.color.rgb = RGBColor(226, 232, 240)

    p_c3 = tf_c.add_paragraph()
    p_c3.text = "Tech Stack: Python 3.12 (PEP8) • OpenCV LBPH Face Recognizer • SQLite3 Relational Engine • Tkinter UI • PyInstaller .exe"
    p_c3.font.name = "Calibri"
    p_c3.font.size = Pt(10)
    p_c3.font.bold = True
    p_c3.font.color.rgb = RGBColor(148, 163, 184)

    add_speaker_note(
        s1,
        "Good morning respected members of the examination committee and my supervisor, Nguyen Viet Hung. "
        "My name is Phung Tuan Kiet, student ID 20232355 from class DCIT.14.3. Today, I am proud to present my final submission "
        "for Course IIT3241, Exam Code CSPY01, entitled: 'Development of Human Resource Management Software with Facial Recognition Attendance Tracking'. "
        "This project brings together local face scanning, employee records, and attendance workflows in one desktop application. "
        "The face check can help with attendance entry, but it does not include liveness detection or guarantee identity. "
        "Let us begin with the problem statement and objectives."
    )

    # =======================================================================
    # SLIDE 2: PROBLEM STATEMENT & OBJECTIVES
    # =======================================================================
    print("[Slide 02/12] Creating Problem Statement & Objectives...")
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, 2, "PROBLEM CONTEXT & SCOPE", "Problem Statement & Project Engineering Objectives", "Addressing enterprise attendance vulnerabilities through contactless computer vision")

    # Left Card: Problem Statement
    add_card(s2, 0.8, 1.45, 5.6, 5.5)
    t_p2_l = s2.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.2), Inches(5.1))
    tf_l = t_p2_l.text_frame
    tf_l.word_wrap = True
    p_lh = tf_l.paragraphs[0]
    p_lh.text = "🚨 Legacy Timekeeping Vulnerabilities"
    p_lh.font.name = "Georgia"
    p_lh.font.size = Pt(15)
    p_lh.font.bold = True
    p_lh.font.color.rgb = C_RED

    p_lh_sub = tf_l.add_paragraph()
    p_lh_sub.text = "Traditional time-and-attendance mechanisms suffer from structural weaknesses:"
    p_lh_sub.font.name = "Calibri"
    p_lh_sub.font.size = Pt(10.5)
    p_lh_sub.font.italic = True
    p_lh_sub.font.color.rgb = C_MUTED
    p_lh_sub.space_after = Pt(8)

    left_points = [
        ("Buddy Punching & Fraud:", "Physical RFID cards, magnetic badges, and PINs are easily exchanged among employees, creating costly fraudulent proxy attendance.", C_RED),
        ("Hardware Hygiene & Wear:", "Optical fingerprint touchpads degrade mechanically under high volume and accumulate pathogens; high failure-to-enrol on wet or worn fingers.", C_RED),
        ("Decoupled Data Silos:", "Isolated punch hardware requires manual CSV export/import into central HRM software, causing transcription lags and reconciliation disputes.", C_RED),
        ("Lack of Visual Non-Repudiation:", "Legacy punch systems lack visual audit trails when identity disputes arise during end-of-month payroll processing.", C_RED)
    ]
    add_bullet_points(tf_l, left_points)

    # Right Card: Project Objectives
    add_card(s2, 6.8, 1.45, 5.7, 5.5)
    t_p2_r = s2.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf_r = t_p2_r.text_frame
    tf_r.word_wrap = True
    p_rh = tf_r.paragraphs[0]
    p_rh.text = "🎯 System Engineering Objectives"
    p_rh.font.name = "Georgia"
    p_rh.font.size = Pt(15)
    p_rh.font.bold = True
    p_rh.font.color.rgb = C_GREEN

    p_rh_sub = tf_r.add_paragraph()
    p_rh_sub.text = "Building a practical local application for everyday attendance work:"
    p_rh_sub.font.name = "Calibri"
    p_rh_sub.font.size = Pt(10.5)
    p_rh_sub.font.italic = True
    p_rh_sub.font.color.rgb = C_MUTED
    p_rh_sub.space_after = Pt(8)

    right_points = [
        ("Face enrolment:", "Guide an operator through capturing and training samples for an employee."),
        ("Attendance:", "Apply the configured shift, check-in/check-out, and repeat-scan rules."),
        ("HR records:", "Manage employees and departments in a local SQLite database, with CSV import for employee lists."),
        ("Operational review:", "Keep scan history and provide filters and CSV export for administrators.")
    ]
    add_bullet_points(tf_r, right_points)

    add_speaker_note(
        s2,
        "In Slide 2, we examine why traditional timekeeping methods fail modern enterprises. Buddy punching and physical badge sharing "
        "cost companies substantial payroll leakages, while fingerprint scanners face severe hygiene challenges and mechanical degradation. "
        "Our objective in Topic 29 was to design a local desktop application using Python, OpenCV, SQLite, and Tkinter. "
        "It combines guided face enrolment with shift rules, attendance records, scan history, and reports. "
        "Recognition speed and accuracy have not been measured on an independent benchmark set."
    )

    # =======================================================================
    # SLIDE 3: 3-TIER LAYERED ARCHITECTURE
    # =======================================================================
    print("[Slide 03/12] Creating 3-Tier Layered Architecture...")
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, 3, "SYSTEM ARCHITECTURE & DESIGN", "3-Tier Decoupled Layered Architecture", "Strict separation of concerns across Presentation (ui), Business Logic (services), and Persistence (database)")

    col_w = 3.65
    gap = 0.35

    # Tier 1: Presentation
    add_card(s3, 0.8, 1.45, col_w, 5.5)
    tb_t1 = s3.shapes.add_textbox(Inches(0.95), Inches(1.6), Inches(col_w - 0.3), Inches(5.1))
    tf_t1 = tb_t1.text_frame
    tf_t1.word_wrap = True
    p1 = tf_t1.paragraphs[0]
    p1.text = "1. PRESENTATION LAYER\nPackage: ui/"
    p1.font.name = "Georgia"
    p1.font.size = Pt(13)
    p1.font.bold = True
    p1.font.color.rgb = C_ROYAL_BLUE
    p1.space_after = Pt(10)

    t1_bullets = [
        ("DashboardView:", "Shows workforce and attendance summaries, a live date and time, and recent attendance activity. Main actions are in the left navigation."),
        ("EmployeeView:", "Relational employee CRUD, department filtering, input validation popups, and confirmation alerts."),
        ("EnrolmentView:", "Guided 15-sample capture across three poses with visual alignment guidance."),
        ("AttendanceView:", "Provides a live webcam terminal and a static-image option for checking scan behavior."),
        ("ReportView:", "Multi-criteria date filtering, summary KPI statistics, and RFC 4180 CSV export.")
    ]
    add_bullet_points(tf_t1, t1_bullets)

    # Tier 2: Services
    add_card(s3, 0.8 + col_w + gap, 1.45, col_w, 5.5)
    tb_t2 = s3.shapes.add_textbox(Inches(0.95 + col_w + gap), Inches(1.6), Inches(col_w - 0.3), Inches(5.1))
    tf_t2 = tb_t2.text_frame
    tf_t2.word_wrap = True
    p2 = tf_t2.paragraphs[0]
    p2.text = "2. APPLICATION SERVICES\nPackage: services/"
    p2.font.name = "Georgia"
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = C_DEEP_NAVY
    p2.space_after = Pt(10)

    t2_bullets = [
        ("FaceService:", "Finds faces, prepares enrolment samples, trains the local model, and compares scans with those samples."),
        ("AttendanceService:", "Enforces shift start (08:30), 15m grace window, late minute computation, and 5m cooldown window."),
        ("DataValidator:", "Domain rules: employee code regex, RFC 5322 email syntax, telephone digits, and calendar date boundaries."),
        ("ExportService:", "Transforms database attendance query results into standardized CSV format with human-readable units.")
    ]
    add_bullet_points(tf_t2, t2_bullets)

    # Tier 3: Database & Storage
    add_card(s3, 0.8 + (col_w + gap) * 2, 1.45, col_w, 5.5)
    tb_t3 = s3.shapes.add_textbox(Inches(0.95 + (col_w + gap) * 2), Inches(1.6), Inches(col_w - 0.3), Inches(5.1))
    tf_t3 = tb_t3.text_frame
    tf_t3.word_wrap = True
    p3 = tf_t3.paragraphs[0]
    p3.text = "3. DATA ACCESS LAYER\nPackage: database/"
    p3.font.name = "Georgia"
    p3.font.size = Pt(13)
    p3.font.bold = True
    p3.font.color.rgb = C_GREEN
    p3.space_after = Pt(10)

    t3_bullets = [
        ("DatabaseManager:", "Connection context management, initialization, and PRAGMA foreign_keys = ON enforcement."),
        ("Repository Pattern:", "Encapsulates SQL queries: DepartmentRepo, EmployeeRepo, AttendanceRepo, and RecognitionLogRepo."),
        ("Atomic Persistence:", "data/hrm_attendance.db (SQLite3 relational tables with RESTRICT / CASCADE triggers)."),
        ("Model & Dataset Storage:", "data/face_model.xml (trained LBPH weights) and data/face_dataset/ (raw enrolled image samples).")
    ]
    add_bullet_points(tf_t3, t3_bullets)

    add_speaker_note(
        s3,
        "Here in Slide 3, we illustrate the software's 3-Tier Layered Architecture. "
        "Separation of concerns was paramount in our software engineering design. The Presentation Layer in 'ui/' contains pure Tkinter view classes "
        "that render controls and manage asynchronous UI events via root.after(30). "
        "The Services Layer in 'services/' encapsulates all computer vision pipelines and business shift rules—completely decoupled from Tkinter. "
        "Finally, the Data Access Layer in 'database/' uses the Repository Pattern with parameterized SQL queries, ensuring zero direct SQL in the UI "
        "and protecting against SQL injection vulnerabilities while enforcing relational constraints."
    )

    # =======================================================================
    # SLIDE 4: DATABASE SCHEMA DESIGN
    # =======================================================================
    print("[Slide 04/12] Creating Database Schema Design...")
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, 4, "LOCAL RECORDS", "How the Application Stores HR Information", "Employee and attendance records in SQLite; face samples and model stored as files")

    # Left Card: Table Summary
    add_card(s4, 0.8, 1.45, 6.8, 5.5)
    tb_s4_l = s4.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(6.4), Inches(5.1))
    tf_s4_l = tb_s4_l.text_frame
    tf_s4_l.word_wrap = True
    p4_lh = tf_s4_l.paragraphs[0]
    p4_lh.text = "📊 Where the Information Lives"
    p4_lh.font.name = "Georgia"
    p4_lh.font.size = Pt(14)
    p4_lh.font.bold = True
    p4_lh.font.color.rgb = C_DEEP_NAVY
    p4_lh.space_after = Pt(6)

    table_bullets = [
        ("Departments:", "Organizes employees by team and stores department details."),
        ("Employees:", "Stores staff profiles and the department each person belongs to."),
        ("Attendance:", "Keeps each employee's daily check-in, check-out, and attendance status."),
        ("Recognition history:", "Records accepted and rejected scan attempts for later review."),
        ("Files:", "Face samples, the trained model, and CSV exports are stored in the project's data folder.")
    ]
    add_bullet_points(tf_s4_l, table_bullets)

    # Right Card: Foreign Key Rules
    add_card(s4, 7.8, 1.45, 4.7, 5.5)
    tb_s4_r = s4.shapes.add_textbox(Inches(8.0), Inches(1.6), Inches(4.3), Inches(5.1))
    tf_s4_r = tb_s4_r.text_frame
    tf_s4_r.word_wrap = True
    p4_rh = tf_s4_r.paragraphs[0]
    p4_rh.text = "🛡️ Keeping Records Consistent"
    p4_rh.font.name = "Georgia"
    p4_rh.font.size = Pt(14)
    p4_rh.font.bold = True
    p4_rh.font.color.rgb = C_ROYAL_BLUE
    p4_rh.space_after = Pt(6)

    rule_bullets = [
        ("Department links:", "An employee record refers to an existing department."),
        ("Daily attendance:", "Each employee has at most one attendance record per day."),
        ("Profile deletion:", "The application confirms the action and removes related attendance as configured."),
        ("Scan history:", "Recognition records remain available for operational review."),
    ]
    add_bullet_points(tf_s4_r, rule_bullets)

    add_speaker_note(
        s4,
        "The database has four main tables: departments, employees, attendance, and recognition_logs. Face samples and the trained model "
        "are files in the project's data folder. The application keeps department and employee records linked, maintains one daily "
        "attendance record per employee, and lets administrators review scan attempts."
    )

    # =======================================================================
    # SLIDE 5: FACIAL RECOGNITION PIPELINE
    # =======================================================================
    print("[Slide 05/12] Creating Facial Recognition Pipeline...")
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, 5, "FACE SCANNING", "How the Application Detects and Compares Faces", "A local check guides each scan; it is not a guarantee of identity")

    # Left Card: Haar Detection
    add_card(s5, 0.8, 1.45, 5.6, 5.5)
    tb_s5_l = s5.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.2), Inches(5.1))
    tf_s5_l = tb_s5_l.text_frame
    tf_s5_l.word_wrap = True
    p5_lh = tf_s5_l.paragraphs[0]
    p5_lh.text = "1. Finding a Face"
    p5_lh.font.name = "Georgia"
    p5_lh.font.size = Pt(14)
    p5_lh.font.bold = True
    p5_lh.font.color.rgb = C_DEEP_NAVY
    p5_lh.space_after = Pt(6)

    haar_bullets = [
        ("Camera or image:", "The detector looks for a face in the current picture."),
        ("Enrolment:", "The operator is guided through forward-facing and side-facing poses."),
        ("One person at a time:", "A scan is rejected if no face or more than one face is visible."),
        ("Try again:", "The operator can adjust the camera, lighting, or position when detection fails.")
    ]
    add_bullet_points(tf_s5_l, haar_bullets)

    # Right Card: LBPH Recognition
    add_card(s5, 6.8, 1.45, 5.7, 5.5)
    tb_s5_r = s5.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf_s5_r = tb_s5_r.text_frame
    tf_s5_r.word_wrap = True
    p5_rh = tf_s5_r.paragraphs[0]
    p5_rh.text = "2. Comparing with Enrolment Samples"
    p5_rh.font.name = "Georgia"
    p5_rh.font.size = Pt(14)
    p5_rh.font.bold = True
    p5_rh.font.color.rgb = C_ROYAL_BLUE
    p5_rh.space_after = Pt(6)

    lbph_bullets = [
        ("Local processing:", "The face image is prepared in a consistent grayscale format."),
        ("Sample comparison:", "LBPH compares the face's light-and-dark patterns with samples collected during enrolment."),
        ("Match decision:", "A configured threshold determines whether the closest match is accepted or marked unknown."),
        ("Practical limit:", "Lighting, camera position, and enrolment quality can affect the result; no formal accuracy score is claimed.")
    ]
    add_bullet_points(tf_s5_r, lbph_bullets)

    add_speaker_note(
        s5,
        "The camera first checks whether one face is visible. The application prepares that face and compares it with the employee's "
        "enrolment samples using OpenCV's LBPH recognizer. A configured threshold decides whether the closest match can continue to the "
        "attendance checks. This is a practical local matching step, not proof of identity or a measured accuracy guarantee."
    )

    # =======================================================================
    # SLIDE 6: ATTENDANCE ENGINE & BUSINESS RULES
    # =======================================================================
    print("[Slide 06/12] Creating Attendance Engine & Business Rules...")
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, 6, "BUSINESS DOMAIN RULES", "Attendance Engine: Shift Rules, Cooldown & Audit Logging", "Automating punctuality classification, late minute arithmetic, anti-duplicate cooldown, and failure auditing")

    card_w3 = 3.65
    gap3 = 0.35

    # Card 1: Shift & Grace
    add_card(s6, 0.8, 1.45, card_w3, 5.5)
    tb_c1 = s6.shapes.add_textbox(Inches(0.95), Inches(1.6), Inches(card_w3 - 0.3), Inches(5.1))
    tf_c1 = tb_c1.text_frame
    tf_c1.word_wrap = True
    p_c1_h = tf_c1.paragraphs[0]
    p_c1_h.text = "⏰ Shift Punctuality Rules"
    p_c1_h.font.name = "Georgia"
    p_c1_h.font.size = Pt(13.5)
    p_c1_h.font.bold = True
    p_c1_h.font.color.rgb = C_DEEP_NAVY
    p_c1_h.space_after = Pt(8)

    c1_bullets = [
        ("Shift begins:", "The configured workday starts at 08:30."),
        ("Arrival grace:", "A check-in by 08:45 is marked ON_TIME."),
        ("Late arrival:", "A later check-in is marked LATE and the record shows minutes after the scheduled start."),
        ("Review:", "Administrators can see the attendance status and times in the reports.")
    ]
    add_bullet_points(tf_c1, c1_bullets)

    # Card 2: Cooldown & Work Hours
    add_card(s6, 0.8 + card_w3 + gap3, 1.45, card_w3, 5.5)
    tb_c2 = s6.shapes.add_textbox(Inches(0.95 + card_w3 + gap3), Inches(1.6), Inches(card_w3 - 0.3), Inches(5.1))
    tf_c2 = tb_c2.text_frame
    tf_c2.word_wrap = True
    p_c2_h = tf_c2.paragraphs[0]
    p_c2_h.text = "⏱️ Lunch Break & Work Hours"
    p_c2_h.font.name = "Georgia"
    p_c2_h.font.size = Pt(13.5)
    p_c2_h.font.bold = True
    p_c2_h.font.color.rgb = C_ROYAL_BLUE
    p_c2_h.space_after = Pt(8)

    c2_bullets = [
        ("Live scan gate:", "One attendance attempt per continuous face appearance; step out of view for two seconds to re-arm."),
        ("Attendance cooldown:", "A separate five-minute limit blocks events that are too close together."),
        ("Clear message:", "The terminal tells the operator why the scan was not recorded."),
        ("Effective duration:", "The 08:30–17:30 shift spans nine hours; an assumed 12:00–13:00 lunch leaves eight work hours."),
        ("Partial overlap:", "Only the time overlapping lunch is subtracted; the break setting is in config.py."),
        ("Daily record:", "SMART_AUTO uses a later face appearance for check-out. New dates start new records; history is retained.")
    ]
    add_bullet_points(tf_c2, c2_bullets)

    # Card 3: Audit Logging
    add_card(s6, 0.8 + (card_w3 + gap3) * 2, 1.45, card_w3, 5.5)
    tb_c3 = s6.shapes.add_textbox(Inches(0.95 + (card_w3 + gap3) * 2), Inches(1.6), Inches(card_w3 - 0.3), Inches(5.1))
    tf_c3 = tb_c3.text_frame
    tf_c3.word_wrap = True
    p_c3_h = tf_c3.paragraphs[0]
    p_c3_h.text = "📋 Security Audit Logging"
    p_c3_h.font.name = "Georgia"
    p_c3_h.font.size = Pt(13.5)
    p_c3_h.font.bold = True
    p_c3_h.font.color.rgb = C_GREEN
    p_c3_h.space_after = Pt(8)

    c3_bullets = [
        ("Scan history:", "Accepted and rejected attempts are saved for operational review."),
        ("Reason for rejection:", "The history distinguishes no face, multiple faces, unknown matches, and repeat-scan blocks."),
        ("Context:", "Each entry includes its time, scan source, and available recognition details."),
        ("Review:", "Administrators can use this history to investigate scan problems.")
    ]
    add_bullet_points(tf_c3, c3_bullets)

    add_speaker_note(
        s6,
        "The configured shift starts at 08:30, and arrivals through 08:45 are marked on time. "
        "A later arrival is marked late. SMART_AUTO starts the daily record on the first accepted scan and records check-out on a later one. "
        "Each continuous face appearance is processed once, and the live gate re-arms after two seconds out of view. "
        "A separate five-minute attendance cooldown remains in place. "
        "The nine-hour shift assumes a 12:00–13:00 lunch break, leaving eight effective work hours; only overlapping break time is deducted."
    )

    # =======================================================================
    # SLIDE 7: UI SHOWCASE - EMPLOYEE & ENROLMENT
    # =======================================================================
    print("[Slide 07/12] Creating UI Showcase: Employee Management & Enrolment...")
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, 7, "USER INTERFACE SHOWCASE", "Employee Profile Management & Biometric Facial Enrolment", "Responsive desktop interfaces for organizational CRUD operations and multi-sample facial training")

    # Left Container: Employee Management
    add_card(s7, 0.8, 1.45, 5.6, 5.5)
    t_s7_l = s7.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.2), Inches(1.4))
    tf_s7_l = t_s7_l.text_frame
    tf_s7_l.word_wrap = True
    p7_lh = tf_s7_l.paragraphs[0]
    p7_lh.text = "👥 Employee Lifecycle Management"
    p7_lh.font.name = "Georgia"
    p7_lh.font.size = Pt(13)
    p7_lh.font.bold = True
    p7_lh.font.color.rgb = C_DEEP_NAVY

    p7_lt = tf_s7_l.add_paragraph()
    p7_lt.text = "Treeview data table, department filtering, multi-field regex validation, and destructive action askyesno confirmations."
    p7_lt.font.name = "Calibri"
    p7_lt.font.size = Pt(10)
    p7_lt.font.color.rgb = C_SLATE

    add_image_or_placeholder(s7, 1.0, 2.9, 5.2, 3.8, "fig6_2.png", "Figure 6.2: Employee Management CRUD View")

    # Right Container: Face Enrolment
    add_card(s7, 6.8, 1.45, 5.7, 5.5)
    t_s7_r = s7.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(1.4))
    tf_s7_r = t_s7_r.text_frame
    tf_s7_r.word_wrap = True
    p7_rh = tf_s7_r.paragraphs[0]
    p7_rh.text = "📷 Guided 15-Sample Facial Enrolment"
    p7_rh.font.name = "Georgia"
    p7_rh.font.size = Pt(13)
    p7_rh.font.bold = True
    p7_rh.font.color.rgb = C_ROYAL_BLUE

    p7_rt = tf_s7_r.add_paragraph()
    p7_rt.text = "Three guided poses, widened profile crops, 200x200 normalization, and LBPH model retraining."
    p7_rt.font.name = "Calibri"
    p7_rt.font.size = Pt(10)
    p7_rt.font.color.rgb = C_SLATE

    add_image_or_placeholder(s7, 7.0, 2.9, 5.3, 3.8, "fig6_4.png", "Figure 6.4: Facial Biometric Enrolment View")

    add_speaker_note(
        s7,
        "Slide 7 showcases two core administrative interfaces. On the left is the Employee Management module. "
        "It provides full CRUD capabilities linked to departments via foreign keys. Every input is guarded by DataValidator, "
        "and destructive actions like deleting an employee require explicit confirmation dialogs. "
        "On the right is the Facial Enrolment interface. When registering a new employee, the system streams live camera frames, "
        "verifies single-face alignment, captures 15 200x200 grayscale samples across three guided poses, widening side-profile crops "
        "to retain useful face context, and triggers an automated retraining routine that serializes the LBPH model to 'data/lbph_model.yml'. "
        "The header's User guide button provides an in-app workflow walkthrough. The dashboard also surfaces local date and time and supports "
        "switching the interface between light and dark themes. Clock/date and header action controls occupy separate rows "
        "so they remain readable without colliding when the content area is narrow."
    )

    # =======================================================================
    # SLIDE 8: UI SHOWCASE - ATTENDANCE TERMINAL
    # =======================================================================
    print("[Slide 08/12] Creating UI Showcase: Attendance Terminal...")
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, 8, "USER INTERFACE SHOWCASE", "Dual-Modality Attendance Terminal & Security Diagnostics", "Real-time webcam verification paired with offline static image benchmark testing")

    # Left Container: Live Webcam Terminal
    add_card(s8, 0.8, 1.45, 5.6, 5.5)
    t_s8_l = s8.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.2), Inches(1.4))
    tf_s8_l = t_s8_l.text_frame
    tf_s8_l.word_wrap = True
    p8_lh = tf_s8_l.paragraphs[0]
    p8_lh.text = "📹 Live Video Attendance Terminal"
    p8_lh.font.name = "Georgia"
    p8_lh.font.size = Pt(13)
    p8_lh.font.bold = True
    p8_lh.font.color.rgb = C_GREEN

    p8_lt = tf_s8_l.add_paragraph()
    p8_lt.text = "Live recognition with a success dialog for confirmed check-in/out, showing the recorded time and attendance details."
    p8_lt.font.name = "Calibri"
    p8_lt.font.size = Pt(10)
    p8_lt.font.color.rgb = C_SLATE

    add_image_or_placeholder(s8, 1.0, 2.9, 5.2, 3.8, "fig6_5.png", "Figure 6.5: Live Webcam Attendance Terminal")

    # Right Container: Static Benchmark Mode
    add_card(s8, 6.8, 1.45, 5.7, 5.5)
    t_s8_r = s8.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(1.4))
    tf_s8_r = t_s8_r.text_frame
    tf_s8_r.word_wrap = True
    p8_rh = tf_s8_r.paragraphs[0]
    p8_rh.text = "🧪 Static Image Test & No-Face Rejection"
    p8_rh.font.name = "Georgia"
    p8_rh.font.size = Pt(13)
    p8_rh.font.bold = True
    p8_rh.font.color.rgb = C_RED

    p8_rt = tf_s8_r.add_paragraph()
    p8_rt.text = "Allows camera-free testing; this example shows a blank image rejected as FAILED_NO_FACE."
    p8_rt.font.name = "Calibri"
    p8_rt.font.size = Pt(10)
    p8_rt.font.color.rgb = C_SLATE

    add_image_or_placeholder(s8, 7.0, 2.9, 5.3, 3.8, "fig6_6.png", "Figure 6.6: Static Image No-Face Rejection View")

    add_speaker_note(
        s8,
        "In Slide 8, we present the attendance tracking interfaces. "
        "On the left is the live webcam terminal. It guides the operator through a face scan, applies the attendance rules, and shows "
        "the result. Successful check-ins and check-outs also open a confirmation dialog with the recorded time and attendance details. "
        "On the right is a crucial engineering highlight: our Static Image Benchmark Tester. "
        "This mode allows an operator to check how the system responds to a selected image without starting the webcam. "
        "Recognition performance still requires evaluation with a documented, consented benchmark set."
    )

    # =======================================================================
    # SLIDE 9: LIVE DEMO WORKFLOW
    # =======================================================================
    print("[Slide 09/12] Creating Live Demo Workflow...")
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, 9, "EXAMINATION DEMONSTRATION", "Live Demonstration Workflow: Step-by-Step Defense Trace", "Deterministic 3-scenario walkthrough: Normal check-in -> Validation boundary -> Security intruder handling")

    card_w_d = 3.65
    gap_d = 0.35

    # Demo 1: Normal Check-In
    add_card(s9, 0.8, 1.45, card_w_d, 5.5)
    tb_d1 = s9.shapes.add_textbox(Inches(0.95), Inches(1.6), Inches(card_w_d - 0.3), Inches(5.1))
    tf_d1 = tb_d1.text_frame
    tf_d1.word_wrap = True
    p_d1 = tf_d1.paragraphs[0]
    p_d1.text = "Scenario 1: Normal Check-In\nEnrolled Employee Scan"
    p_d1.font.name = "Georgia"
    p_d1.font.size = Pt(13)
    p_d1.font.bold = True
    p_d1.font.color.rgb = C_GREEN
    p_d1.space_after = Pt(8)

    d1_steps = [
        ("Input:", "An enrolled employee faces the webcam."),
        ("Check:", "The application looks for one face and compares it with the employee's enrolment samples."),
        ("Attendance:", "If the match is accepted, the configured shift and repeat-scan rules are applied."),
        ("Outcome:", "A successful check-in or check-out is saved and confirmed on screen.")
    ]
    add_bullet_points(tf_d1, d1_steps)

    # Demo 2: Validation Error
    add_card(s9, 0.8 + card_w_d + gap_d, 1.45, card_w_d, 5.5)
    tb_d2 = s9.shapes.add_textbox(Inches(0.95 + card_w_d + gap_d), Inches(1.6), Inches(card_w_d - 0.3), Inches(5.1))
    tf_d2 = tb_d2.text_frame
    tf_d2.word_wrap = True
    p_d2 = tf_d2.paragraphs[0]
    p_d2.text = "Scenario 2: Employee CSV Import\nValidated Bulk Update"
    p_d2.font.name = "Georgia"
    p_d2.font.size = Pt(13)
    p_d2.font.bold = True
    p_d2.font.color.rgb = C_AMBER
    p_d2.space_after = Pt(8)

    d2_steps = [
        ("Input:", "The administrator selects the supplied import.csv file."),
        ("Check:", "The importer validates the exact filename, required columns, departments, and employee fields."),
        ("Update:", "New employee codes are inserted; existing codes update their profiles."),
        ("Outcome:", "Invalid rows are reported, the list refreshes, and Face Enrolment opens for the next step.")
    ]
    add_bullet_points(tf_d2, d2_steps)

    # Demo 3: Intruder Rejection
    add_card(s9, 0.8 + (card_w_d + gap_d) * 2, 1.45, card_w_d, 5.5)
    tb_d3 = s9.shapes.add_textbox(Inches(0.95 + (card_w_d + gap_d) * 2), Inches(1.6), Inches(card_w_d - 0.3), Inches(5.1))
    tf_d3 = tb_d3.text_frame
    tf_d3.word_wrap = True
    p_d3 = tf_d3.paragraphs[0]
    p_d3.text = "Scenario 3: Intruder Rejection\nUnregistered Subject"
    p_d3.font.name = "Georgia"
    p_d3.font.size = Pt(13)
    p_d3.font.bold = True
    p_d3.font.color.rgb = C_RED
    p_d3.space_after = Pt(8)

    d3_steps = [
        ("Input:", "A person whose face is not enrolled attempts a scan."),
        ("Check:", "The application compares the scan with enrolled samples."),
        ("Safeguard:", "If no acceptable match is found, the attempt is rejected and no attendance is recorded."),
        ("Outcome:", "The terminal explains the result and keeps the failed attempt in scan history.")
    ]
    add_bullet_points(tf_d3, d3_steps)

    add_speaker_note(
        s9,
        "Slide 9 outlines a practical three-part demonstration, including importing and validating employee data from the supplied CSV template. "
        "Scenario 1 follows an enrolled employee from a successful scan to the on-screen check-in or check-out confirmation. "
        "Scenario 2 imports the supplied CSV template. New employee codes are inserted, existing codes are updated, and invalid rows are reported without stopping valid rows. "
        "Scenario 3 shows that an unknown face is rejected, is not recorded as attendance, and remains in scan history."
    )

    # =======================================================================
    # SLIDE 10: TEST RESULTS & OPERATIONAL SCAN OUTCOMES
    # =======================================================================
    print("[Slide 10/12] Creating Test Results & Operational Scan Outcomes...")
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, 10, "VERIFICATION & DIAGNOSTICS", "Test Results & Recognition Outcome Status", "Verified run: 45 tests, 41 passed, 4 optional image tests skipped, 0 failures")

    # Left Container: Unit Testing
    add_card(s10, 0.8, 1.45, 5.6, 5.5)
    tb_s10_l = s10.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.2), Inches(5.1))
    tf_s10_l = tb_s10_l.text_frame
    tf_s10_l.word_wrap = True
    p10_lh = tf_s10_l.paragraphs[0]
    p10_lh.text = "🧪 Automated Test Suite: 43 Tests"
    p10_lh.font.name = "Georgia"
    p10_lh.font.size = Pt(14)
    p10_lh.font.bold = True
    p10_lh.font.color.rgb = C_GREEN
    p10_lh.space_after = Pt(6)

    tc_highlights = [
        ("Verified unittest run:", "45 discovered: 41 passed, 4 skipped, and 0 failed.", C_GREEN),
        ("Live scan gate:", "One live attempt per face appearance; re-arms after two seconds out of view.", C_GREEN),
        ("Business and data rules:", "Database integrity, domain validation, attendance boundaries, cooldown, checkout, and CSV export passed.", C_GREEN),
        ("Face pipeline:", "Empty-frame handling passed. Four image-dependent checks were skipped because optional images were unavailable.", C_GREEN),
        ("UI and startup:",         "Bootstrap preservation, profile capture bounds, attendance confirmation content, report formatting, and retraining CLI tests passed.", C_GREEN),
        ("CSV import:", "Filename, department mapping, employee insert/update, duplicate email handling, and header validation tests passed.", C_GREEN)
    ]
    add_bullet_points(tf_s10_l, tc_highlights)

    # Right Container: Biometric Evaluation
    add_card(s10, 6.8, 1.45, 5.7, 5.5)
    tb_s10_r = s10.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf_s10_r = tb_s10_r.text_frame
    tf_s10_r.word_wrap = True
    p10_rh = tf_s10_r.paragraphs[0]
    p10_rh.text = "📈 Face Benchmark Evidence"
    p10_rh.font.name = "Georgia"
    p10_rh.font.size = Pt(14)
    p10_rh.font.bold = True
    p10_rh.font.color.rgb = C_ROYAL_BLUE
    p10_rh.space_after = Pt(6)

    acc_highlights = [
        ("Verified in current tests:", "Empty-frame handling passed.", C_GREEN),
        ("Optional tests skipped:", "Blank, enrolled-face, multi-face, and unknown-face image tests need benchmark files that are not present.", C_AMBER),
        ("Not measured:", "True-match rate, false-acceptance rate, and image-based inference latency.", C_ROYAL_BLUE),
        ("Metric limitation:", "Logged success shares are operational outcomes, not model accuracy; a labeled benchmark is required.", C_ROYAL_BLUE)
    ]
    add_bullet_points(tf_s10_r, acc_highlights)

    add_speaker_note(
        s10,
        "In Slide 10, we examine our verification metrics. "
        "Our automated test suite executed in 'tests/test_suite.py' discovered 38 test cases. The latest run passed 34 tests, "
        "skipped four optional image-benchmark tests because their files were not present, and reported zero failures. "
        "The empty-frame detection check passed. The optional blank-image, enrolled-face, multi-face, and unknown-face tests were skipped "
        "because their image assets are not present. Therefore, true-match rate, false-acceptance rate, and inference latency have not been "
        "measured by this test run and are not presented as empirical results."
    )

    # =======================================================================
    # SLIDE 11: CODE-TRACE CHEAT SHEET
    # =======================================================================
    print("[Slide 11/12] Creating Code-Trace Cheat Sheet...")
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, 11, "OPERATOR WALKTHROUGH", "From a Face Scan to an Attendance Record", "What the employee and administrator see during a normal scan")

    add_card(s11, 0.8, 1.45, 11.7, 5.5)
    tb_s11 = s11.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(11.3), Inches(5.2))
    tf_s11 = tb_s11.text_frame
    tf_s11.word_wrap = True

    p11_h = tf_s11.paragraphs[0]
    p11_h.text = "🔍 The scan and attendance flow"
    p11_h.font.name = "Georgia"
    p11_h.font.size = Pt(13.5)
    p11_h.font.bold = True
    p11_h.font.color.rgb = C_DEEP_NAVY
    p11_h.space_after = Pt(6)

    trace_steps = [
        ("1. Prepare:", "The camera checks that one face is visible."),
        ("2. Compare:", "The application compares the face with samples collected during enrolment."),
        ("3. Apply rules:", "A successful match proceeds through shift and repeat-scan checks."),
        ("4. Save:", "The first accepted scan opens the day's record; a later scan can complete it as check-out."),
        ("5. Confirm:", "The terminal confirms successful attendance or explains why the scan was not recorded."),
        ("6. Review:", "Administrators can see attendance records and scan history in their respective screens.")
    ]
    add_bullet_points(tf_s11, trace_steps)

    add_speaker_note(
        s11,
        "This slide describes the workflow in the same order an operator experiences it: the camera checks for one face, compares it "
        "with enrolment samples, applies the attendance rules, saves accepted attendance, and shows a clear result. Administrators "
        "can then review the attendance record and the separate scan history."
    )

    # =======================================================================
    # SLIDE 12: CONCLUSION, LIMITATIONS & Q&A
    # =======================================================================
    print("[Slide 12/12] Creating Conclusion & Q&A Slide...")
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, 12, "SUMMARY & FUTURE ENHANCEMENTS", "Project Conclusion, Technical Limitations & Defense Q&A", "Fulfilling Topic 29 requirements, identifying computer vision constraints, and future roadmap")

    # Left Card: Summary of Achievements
    add_card(s12, 0.8, 1.45, 5.6, 5.5)
    tb_s12_l = s12.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.2), Inches(5.1))
    tf_s12_l = tb_s12_l.text_frame
    tf_s12_l.word_wrap = True
    p12_lh = tf_s12_l.paragraphs[0]
    p12_lh.text = "🏆 Project Achievements"
    p12_lh.font.name = "Georgia"
    p12_lh.font.size = Pt(14)
    p12_lh.font.bold = True
    p12_lh.font.color.rgb = C_GREEN
    p12_lh.space_after = Pt(6)

    achieve_bullets = [
        ("Full Relational HRM System:", "Delivered complete employee and department management with foreign key RESTRICT constraints and input validation dialogs.", C_GREEN),
        ("Face attendance:", "Uses a local face detector and LBPH comparison, with live-camera and static-image scan options.", C_GREEN),
        ("Enterprise Shift Policy:", "Automated 08:30 shift rules, 15m grace window, minute-level late tracking, 5m anti-spam cooldown, and CSV exports.", C_GREEN),
        ("Windows application:", "Packaged as a standalone .exe; project data is kept in the adjacent data folder.", C_GREEN)
    ]
    add_bullet_points(tf_s12_l, achieve_bullets)

    # Right Card: Constraints & Roadmap
    add_card(s12, 6.8, 1.45, 5.7, 5.5)
    tb_s12_r = s12.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf_s12_r = tb_s12_r.text_frame
    tf_s12_r.word_wrap = True
    p12_rh = tf_s12_r.paragraphs[0]
    p12_rh.text = "🚀 Limitations & Future Roadmap"
    p12_rh.font.name = "Georgia"
    p12_rh.font.size = Pt(14)
    p12_rh.font.bold = True
    p12_rh.font.color.rgb = C_ROYAL_BLUE
    p12_rh.space_after = Pt(6)

    future_bullets = [
        ("Recognition limits:", "Lighting, camera position, head angle, and enrolment quality can affect results.", C_ROYAL_BLUE),
        ("Recognition research:", "Compare newer face-recognition methods using a documented, consented test set.", C_ROYAL_BLUE),
        ("Possible extension:", "Explore liveness checks as a separate future improvement; they are not currently provided.", C_ROYAL_BLUE),
        ("Possible HR extension:", "Explore connecting reviewed attendance records to payroll after requirements are defined.", C_ROYAL_BLUE)
    ]
    add_bullet_points(tf_s12_r, future_bullets)

    # Thank you footer pill
    ty_banner = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.55))
    set_shape_flat_color(ty_banner, C_DEEP_NAVY, C_ROYAL_BLUE, border_width_pt=1)
    tf_ty = ty_banner.text_frame
    p_ty = tf_ty.paragraphs[0]
    p_ty.alignment = PP_ALIGN.CENTER
    p_ty.text = f"THANK YOU FOR YOUR ATTENTION!  •  QUESTIONS & ORAL DEFENSE DISCUSSION  •  {STUDENT_NAME} ({STUDENT_ID})"
    p_ty.font.name = "Georgia"
    p_ty.font.size = Pt(11)
    p_ty.font.bold = True
    p_ty.font.color.rgb = RGBColor(254, 240, 138)

    add_speaker_note(
        s12,
        "In conclusion, this project satisfies all academic and practical requirements of Topic 29 for course IIT3241. "
        "The project brings together employee and department records, face enrolment, attendance rules, scan history, reports, and a standalone executable. "
        "Recognition results can vary with lighting, camera position, head angle, and enrolment quality. Accuracy and latency have not been "
        "measured on an independent benchmark set. Liveness checks remain a possible future improvement, not a current feature. "
        "Thank you, committee members and Nguyen Viet Hung, for your time and guidance. I welcome your questions."
    )

    # -----------------------------------------------------------------------
    # SAVE PRESENTATION
    # -----------------------------------------------------------------------
    os.makedirs(DOCS_DIR, exist_ok=True)
    prs.save(PPTX_OUTPUT)
    print(f"\n[SUCCESS] Final 12-Slide 16:9 Presentation Deck generated successfully!")
    print(f"File Location: {os.path.abspath(PPTX_OUTPUT)}")
    print(f"File Size: {os.path.getsize(PPTX_OUTPUT):,} bytes")
    print("=" * 75)

if __name__ == "__main__":
    generate_powerpoint_presentation()
