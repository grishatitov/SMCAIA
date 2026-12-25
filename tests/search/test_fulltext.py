import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pymupdf

from search.fulltext import Fulltext


class FulltextTests(unittest.TestCase):
    def test_fulltext_validation(self):
        queries = ["climate temperature"]
        self.assertFalse(Fulltext.validate("Climate temperature\nIntroduction\nWind\nReferences\nClimate temperature", queries))
        self.assertFalse(Fulltext.validate("Climate " + "wind " * 300 + "temperature", queries))
        self.assertEqual(Fulltext.validate("Climate and temperature.", queries), queries)

    def test_duplicate_text(self):
        rows = [dict(id=str(i), status="included", text_hash=h) for i, h in enumerate(["a", "b", "a"])]
        Fulltext.deduplicate(rows)
        self.assertEqual(rows[2]["duplicate_of"], "0")
        self.assertEqual(rows[2]["status"], "duplicate_fulltext")
        self.assertEqual(rows[1]["status"], "included")

    def test_pmc_fallback_and_cache(self):
        paper = dict(source="sample", id="abc", doi="10.1/test", links=["https://example.org/error"])
        remote = "https://example.org/open.pdf"
        with TemporaryDirectory() as folder, patch("search.fulltext.SEARCH", Path(folder)), \
                patch("search.fulltext.PMC.open_pdf", return_value=remote) as resolve, pymupdf.open() as doc:
            doc.new_page().insert_text((50, 60), "Evaluation")
            client = Fulltext()
            with patch.object(client, "download", side_effect=[ValueError(), doc.tobytes()]) as download:
                self.assertEqual(client.retrieve(paper), ("Evaluation", remote))
                self.assertEqual(client.retrieve(paper), ("Evaluation", remote))
                paper.pop("size")
                paper.pop("retrieval")
                self.assertEqual(client.retrieve(paper), ("Evaluation", ""))
                self.assertEqual(download.call_count, 2)
                resolve.assert_called_once_with(paper["doi"])
