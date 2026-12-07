import unittest

import generate_office_docs
from pptx import Presentation
from pptx.dml.color import RGBColor


class TestAcademicPresentationStyle(unittest.TestCase):
    def test_title_slide_uses_eaut_cover_typography_and_colors(self):
        presentation = Presentation()
        slide = generate_office_docs.add_pptx_title_slide(
            presentation,
            "Student Name",
            "12345678",
            "Human Resource Management",
            "IIT3241 - CSPY01",
        )

        title = next(
            shape for shape in slide.shapes
            if getattr(shape, "has_text_frame", False)
            and "Human Resource Management" in shape.text
        )

        self.assertEqual(title.text_frame.paragraphs[0].font.name, "Cambria")
        self.assertEqual(
            title.text_frame.paragraphs[0].font.color.rgb,
            RGBColor(192, 0, 0),
        )
        self.assertEqual(
            slide.shapes[0].fill.fore_color.rgb,
            RGBColor(255, 255, 255),
        )

    def test_content_slide_uses_eaut_heading_and_plain_background(self):
        presentation = Presentation()
        slide = generate_office_docs.add_pptx_content_slide(
            presentation,
            "Project Overview",
            "System Architecture",
            "Presentation Layer",
            ["Desktop user interface"],
            "Business Layer",
            ["Attendance services"],
            "Architecture overview.",
        )

        heading = next(
            shape for shape in slide.shapes
            if getattr(shape, "has_text_frame", False)
            and "System Architecture" in shape.text
        )
        title_paragraph = next(
            paragraph
            for paragraph in heading.text_frame.paragraphs
            if "System Architecture" in paragraph.text
        )

        self.assertEqual(title_paragraph.font.name, "Cambria")
        self.assertEqual(title_paragraph.font.color.rgb, RGBColor(192, 0, 0))
        self.assertEqual(
            slide.shapes[0].fill.fore_color.rgb,
            RGBColor(255, 255, 255),
        )


if __name__ == "__main__":
    unittest.main()
