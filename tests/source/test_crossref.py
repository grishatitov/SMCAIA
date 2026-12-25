import unittest
from datetime import date
from unittest.mock import patch

from source.crossref import Crossref


class CrossrefTests(unittest.TestCase):
    @patch("source.crossref.time.sleep", return_value=None)
    @patch.object(Crossref, "get")
    def test_search(self, get, sleep):
        client = Crossref("https://example.org", "sample", date(2020, 2, 15), date(2026, 4, 9), 5)
        item = {
            "title": ["Solar energy"], "issued": {"date-parts": [[2024, 2, 9]]},
            "author": [{"given": "Jane", "family": "Smith"}],
            "container-title": ["Energy"], "page": "10-15",
            "link": [{"content-type": "application/pdf", "URL": "https://example.org/a.pdf"}],
        }
        get.return_value.json.return_value = {"message": {"items": [item]}}
        paper, = client.results("solar")
        self.assertEqual(get.call_args.args[0]["query.title"], "solar")
        self.assertEqual(get.call_args.args[0]["filter"], "from-pub-date:2020-02-15,until-pub-date:2026-04-09")
        self.assertEqual(paper["published"], "2024-02-09")
        self.assertEqual(paper["authors"], "Jane Smith")
        self.assertEqual(paper["journal"], "Energy")
        self.assertEqual(paper["pages"], "10-15")
        self.assertEqual(paper["pdf"], "https://example.org/a.pdf")
