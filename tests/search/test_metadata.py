import unittest
from datetime import date
from unittest.mock import patch

from search.metadata import Metadata
from source import Source


class MetadataTests(unittest.TestCase):
    def test_query_matches_title_and_abstract(self):
        with patch("search.metadata.config", return_value={"keys": ["solar energy"]}):
            stage = Metadata()
        self.assertEqual(stage.validate({"title": "Solar", "abstract": "Energy"}), ["solar energy"])
        self.assertEqual(stage.validate({"title": "Solar", "abstract": ""}), [])

    def test_minus_words(self):
        with patch("search.metadata.config", return_value={"keys": ["solar energy"], "minus": ["battery"]}):
            stage = Metadata()
        self.assertEqual(stage.validate({"title": "Solar", "abstract": "Energy"}), ["solar energy"])
        self.assertEqual(stage.excluded({"title": "Solar", "abstract": "Energy battery"}), ["battery"])
        self.assertEqual(stage.excluded({"title": "Solar", "abstract": "Energy"}), [])

    def test_same_doi_merges_links(self):
        source = Source("", "", date(2000, 2, 15), date(2026, 4, 9), 5)
        first = source.article("Solar energy", 2024, doi="10.1/AB")
        second = source.article("Solar", 2024, doi="10.1/ab", pdf="https://example.org/a.pdf")
        rows = [dict(paper, query="solar", source="test") for paper in (first, second)]
        result = Metadata.deduplicate(rows)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["links"], ["https://example.org/a.pdf"])
