import unittest
from datetime import date

from source.base import Source


class BaseTests(unittest.TestCase):
    def test_inclusive_dates(self):
        source = Source("", "", date(2024, 2, 29), date(2025, 3, 5), 5)
        for value in ("2024-02-29", "2025-03-05", "2024-03"):
            self.assertTrue(source.in_period(value))
        for value in ("2024-02-28", "2025-03-06", "2024-02", "2025", ""):
            self.assertFalse(source.in_period(value))

    def test_article_normalizes_fields(self):
        source = Source("", "", date(2000, 2, 15), date(2026, 4, 9), 5)
        paper = source.article(" A   title ", "2025-03", abstract="<p>Text</p>", doi="https://doi.org/10.1/ABC")
        self.assertEqual(paper["title"], "A title")
        self.assertEqual(paper["year"], 2025)
        self.assertEqual(paper["abstract"], "Text")
        self.assertEqual(paper["doi"], "10.1/abc")
