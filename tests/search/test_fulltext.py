import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

import pymupdf
import requests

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

    @patch("search.metadata.time.sleep")
    def test_retry_after_seconds_and_interrupted_download(self, sleep):
        url = "https://example.org/a.pdf"
        paper = dict(source="test", id="abc", doi="", links=[url])
        response = requests.Response()
        response.status_code = 429
        response.headers["Retry-After"] = "12"
        with TemporaryDirectory() as folder, patch("search.fulltext.SEARCH", Path(folder)), \
                patch("search.fulltext.requests.get") as get, pymupdf.open() as doc:
            doc.new_page().insert_text((50, 60), "Evaluation")
            pdf = doc.tobytes()
            stream = get.return_value.__enter__.return_value
            stream.raise_for_status.side_effect = [requests.HTTPError(response=response), None, None]
            stream.iter_content.side_effect = [requests.exceptions.ChunkedEncodingError(), [pdf]]
            self.assertEqual(Fulltext().retrieve(paper), ("Evaluation", url))
            self.assertEqual((Path(folder) / "fulltext/test/abc.pdf").read_bytes(), pdf)
        self.assertEqual(get.call_count, 3)
        self.assertEqual(sleep.call_args_list, [call(12), call(2)])

    @patch("search.metadata.time.sleep")
    def test_failed_download_then_pmc_retry(self, sleep):
        url = "https://example.org/a.pdf"
        paper = dict(source="test", id="abc", doi="10.1/test", links=[url])
        with TemporaryDirectory() as folder, patch("search.fulltext.SEARCH", Path(folder)), \
                patch.object(Fulltext, "download", side_effect=requests.ConnectionError()) as download, \
                patch("search.fulltext.PMC.open_pdf", side_effect=[requests.Timeout(), None]) as resolve:
            self.assertEqual(Fulltext().retrieve(paper), ("", "ConnectionError"))
        self.assertEqual(download.call_args_list, [call(url)] * 5)
        self.assertEqual(resolve.call_count, 2)
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4), call(8), call(1)])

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
