import unittest

import pymupdf

from utils.pdf import PDF


class PdfTests(unittest.TestCase):
    def test_page_order(self):
        with pymupdf.open() as document:
            for word in ("First", "Second"):
                document.new_page().insert_text((50, 60), word)
            content = document.tobytes()
        self.assertEqual(PDF.pages(content), ["First", "Second"])
        self.assertEqual(PDF.text(content), "First\nSecond")
