import unittest
from unittest.mock import patch

from source import Arxiv, OpenAlex, sources


@patch.dict("os.environ", clear=True,
            ARXIV_URL="https://a.org", OPENALEX_URL="https://b.org", OPENALEX_KEY="sample",
            DATE_FROM="2020-02-15", DATE_TO="2026-04-09", LIMIT="5", ARXIV_LIMIT="2")
class SourceTests(unittest.TestCase):
    def test_source_settings(self):
        clients = sources()
        self.assertEqual(set(clients), {"arxiv", "openalex"})
        self.assertIsInstance(clients["arxiv"], Arxiv)
        self.assertIsInstance(clients["openalex"], OpenAlex)
        self.assertEqual(clients["arxiv"].limit, 2)
        self.assertEqual(clients["openalex"].url, "https://b.org")
        self.assertEqual(clients["openalex"].token, "sample")
        self.assertEqual(clients["arxiv"].token, "")

    @patch.dict("os.environ", OPENALEX_URL="  ")
    def test_empty_url_disables_source(self):
        self.assertEqual(list(sources()), ["arxiv"])

    @patch.dict("os.environ", ARXIV_URL="", OPENALEX_URL="")
    def test_no_sources(self):
        with self.assertRaises(ValueError):
            sources()

    def test_invalid_period(self):
        for value in ("2025-02-29", "2026-04-10", ""):
            with patch.dict("os.environ", DATE_FROM=value), self.assertRaises(ValueError):
                sources()
