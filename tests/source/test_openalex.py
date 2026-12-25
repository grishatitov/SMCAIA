import unittest
from datetime import date
from unittest.mock import patch

from source.openalex import OpenAlex


class OpenAlexTests(unittest.TestCase):
    @patch.object(OpenAlex, "get")
    def test_search(self, get):
        client = OpenAlex("https://example.org", "sample", date(2020, 2, 15), date(2026, 4, 9), 5)
        item = {
            "id": "W123", "title": "Energy", "publication_year": 2024,
            "doi": "https://doi.org/10.1/ABC", "authorships": [],
            "abstract_inverted_index": {"energy": [1], "Solar": [0]},
            "locations": [{}, {"pdf_url": "https://example.org/a.pdf"}],
            "biblio": {"first_page": "10", "last_page": "15"},
        }
        get.return_value.json.return_value = {"results": [item]}
        paper, = client.results("solar")
        self.assertEqual(get.call_args.args[0]["api_key"], "sample")
        self.assertIn("from_publication_date:2020-02-15,to_publication_date:2026-04-09",
                      get.call_args.args[0]["filter"])
        self.assertEqual(paper["abstract"], "Solar energy")
        self.assertEqual(paper["doi"], "10.1/abc")
        self.assertEqual(paper["pdf"], "https://example.org/a.pdf")
        self.assertEqual(paper["pages"], "10-15")
