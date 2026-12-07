"""
=============================================================================
EAST ASIA UNIVERSITY OF TECHNOLOGY (EAUT)
FACULTY OF INTERNATIONAL TRAINING & COOPERATION
Course: Programming with Python (IIT3241) - Exam Code: CSPY01
Topic 29: Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Student: PHÙNG TUẤN KIỆT - Student ID: 20232355 - Class: DCIT.14.3
Instructor: NGUYỄN VIẾT HÙNG

Script: make_docx.py
Description: Opens the existing 'Individual Report Template.docx' cover template,
             preserves Page 1 intact, injects an automated Table of Contents (F9 refresh),
             and appends a comprehensive academic report in Times New Roman,
             saving the finalized document to 'docs/PhungTuanKiet_20232355_Report.docx'.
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

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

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
DOCS_DIR = os.path.dirname(BASE_DIR)
TEMPLATE_CANDIDATES = [
    os.path.join(BASE_DIR, "Individual Report Template.docx"),
    os.path.join(BASE_DIR, "KTHP", "Individual Report Template.docx"),
    "Individual Report Template.docx"
]
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
DOCX_OUTPUT = os.path.join(DOCS_DIR, "PhungTuanKiet_20232355_Report.docx")

# Color Palette
COLOR_NAVY = RGBColor(31, 78, 121)       # #1F4E79 (Headings, Headers)
COLOR_BLUE = RGBColor(37, 99, 235)       # #2563EB (Subheadings)
COLOR_DARK = RGBColor(30, 41, 59)        # #1E293B (Body Text)
COLOR_MUTED = RGBColor(100, 116, 139)    # #64748B (Captions, Footers)
COLOR_BORDER = "CBD5E1"                  # Slate 300 for table borders

# ---------------------------------------------------------------------------
# STYLING & XML HELPER FUNCTIONS
# ---------------------------------------------------------------------------
def ensure_heading_styles(doc):
    """
    Ensures Heading 1, Heading 2, Heading 3 exist in doc.styles and possess
    correct outline levels so Word's native TOC field recognizes them.
    """
    styles = doc.styles
    heading_specs = [
        (1, "Heading 1", "Heading1", 0, 14, True, COLOR_NAVY, 14, 6),
        (2, "Heading 2", "Heading2", 1, 13, True, COLOR_BLUE, 10, 4),
        (3, "Heading 3", "Heading3", 2, 12, True, RGBColor(51, 65, 85), 8, 2),
    ]

    for level, style_name, style_id, outline_lvl, font_size, is_bold, color, sp_before, sp_after in heading_specs:
        try:
            s = styles[style_name]
        except KeyError:
            s = styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
            s._element.set(qn('w:styleId'), style_id)
            name_elem = s._element.find(qn('w:name'))
            if name_elem is not None:
                name_elem.set(qn('w:val'), f'heading {level}')

        # Configure Font
        s.font.name = "Times New Roman"
        s.font.size = Pt(font_size)
        s.font.bold = is_bold
        s.font.color.rgb = color

        # Configure Paragraph Format
        s.paragraph_format.space_before = Pt(sp_before)
        s.paragraph_format.space_after = Pt(sp_after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

        # Ensure the heading style uses its matching Word outline level.
        pPr = s._element.get_or_add_pPr()
        outline = pPr.find(qn('w:outlineLvl'))
        if outline is None:
            outline = OxmlElement('w:outlineLvl')
            pPr.append(outline)
        outline.set(qn('w:val'), str(outline_lvl))

def set_cell_background(cell, hex_color):
    """Sets background shading of a docx table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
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

def set_table_borders(table, color="CBD5E1"):
    """Applies subtle borders to a table."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_styled_heading(doc, text, level):
    """Adds a styled heading adhering to academic typography."""
    h = doc.add_heading(text, level=level)
    h.paragraph_format.keep_with_next = True
    h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for r in h.runs:
        r.font.name = "Times New Roman"
        if level == 1:
            r.font.size = Pt(14)
            r.font.bold = True
            r.font.color.rgb = COLOR_NAVY
            h.paragraph_format.space_before = Pt(14)
            h.paragraph_format.space_after = Pt(6)
        elif level == 2:
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = COLOR_BLUE
            h.paragraph_format.space_before = Pt(10)
            h.paragraph_format.space_after = Pt(4)
        elif level == 3:
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = RGBColor(51, 65, 85)
            h.paragraph_format.space_before = Pt(8)
            h.paragraph_format.space_after = Pt(2)
    return h


def add_page_number_footer(section):
    """Restart page numbering at one and center a PAGE field in the footer."""
    section.footer.is_linked_to_previous = False
    footer_paragraph = section.footer.paragraphs[0]
    footer_paragraph.clear()
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = footer_paragraph.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    field_begin = OxmlElement("w:fldChar")
    field_begin.set(qn("w:fldCharType"), "begin")
    field_code = OxmlElement("w:instrText")
    field_code.set(qn("xml:space"), "preserve")
    field_code.text = " PAGE "
    field_separate = OxmlElement("w:fldChar")
    field_separate.set(qn("w:fldCharType"), "separate")
    field_end = OxmlElement("w:fldChar")
    field_end.set(qn("w:fldCharType"), "end")
    run._r.extend((field_begin, field_code, field_separate))

    result_run = footer_paragraph.add_run("1")
    result_run.font.name = "Times New Roman"
    result_run.font.size = Pt(12)
    result_run._r.addnext(field_end)

    section_properties = section._sectPr
    page_numbering = section_properties.find(qn("w:pgNumType"))
    if page_numbering is None:
        page_numbering = OxmlElement("w:pgNumType")
        columns = section_properties.find(qn("w:cols"))
        if columns is None:
            section_properties.append(page_numbering)
        else:
            columns.addprevious(page_numbering)
    page_numbering.set(qn("w:start"), "1")


def set_paragraph_text(paragraph, text):
    """Replace paragraph text while preserving the first existing run's styling."""
    runs = paragraph.runs
    run_index = next((index for index, item in enumerate(runs) if item.text), None)
    if run_index is None:
        paragraph.add_run(text)
        return

    runs[run_index].text = text
    for index, run in enumerate(runs):
        if index != run_index:
            run.text = ""


def add_hyperlink(paragraph, text, url):
    """Adds a clickable external hyperlink with report typography."""
    relationship_id = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)

    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:ascii"), "Times New Roman")
    fonts.set(qn("w:hAnsi"), "Times New Roman")
    properties.append(fonts)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "22")
    properties.append(size)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)

    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def translate_cover(doc):
    """Populate and translate the supplied cover while retaining its layout."""
    cover_paragraphs = {
        0: "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á (EAUT)",
        1: "KHOA ĐÀO TẠO QUỐC TẾ VÀ HỢP TÁC",
        7: "BÁO CÁO ĐỒ ÁN CUỐI KỲ",
        9: "MÔN HỌC: Lập trình với Python (IIT3241)",
        10: f"MÃ ĐỀ: {EXAM_CODE}",
        11: "ĐỀ TÀI: Phát triển phần mềm quản lý nhân sự tích hợp điểm danh bằng nhận diện khuôn mặt",
        12: f"LỚP: {STUDENT_CLASS}",
        29: "Bắc Ninh - 2026",
    }
    if len(doc.paragraphs) <= max(cover_paragraphs) or not doc.tables or len(doc.tables[0].rows) < 4:
        raise ValueError("The report cover template does not have the expected layout.")

    for index, text in cover_paragraphs.items():
        set_paragraph_text(doc.paragraphs[index], text)

    cover_values = (
        ("Giảng viên hướng dẫn:", INSTRUCTOR),
        ("Sinh viên:", STUDENT_NAME),
        ("Mã sinh viên:", STUDENT_ID),
        ("Lớp:", STUDENT_CLASS),
    )
    for row, (label, value) in zip(doc.tables[0].rows, cover_values):
        set_paragraph_text(row.cells[0].paragraphs[0], label)
        set_paragraph_text(row.cells[1].paragraphs[0], value)


def add_body_paragraph(doc, text, bold_prefix=None, space_after=6, italic_suffix=None):
    """Adds a standard body paragraph in Times New Roman 12pt, 1.5 line spacing."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(15, 23, 42)

    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    r_text.font.color.rgb = COLOR_DARK

    if italic_suffix:
        r_suf = p.add_run(italic_suffix)
        r_suf.font.name = "Times New Roman"
        r_suf.font.size = Pt(11.5)
        r_suf.font.italic = True
        r_suf.font.color.rgb = COLOR_MUTED

    return p

def add_bullet_item(doc, text, bold_title=None):
    """Adds an indented bullet point with academic formatting without relying on missing template styles."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    
    r_bullet = p.add_run("•  ")
    r_bullet.font.name = "Times New Roman"
    r_bullet.font.size = Pt(11.5)
    r_bullet.font.bold = True
    r_bullet.font.color.rgb = COLOR_NAVY

    if bold_title:
        r_bold = p.add_run(bold_title)
        if not bold_title.endswith(" "):
            r_bold.text += " "
        r_bold.font.name = "Times New Roman"
        r_bold.font.size = Pt(11.5)
        r_bold.font.bold = True
        r_bold.font.color.rgb = RGBColor(30, 41, 59)

    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(11.5)
    r_text.font.color.rgb = COLOR_DARK
    return p

def add_code_block(doc, code_str):
    """Renders a code block in a shaded box with monospace font."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F1F5F9")  # Soft slate gray
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)

    # Border: subtle left accent line
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/>'
        f'<w:left w:val="single" w:sz="18" w:space="0" w:color="2563EB"/>'
        f'<w:bottom w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_str.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(15, 23, 42)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(4)

def add_table_data(doc, headers, rows, col_widths=None, table_title=None):
    """Creates a beautifully shaded academic table with standard borders."""
    if table_title:
        p_title = doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(3)
        p_title.paragraph_format.keep_with_next = True
        r_t = p_title.add_run(table_title)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(10.5)
        r_t.font.bold = True
        r_t.font.color.rgb = COLOR_NAVY

    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color="CBD5E1")

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], "1F4E79")  # Navy blue header
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=140, right=140)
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
            set_cell_margins(row_cells[col_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[col_idx].paragraphs[0]
            # Center if short or status, else Left
            val_str = str(cell_value).strip()
            if len(val_str) <= 8 or val_str in ("PASS", "FAIL", "ON_TIME", "LATE", "Active", "1.0 pt"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(9.5)
                if val_str == "PASS":
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(22, 101, 52)  # Green
                elif val_str == "FAIL":
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(153, 27, 27)  # Red
                else:
                    r.font.color.rgb = COLOR_DARK

    # Column widths
    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(6)
    return table

def add_screenshot_container(doc, fig_id, fig_title, preferred_filename, width_inches=5.8):
    """
    Auto-inserts screenshot image if found in docs/screenshots/fig6_x.png
    or preferred_filename, otherwise renders a clean boxed border placeholder.
    """
    possible_paths = [
        os.path.join(SCREENSHOTS_DIR, preferred_filename),
        os.path.join(SCREENSHOTS_DIR, f"{fig_id.lower().replace('.', '_').replace(' ', '_')}.png"),
        os.path.join(SCREENSHOTS_DIR, f"fig6_{fig_id.split('.')[-1]}.png"),
        os.path.join(DOCS_DIR, preferred_filename),
        os.path.join(BASE_DIR, "HRM_FacialAttendance", "docs", "screenshots", preferred_filename)
    ]

    img_found = None
    for p in possible_paths:
        if os.path.exists(p) and os.path.isfile(p):
            img_found = p
            break

    if img_found:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(10)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img_found, width=Inches(width_inches))
    else:
        # Render a clean boxed border placeholder table
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        cell = table.cell(0, 0)
        cell.width = Inches(width_inches)
        set_cell_background(cell, "F8FAFC")
        set_cell_margins(cell, top=260, bottom=260, left=180, right=180)

        # Border box
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'<w:left w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'<w:bottom w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'<w:right w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(borders)

        p_ph = cell.paragraphs[0]
        p_ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_ph.paragraph_format.space_before = Pt(6)
        p_ph.paragraph_format.space_after = Pt(6)
        r1 = p_ph.add_run(f"📷 [ SCREENSHOT FRAME: {fig_id} ]\n")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_NAVY
        r2 = p_ph.add_run(f"System View: {fig_title}\n(Target Asset: docs/screenshots/{fig_id.lower().replace('.', '_')}.png)")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(9.5)
        r2.font.italic = True
        r2.font.color.rgb = COLOR_MUTED

    # Caption underneath
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(12)
    r_cap = p_cap.add_run(f"{fig_id}: {fig_title}")
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(10)
    r_cap.font.bold = True
    r_cap.font.italic = True
    r_cap.font.color.rgb = COLOR_NAVY

# ---------------------------------------------------------------------------
# MAIN REPORT BUILDER
# ---------------------------------------------------------------------------
def generate_academic_report():
    print("=" * 75)
    print("EAST ASIA UNIVERSITY OF TECHNOLOGY - FINAL REPORT GENERATOR")
    print(f"Candidate: {STUDENT_NAME} ({STUDENT_ID}) | Class: {STUDENT_CLASS}")
    print(f"Topic: {TOPIC_TITLE}")
    print("=" * 75)

    # 1. Locate and Open Template
    template_path = None
    for p in TEMPLATE_CANDIDATES:
        if os.path.exists(p):
            template_path = p
            break

    if not template_path:
        raise FileNotFoundError(
            "Could not locate 'Individual Report Template.docx'. "
            "Please ensure it is placed in the project root directory."
        )

    print(f"[Step 1] Loading official template: '{template_path}'...")
    doc = Document(template_path)
    translate_cover(doc)
    ensure_heading_styles(doc)
    for paragraph in doc.paragraphs:
        p_pr = paragraph._p.get_or_add_pPr()
        outline = p_pr.find(qn("w:outlineLvl"))
        if outline is not None:
            p_pr.remove(outline)

    update_fields = doc.settings._element.find(qn("w:updateFields"))
    if update_fields is None:
        update_fields = OxmlElement("w:updateFields")
        doc.settings._element.append(update_fields)
    update_fields.set(qn("w:val"), "true")

    print("[Step 2] Preserving the cover and starting page numbering at 1 on the next page...")
    contents_section = doc.add_section(WD_SECTION.NEW_PAGE)
    inherited_page_border = contents_section._sectPr.find(qn("w:pgBorders"))
    if inherited_page_border is not None:
        contents_section._sectPr.remove(inherited_page_border)
    add_page_number_footer(contents_section)

    # -----------------------------------------------------------------------
    # PAGE 2: AUTOMATED TABLE OF CONTENTS & LIST OF FIGURES / TABLES
    # -----------------------------------------------------------------------
    print("[Step 3] Constructing Page 2: Automated Table of Contents XML & Document Summaries...")
    toc_heading = add_styled_heading(doc, "TABLE OF CONTENTS", level=1)
    toc_outline = toc_heading._p.get_or_add_pPr().find(qn("w:outlineLvl"))
    if toc_outline is None:
        toc_outline = OxmlElement("w:outlineLvl")
        toc_heading._p.get_or_add_pPr().append(toc_outline)
    toc_outline.set(qn("w:val"), "9")

    # Word XML Field Code for Dynamic TOC
    toc_p = doc.add_paragraph()
    run = toc_p.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar'); fldChar3.set(qn('w:fldCharType'), 'end')
    for elem in [fldChar1, instrText, fldChar2, fldChar3]:
        run._r.append(elem)

    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(4)
    p_note.paragraph_format.space_after = Pt(12)
    r_note = p_note.add_run("Note: Press Ctrl + A then F9 in Microsoft Word to refresh all page numbers automatically.")
    r_note.font.name = "Times New Roman"
    r_note.font.size = Pt(10)
    r_note.font.italic = True
    r_note.font.color.rgb = COLOR_MUTED

    # List of Figures Summary
    add_styled_heading(doc, "LIST OF FIGURES", level=2)
    figures_summary = [
        ("Figure 6.1", "Main Dashboard with Live Clock and Separate Header Controls"),
        ("Figure 6.2", "Employee Management Module with Relational CRUD & Department Filtering"),
        ("Figure 6.3", "Comprehensive Input Validation & Destructive Action Dialog Popups"),
        ("Figure 6.4", "Guided 15-Sample Facial Biometric Enrolment Pipeline"),
        ("Figure 6.5", "Live Dual-Mode Facial Attendance Terminal with Instant Punctuality Feedback"),
        ("Figure 6.6", "Static Image Test with No-Face Rejection Result"),
        ("Figure 6.7", "Attendance History Management, Punctuality Filtering & CSV Timesheet Export"),
        ("Figure 6.8", "Diagnostic Audit Logging & Quantitative Biometric Error Evaluation"),
        ("Figure 6.9", "Dashboard in Dark Theme"),
    ]
    for fid, ftitle in figures_summary:
        add_bullet_item(doc, f" — {ftitle}", bold_title=fid)

    # List of Tables Summary
    add_styled_heading(doc, "LIST OF TABLES", level=2)
    tables_summary = [
        ("Table 0.1", "Candidate & Project Submission Metadata Record"),
        ("Table 3.1", "Everyday Tasks in the HRM System"),
        ("Table 5.1", "Verified Automated Test Suite Results (45 Tests)"),
        ("Table 5.2", "Biometric Benchmark Availability and Verification Status"),
    ]
    for tid, ttitle in tables_summary:
        add_bullet_item(doc, f" — {ttitle}", bold_title=tid)

    # -----------------------------------------------------------------------
    # PAGE 3+: COMPREHENSIVE ACADEMIC BODY
    # -----------------------------------------------------------------------
    print("[Step 4] Compiling Academic Body: Chapters I to VII...")

    # Candidate & Project Metadata Table
    metadata_heading = add_styled_heading(doc, "PROJECT & SUBMISSION METADATA", level=2)
    metadata_heading.paragraph_format.page_break_before = True
    meta_headers = ["Attribute / Specification", "Official Academic Record"]
    meta_rows = [
        ["Student Full Name", STUDENT_NAME],
        ["Student Identification (ID)", STUDENT_ID],
        ["Academic Class", STUDENT_CLASS],
        ["Course Name & Code", f"{COURSE_NAME} (Exam Code: {EXAM_CODE})"],
        ["Supervising Faculty Instructor", INSTRUCTOR],
        ["Approved Project Topic", TOPIC_TITLE],
        ["Submission Package Name", "PhungTuanKiet_20232355_pythonFinal.zip"],
        ["Core Programming Language", "Python 3.12 (Standard Library, PEP8 Compliant)"],
        ["Computer Vision Framework", "OpenCV Contrib (Haar Cascade + LBPHFaceRecognizer)"],
        ["Embedded Relational Database", "SQLite3 Engine (PRAGMA foreign_keys = ON)"],
        ["Desktop GUI Framework", "Tkinter / Modern Styled ttk Framework"],
    ]
    add_table_data(doc, meta_headers, meta_rows, col_widths=[2.6, 3.9], table_title="Table 0.1: Candidate & Project Submission Metadata Record")

    # -----------------------------------------------------------------------
    # CHAPTER I: PROJECT OVERVIEW & OBJECTIVES
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER I: PROJECT OVERVIEW & OBJECTIVES", level=1)

    add_styled_heading(doc, "1.1 Project Context and Goal", level=2)
    add_body_paragraph(
        doc,
        "This project brings everyday employee administration and attendance recording into one desktop application. An administrator "
        "can maintain employee profiles, collect face samples, and review attendance history. Employees use the camera terminal to "
        "check in and out, while the application saves each completed event in the local database."
    )
    add_body_paragraph(
        doc,
        "Face-based attendance avoids sharing a physical card or touching a reader, but a camera match is not proof by itself. "
        "Lighting, camera placement, face angle, and enrolment quality can affect recognition. For that reason, the application "
        "rejects uncertain scans and keeps a record of the outcome for review."
    )

    add_styled_heading(doc, "1.2 Project Objectives", level=2)
    add_body_paragraph(
        doc,
        "The project focuses on the following practical goals:"
    )
    add_bullet_item(doc, " Keep employee and department information in a local SQLite database, with checks to prevent invalid or duplicate profile details.", bold_title="Employee records:")
    add_bullet_item(doc, " Provide guided face enrolment and a camera-based attendance terminal, with an image mode for testing without a webcam.", bold_title="Face enrolment and attendance:")
    add_bullet_item(doc, " Apply the configured shift start, grace period, check-in/check-out flow, and five-minute repeat-scan limit.", bold_title="Attendance rules:")
    add_bullet_item(doc, " Let staff review attendance history, recognition outcomes, and exportable CSV reports.", bold_title="Review and reporting:")

    add_styled_heading(doc, "1.3 System Boundaries and Operational Constraints", level=2)
    add_body_paragraph(
        doc,
        "The application is intended for local use and demonstration. Its main limits are:"
    )
    add_bullet_item(doc, " Attendance is accepted only when one face is detected and the recognizer accepts the match. These checks reduce common mistakes but do not prevent every form of impersonation.", bold_title="Face matching:")
    add_bullet_item(doc, " Employee data, face samples, and scan records are kept in local project data folders. The application does not send them to a cloud recognition service.", bold_title="Local data:")
    add_bullet_item(doc, " The supplied standalone executable is built for Windows. Running the Python source requires a compatible Python environment and installed dependencies.", bold_title="Deployment:")

    add_styled_heading(doc, "1.4 Target Users and Operational Stakeholders", level=2)
    add_body_paragraph(
        doc,
        "The application's intended users are:"
    )
    add_bullet_item(doc, " Maintains employee profiles, enrolls face samples, reviews scan history, and exports attendance reports.", bold_title="HR administrator:")
    add_bullet_item(doc, " Uses the attendance terminal and checks the confirmation shown after a successful scan.", bold_title="Employee:")
    add_bullet_item(doc, " Reviews attendance totals and late records using the dashboard and report filters.", bold_title="Supervisor:")
    add_bullet_item(doc, " Inspects the source code, runs the test suite, and reviews the documented limitations.", bold_title="Instructor or examiner:")

    # -----------------------------------------------------------------------
    # CHAPTER II: THEORETICAL BASIS & ARCHITECTURE
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER II: THEORETICAL BASIS & ARCHITECTURE", level=1)

    add_styled_heading(doc, "2.1 How the Application Is Organized", level=2)
    add_body_paragraph(
        doc,
        "The application is split into three parts so each has a clear job. The interface handles screens and user actions. Services "
        "apply attendance, face-recognition, and validation rules. Repositories read and update SQLite data. This makes the main flow "
        "easier to follow and keeps database operations out of the screen code:"
    )
    add_bullet_item(doc, " Tkinter screens show the dashboard, employee directory, face enrolment, attendance terminal, and reports.", bold_title="1. Interface:")
    add_bullet_item(doc, " Services check employee input, compare face samples, apply attendance rules, and prepare CSV exports.", bold_title="2. Application rules:")
    add_bullet_item(doc, " Repositories save and retrieve departments, employees, attendance, and recognition history in SQLite.", bold_title="3. Local data:")

    add_styled_heading(doc, "2.2 Keeping the Camera Preview Responsive", level=2)
    add_body_paragraph(
        doc,
        "Tkinter needs to keep processing window events while the camera is running. The application schedules camera updates through "
        "Tkinter's event loop rather than waiting in a blocking loop, so buttons and status messages remain available while frames are "
        "shown. When a camera cannot be opened, the interface reports the problem instead of recording a scan."
    )

    add_styled_heading(doc, "2.3 Face Detection in the Camera Preview", level=2)
    add_body_paragraph(
        doc,
        "OpenCV's Haar Cascade detector scans the camera frame or selected image and marks where a face appears. The application also "
        "checks profile views during guided enrolment, which helps when a person turns slightly left or right. If it finds no face, the "
        "operator can adjust position or lighting; if it finds more than one, the attendance scan is rejected."
    )
    add_body_paragraph(
        doc,
        "Detection is one part of the workflow, not proof of identity. After a single face is located, the program prepares it for "
        "comparison with the enrolled samples."
    )

    add_styled_heading(doc, "2.4 Comparing a Face with Enrolled Samples", level=2)
    add_body_paragraph(
        doc,
        "The system uses OpenCV's Local Binary Patterns Histograms (LBPH) recognizer. In everyday terms, it converts the detected face "
        "to grayscale, adjusts its size and contrast, and compares local light-and-dark patterns with samples collected during enrolment. "
        "A configured acceptance threshold determines whether the closest match is used or the scan is marked unknown. The screen may "
        "also show a percentage-style confidence value; this is a display aid, not a statistically measured probability."
    )
    add_body_paragraph(
        doc,
        "LBPH keeps the recognition model on the local computer and can run without a dedicated graphics card. Its result still depends "
        "on the camera, lighting, head position, and quality of the enrolled images, so the system should be tested with a separate "
        "representative image set before anyone makes claims about recognition accuracy."
    )

    add_styled_heading(doc, "2.5 How Employee and Attendance Records Are Stored", level=2)
    add_body_paragraph(
        doc,
        "Employee details, attendance records, departments, and scan history are stored in a local SQLite database. The application "
        "keeps the employee and department relationships consistent, prevents deleting a department that still has employees, and asks "
        "for confirmation before an employee profile and its attendance history are removed. A scan-history entry can remain even if "
        "its employee profile is later deleted."
    )

    add_styled_heading(doc, "2.6 Using the Packaged Windows Application", level=2)
    add_body_paragraph(
        doc,
        "The Windows executable runs without a separate Python installation. It keeps the database, enrolled face samples, trained "
        "recognition model, and exported files in the project's adjacent data folder, rather than in the temporary files used while the "
        "program starts. Users should keep that data folder with the executable when moving or backing up the application."
    )

    # -----------------------------------------------------------------------
    # CHAPTER III: SYSTEM ANALYSIS & DESIGN
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER III: SYSTEM ANALYSIS & DESIGN", level=1)

    add_styled_heading(doc, "3.1 What Staff and Administrators Do with the System", level=2)
    add_body_paragraph(
        doc,
        "The main tasks follow the everyday work of an HR administrator, an enrolment operator, and an employee:"
    )

    us_headers = ["User", "Task", "What the system does"]
    us_rows = [
        ["HR administrator", "Maintain employee and department details.", "Checks required information and duplicate employee codes or email addresses before saving changes."],
        ["Enrolment operator", "Register an employee's face.", "Guides the operator through three face poses, saves samples, and trains the local recognition model."],
        ["Employee", "Record arrival and departure.", "Checks the scan, applies the shift and repeat-scan rules, then confirms a successful check-in or check-out."],
        ["HR administrator", "Review attendance.", "Filters records by date, department, or status, reviews the results, and exports them to CSV."],
    ]
    add_table_data(doc, us_headers, us_rows, col_widths=[1.35, 2.1, 3.45], table_title="Table 3.1: Everyday Tasks in the HRM System")

    add_styled_heading(doc, "3.2 How the Application Stores Information", level=2)
    add_body_paragraph(
        doc,
        "The local database has four main tables. The departments table organizes teams; the employees table holds staff profiles and "
        "their department; attendance stores each employee's daily check-in, check-out, and status; and recognition_logs keeps a history "
        "of both accepted and rejected scan attempts. Face samples, the trained recognition model, and CSV exports are stored as files "
        "in the project's data folder rather than as database tables."
    )

    add_styled_heading(doc, "3.3 From a Face Scan to an Attendance Record", level=2)
    add_body_paragraph(
        doc,
        "When an employee scans their face, the camera provides an image and the application checks that it contains one face. It then "
        "compares that face with the samples collected during enrolment. If the match is accepted, the attendance rules check whether "
        "the employee already has a record for the day and whether a repeat scan is allowed. The application applies the shift policy, "
        "saves the attendance result, and displays a confirmation. Rejected attempts are saved separately for review."
    )

    # -----------------------------------------------------------------------
    # CHAPTER IV: IMPLEMENTATION & BUSINESS RULES
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER IV: IMPLEMENTATION & BUSINESS RULES", level=1)

    add_styled_heading(doc, "4.1 Guided 15-Sample Face Enrolment & LBPH Model Training (face_service.py)", level=2)
    add_body_paragraph(
        doc,
        "Guided biometric enrolment collects 15 facial samples per employee across three poses (forward, slight left, and slight right), "
        "with five samples for each pose. The operator follows the on-screen prompts while the application checks that a single face "
        "is visible and large enough to capture. The prepared images are saved in that employee's folder under "
        "`data/face_dataset/`. The operator then starts model training from the enrolment screen."
    )

    add_styled_heading(doc, "4.2 Arrival, Departure, and Repeat Scans", level=2)
    add_body_paragraph(
        doc,
        "The attendance service applies the rules configured for the current shift. The operator can see the same shift information "
        "on the Overview screen."
    )
    add_bullet_item(doc, " A check-in by 08:45 is marked ON_TIME. A later arrival is marked LATE, with minutes counted from the 08:30 shift start.", bold_title="Arrival and punctuality:")
    add_bullet_item(doc, " In SMART_AUTO mode, the first accepted scan opens the day's record and a later accepted scan completes it as check-out. The same face is processed once while continuously in view; step out for two seconds before another live attempt. The saved start and end times derive effective work duration.", bold_title="Check-in and check-out:")
    add_body_paragraph(
        doc,
        "The configured shift is 08:30–17:30, a nine-hour on-site span. An unpaid 12:00–13:00 lunch break is assumed and can be changed in config.py, yielding 8.00 effective work hours for a full standard shift. "
        "Only the overlap between the check-in/check-out interval and the break is deducted; the result is clamped at zero. "
        "The half-day note threshold is less than four effective hours. Views and new CSV exports derive effective hours from saved timestamps "
        "without rewriting existing attendance rows; new check-outs and demo rows store the effective duration."
    )
    add_bullet_item(doc, " The live camera processes each recognized employee once per continuous face appearance, re-arming after two seconds out of view. A separate five-minute attendance cooldown blocks events that are too close together. A new calendar day starts a new record without deleting attendance history.", bold_title="Repeat-scan protection:")

    add_styled_heading(doc, "4.3 When a Scan Cannot Be Recorded", level=2)
    add_body_paragraph(
        doc,
        "When a scan cannot continue, the application records a reason such as no face found, more than one face found, an unknown "
        "person, or an active repeat-scan limit. The recognition history also records the time and scan source, along with available "
        "match details, so an administrator can review failures without treating them as attendance."
    )

    # -----------------------------------------------------------------------
    # CHAPTER V: INPUT VALIDATION & TEST CASES
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER V: INPUT VALIDATION & TEST CASES", level=1)

    add_styled_heading(doc, "5.1 Multi-Layered Domain Validation & Destructive Action Safeguards", level=2)
    add_body_paragraph(
        doc,
        "Input validation is orchestrated through the DataValidator service prior to invoking database operations. "
        "Employee codes are restricted to alphanumeric patterns (^[A-Z0-9_-]{3,12}$), email strings are verified against standard "
        "RFC 5322 syntax, telephone numbers require a minimum of 8 numeric digits, and join dates must represent valid calendar dates "
        "between 1950 and 2100 in ISO 8601 YYYY-MM-DD format. Any validation breach halts execution immediately, surfacing a detailed "
        "Tkinter messagebox.showerror dialog informing the operator of the exact corrective actions needed."
    )
    add_body_paragraph(
        doc,
        "Destructive administrative actions—such as permanent employee profile deletion, biometric database resetting, or audit log "
        "purging—are protected by mandatory tkinter.messagebox.askyesno confirmation dialogs. The confirmation prompt explicitly details "
        "the employee's full name, corporate code, and warns that linked historical attendance records will be permanently removed."
    )

    add_styled_heading(doc, "5.2 Automated Test Suite Results", level=2)
    add_body_paragraph(
        doc,
        "The current unittest suite contains 45 tests across eight test classes. The verified run completed with 41 passing, "
        "four skipped, and zero failures. The skipped tests require optional face benchmark images that are not included in the repository; "
        "the empty-frame face-detection test passed. Database and export fixtures use temporary locations. The results below distinguish executed passes from those conditional image checks:"
    )

    tc_headers = ["Test Class", "Total", "Passed", "Skipped", "Coverage / Notes"]
    tc_rows = [
        ["Database and relational integrity", "4", "4", "0", "Department and employee persistence, uniqueness, and foreign-key behavior."],
        ["Domain validation", "5", "5", "0", "Employee code, email, hourly rate, and date validation."],
        ["Attendance business rules", "8", "8", "0", "Punctuality, lunch overlap and boundaries, effective work hours, cooldown, and checkout."],
        ["Live scan gate", "2", "2", "0", "One attempt per face appearance, re-arming after departure and at the next date."],
        ["Face recognition pipeline", "5", "1", "4", "Empty-frame handling passed; optional enrolled, blank, multi-face, and unknown-face image tests skipped."],
        ["Bootstrap and enrolment settings", "13", "13", "0", "Startup data preservation, profile capture bounds, attendance confirmation content, demo-data idempotency, CLI flag, and report formatting."],
        ["CSV export", "3", "3", "0", "Effective-hours export, operational recognition metrics, and attendance report formatting."],
        ["Employee CSV import", "5", "5", "0", "Required filename, department mapping, insert/update behavior, duplicate email handling, and header validation."],
        ["TOTAL", "45", "41", "4", "Zero failures in the verified run; optional face-image tests were unavailable."],
    ]
    add_table_data(doc, tc_headers, tc_rows, col_widths=[1.45, 0.48, 0.48, 0.55, 3.55], table_title="Table 5.1: Verified Automated Test Suite Results (45 Tests)")

    add_styled_heading(doc, "5.3 Biometric Benchmark Availability & Verification Status", level=2)
    add_body_paragraph(
        doc,
        "The repository's automated suite verifies empty-frame detection. Additional blank-image, enrolled-face, multi-face, and unknown-face "
        "recognition checks depend on optional benchmark images that are not present in the current project folder. Those cases are skipped, "
        "so no recognition-accuracy or image-based latency result is reported. Logged success shares describe observed outcomes only and are "
        "not correctness rates without ground-truth labels. Table 5.2 records the evidence "
        "available from the current test suite:"
    )

    acc_headers = ["Evaluation", "Evidence in Current Repository", "Latest Test Result", "Interpretation"]
    acc_rows = [
        ["Empty-frame detection", "Automated unit test", "PASS", "An empty frame produces no detections."],
        ["Blank-image rejection", "Optional benchmark image not present", "SKIPPED", "No image-based rejection rate reported."],
        ["Enrolled-face matching", "Optional enrolled-face image not present", "SKIPPED", "No labeled identity comparison is available."],
        ["Multiple-face rejection", "Optional multi-face image not present", "SKIPPED", "No image-based outcome is available."],
        ["Unknown-face rejection", "Optional unknown-face image not present", "SKIPPED", "No labeled identity comparison is available."],
        ["Runtime inference latency", "No timing benchmark in current test suite", "NOT MEASURED", "No latency figure is claimed."],
    ]
    add_table_data(doc, acc_headers, acc_rows, col_widths=[1.35, 2.15, 0.9, 2.0], table_title="Table 5.2: Biometric Benchmark Availability and Verification Status")

    # -----------------------------------------------------------------------
    # CHAPTER VI: USER MANUAL & SCREENSHOT FRAMES
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER VI: USER MANUAL & SCREENSHOT FRAMES", level=1)

    add_styled_heading(doc, "6.1 System Installation & Desktop Launch Instructions", level=2)
    add_body_paragraph(
        doc,
        "The software provides two execution pathways accommodating both academic source review and standalone enterprise deployment:"
    )
    add_bullet_item(doc, " Open HRM_FacialAttendance.exe from the HRM_FacialAttendance project folder. The single-file executable uses the adjacent data folder for its SQLite database, face model, and biometric samples; it does not require Python to be installed.", bold_title="Method A: Standalone Executable Launch (Recommended):")
    add_bullet_item(doc, " Ensure Python 3.12 64-bit is installed. Open PowerShell in the HRM_FacialAttendance project folder and run: pip install -r requirements.txt. Start the interface with python main.py; optionally add --retrain-model to rebuild the face model at startup. Run the tests from this folder with python tests/test_suite.py.", bold_title="Method B: Python Source Execution:")
    add_bullet_item(doc, " The top bar displays the current local time in 24-hour format and the full date in a dedicated area. User guide and Dark mode / Light mode controls are grouped on a separate row beneath the clock to prevent overlap when the content area is narrow. The theme switches across screens, tables, and forms; the camera preview retains its dark background for clear video visibility. The application starts in light mode.", bold_title="Clock & Appearance:")

    add_styled_heading(doc, "6.2 In-App User Guide & Attendance Confirmation", level=2)
    add_body_paragraph(
        doc,
        "The User guide button in the application header opens a scrollable walkthrough of employee registration, "
        "CSV employee import, facial enrolment, attendance modes, report exports, and common troubleshooting steps. "
        "The Employees screen accepts the supplied file named exactly import.csv, validates each row, and inserts or updates "
        "records by employee code without changing an existing face-enrolment state. After a successful import, the directory "
        "refreshes and Face Enrolment opens with an imported employee selected. Its face-enrolment "
        "instructions describe the widened guide and the expanded side-profile crop used to retain sufficient face context."
    )
    add_body_paragraph(
        doc,
        "After a successful check-in, a confirmation dialog shows the employee, recorded time, and punctuality status, "
        "including late minutes where applicable. A successful check-out dialog reports the recorded time and total "
        "working hours. Cooldown blocks and unsuccessful recognition attempts do not display a success confirmation."
    )

    add_styled_heading(doc, "6.3 Graphical User Interface Showcase (Figures 6.1 to 6.9)", level=2)
    add_body_paragraph(
        doc,
        "The following styled figures document the operational modules of the software, demonstrating the complete administrative "
        "and biometric attendance lifecycle:"
    )

    # 8 Screenshot Containers
    add_screenshot_container(doc, "Figure 6.1", "Main Dashboard with Live Clock and Separate Header Controls", "fig5_1_dashboard.png")
    add_screenshot_container(doc, "Figure 6.2", "Employee Management Module with Relational CRUD & Department Filtering", "fig5_2_employee_crud.png")
    add_screenshot_container(doc, "Figure 6.3", "Comprehensive Input Validation & Destructive Action Dialog Popups", "fig5_3_validation_dialogs.png")
    add_screenshot_container(doc, "Figure 6.4", "Guided 15-Sample Facial Biometric Enrolment Pipeline", "fig5_4_face_enrolment.png")
    add_screenshot_container(doc, "Figure 6.5", "Live Dual-Mode Facial Attendance Terminal with Instant Punctuality Feedback", "fig5_5_attendance_terminal.png")
    add_screenshot_container(doc, "Figure 6.6", "Static Image Test with No-Face Rejection Result", "fig5_6_static_test_failed.png")
    add_screenshot_container(doc, "Figure 6.7", "Attendance History Management, Punctuality Filtering & CSV Timesheet Export", "fig5_7_attendance_reports.png")
    add_screenshot_container(doc, "Figure 6.8", "Diagnostic Audit Logging & Quantitative Biometric Error Evaluation", "fig5_8_error_diagnostics.png")
    add_screenshot_container(doc, "Figure 6.9", "Dashboard in Dark Theme", "fig5_1_dashboard_dark.png")

    # -----------------------------------------------------------------------
    # CHAPTER VII: CHALLENGES & REFLECTION
    # -----------------------------------------------------------------------
    add_styled_heading(doc, "CHAPTER VII: CHALLENGES & REFLECTION", level=1)

    add_styled_heading(doc, "7.1 Keeping the Application Usable During Scanning", level=2)
    add_body_paragraph(
        doc,
        "The camera needs to deliver frames continuously without making the rest of the window unresponsive. The application schedules "
        "preview updates through Tkinter's event loop and displays recognition feedback in the same workflow. This keeps the operator "
        "informed about whether a scan succeeded or why it was rejected."
    )

    add_styled_heading(doc, "7.2 Keeping Records After Closing the Application", level=2)
    add_body_paragraph(
        doc,
        "The executable stores mutable information outside its temporary PyInstaller extraction area. The SQLite database, face samples, "
        "recognition model, and exports remain in the project's data folder beside the executable. Keeping these files separate from the "
        "packaged program allows records to persist when the application is closed and opened again."
    )

    add_styled_heading(doc, "7.3 Lighting, Camera Position, and Recognition Limits", level=2)
    add_body_paragraph(
        doc,
        "A face may be harder to recognize when the room is very bright or dark, the camera is poorly positioned, or the employee's "
        "appearance differs from the enrolled samples. Guided enrolment now collects samples while the employee looks forward and turns "
        "slightly to each side. This gives the model more varied examples, but it does not guarantee a match in every condition. The "
        "project has no independent benchmark set, so recognition accuracy and scan speed are not presented as measured results."
    )

    add_styled_heading(doc, "7.4 Architectural Reflections & Future Engineering Roadmap", level=2)
    add_body_paragraph(
        doc,
        "Possible future work includes evaluating newer recognition methods with a documented test set, exploring liveness checks, "
        "and connecting attendance records to payroll. These ideas would require separate design and validation; they are not current features."
    )

    # Page Break right before References
    doc.add_page_break()

    # -----------------------------------------------------------------------
    # VIII. REFERENCES (IEEE STYLE)
    # -----------------------------------------------------------------------
    print("[Step 5] Compiling Formal IEEE Academic References...")
    add_styled_heading(doc, "VIII. REFERENCES", level=1)

    references_list = [
        ("[1]", "P. Viola and M. Jones, \"Rapid object detection using a boosted cascade of simple features,\" in Proceedings of the 2001 IEEE Computer Society Conference on Computer Vision and Pattern Recognition (CVPR 2001), Kauai, HI, USA, 2001, vol. 1, pp. I-511–I-518, doi: 10.1109/CVPR.2001.990517."),
        ("[2]", "T. Ahonen, A. Hadid, and M. Pietikäinen, \"Face description with local binary patterns: Application to face recognition,\" IEEE Transactions on Pattern Analysis and Machine Intelligence, vol. 28, no. 12, pp. 2037–2041, Dec. 2006, doi: 10.1109/TPAMI.2006.244."),
        ("[3]", "G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120–125, Nov. 2000."),
        ("[4]", "ISO/IEC 19794-5:2011, Information technology — Biometric data interchange formats — Part 5: Face image data, International Organization for Standardization, Geneva, Switzerland, 2011."),
        ("[5]", "M. Owens and G. Allen, The Definitive Guide to SQLite, 2nd ed. New York, NY, USA: Apress, 2010, pp. 1–368."),
        ("[6]", "J. E. Grayson, Python and Tkinter Programming. Greenwich, CT, USA: Manning Publications Co., 2000, pp. 1–688."),
        ("[7]", "Python Software Foundation, \"Python 3.12 Documentation: sqlite3, threading, unittest, and tkinter modules,\" 2024. [Online]. Available: https://docs.python.org/3/"),
        ("[8]", "P. T. Kiet, \"HRM_FacialAttendance,\" GitHub repository. [Online]. Available: https://github.com/Keitpt/HRM_FacialAttendance (accessed: Dec. 7, 2026)."),
    ]

    for ref_id, ref_text in references_list:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.space_after = Pt(6)
        p_ref.paragraph_format.line_spacing = 1.25
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)

        r_id = p_ref.add_run(f"{ref_id} ")
        r_id.font.name = "Times New Roman"
        r_id.font.size = Pt(11)
        r_id.font.bold = True
        r_id.font.color.rgb = COLOR_NAVY

        r_body = p_ref.add_run(ref_text)
        if ref_id == "[8]":
            repository_url = "https://github.com/Keitpt/HRM_FacialAttendance"
            prefix, suffix = ref_text.split(repository_url, 1)
            r_body.text = prefix
            r_body.font.name = "Times New Roman"
            r_body.font.size = Pt(11)
            r_body.font.color.rgb = COLOR_DARK
            add_hyperlink(p_ref, repository_url, repository_url)
            r_suffix = p_ref.add_run(suffix)
            r_suffix.font.name = "Times New Roman"
            r_suffix.font.size = Pt(11)
            r_suffix.font.color.rgb = COLOR_DARK
        else:
            r_body.font.name = "Times New Roman"
            r_body.font.size = Pt(11)
            r_body.font.color.rgb = COLOR_DARK

    # -----------------------------------------------------------------------
    # SAVE DOCUMENT
    # -----------------------------------------------------------------------
    os.makedirs(DOCS_DIR, exist_ok=True)
    doc.save(DOCX_OUTPUT)
    print(f"\n[SUCCESS] Final Academic Word Report generated successfully!")
    print(f"File Location: {os.path.abspath(DOCX_OUTPUT)}")
    print(f"File Size: {os.path.getsize(DOCX_OUTPUT):,} bytes")
    print("=" * 75)

if __name__ == "__main__":
    generate_academic_report()
