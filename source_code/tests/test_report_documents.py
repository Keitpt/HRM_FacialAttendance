import tempfile
import unittest
from pathlib import Path

from docx import Document

from docs.report_generator import make_docx


class TestVietnameseReportCover(unittest.TestCase):
    def test_cover_translates_academic_fields_and_student_table(self):
        template_path = Path(make_docx.TEMPLATE_CANDIDATES[0])
        document = Document(str(template_path))

        make_docx.translate_cover(document)

        self.assertEqual(document.paragraphs[0].text, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á (EAUT)")
        self.assertEqual(document.paragraphs[1].text, "KHOA ĐÀO TẠO QUỐC TẾ VÀ HỢP TÁC")
        self.assertEqual(document.paragraphs[7].text, "BÁO CÁO ĐỒ ÁN CUỐI KỲ")
        self.assertIn("MÔN HỌC: Lập trình với Python (IIT3241)", document.paragraphs[9].text)
        self.assertIn("MÃ ĐỀ: CSPY01", document.paragraphs[10].text)
        self.assertIn("LỚP: DCIT.14.3", document.paragraphs[12].text)
        self.assertEqual(document.paragraphs[29].text, "Bắc Ninh - 2026")
        self.assertEqual(document.tables[0].rows[0].cells[0].text, "Giảng viên hướng dẫn:")
        self.assertEqual(document.tables[0].rows[1].cells[0].text, "Sinh viên:")
        self.assertEqual(document.tables[0].rows[2].cells[0].text, "Mã sinh viên:")
        self.assertEqual(document.tables[0].rows[3].cells[0].text, "Lớp:")

    def test_generated_report_references_the_supplied_github_repository(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.docx"
            original_output = make_docx.DOCX_OUTPUT
            try:
                make_docx.DOCX_OUTPUT = str(output_path)
                make_docx.generate_academic_report()
            finally:
                make_docx.DOCX_OUTPUT = original_output

            document = Document(str(output_path))
            hyperlink_texts = [
                node.text
                for paragraph in document.paragraphs
                for node in paragraph._p.xpath(".//w:hyperlink//w:t")
            ]

        self.assertIn("https://github.com/Keitpt/HRM_FacialAttendance", hyperlink_texts)
        self.assertTrue(
            any(
                relationship.is_external
                and relationship.target_ref == "https://github.com/Keitpt/HRM_FacialAttendance"
                for relationship in document.part.rels.values()
            ),
            "The GitHub repository URL should be a clickable external link.",
        )


if __name__ == "__main__":
    unittest.main()
