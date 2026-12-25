import unittest
from datetime import date
from unittest.mock import patch

from source.europepmc import EuropePMC


class EuropePMCTests(unittest.TestCase):
    @patch.object(EuropePMC, "get")
    def test_search(self, get):
        client = EuropePMC("https://example.org", "sample", date(2020, 2, 15), date(2026, 4, 9), 5)
        item = {
            "title": "Energy", "pubYear": "2023", "authorString": "Smith J",
            "fullTextUrlList": {"fullTextUrl": [
                {"documentStyle": "html", "url": "https://example.org/a"},
                {"documentStyle": "pdf", "url": "https://example.org/a.pdf"},
            ]},
        }
        get.return_value.json.return_value = {"resultList": {"result": [item]}}
        paper, = client.results("solar")
        params = get.call_args.args[0]
        self.assertEqual(params["query"], "TITLE_ABS:(solar) AND FIRST_PDATE:[2020-02-15 TO 2026-04-09]")
        self.assertEqual(params["pageSize"], 2)
        self.assertEqual(paper["year"], 2023)
        self.assertEqual(paper["pdf"], "https://example.org/a.pdf")
