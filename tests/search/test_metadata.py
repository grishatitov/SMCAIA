import unittest
from datetime import date, datetime, timezone
from unittest.mock import Mock, call, patch

import requests

from search.metadata import Metadata
from source import Source


@patch("search.metadata.time.sleep")
class FetchTests(unittest.TestCase):
    def setUp(self):
        with patch("search.metadata.config", return_value={"keys": ["solar"]}):
            self.stage = Metadata()
        self.source = Mock(spec=Source)

    def fetch(self):
        return list(self.stage.fetch("test", self.source))

    def test_connection_errors_then_success(self, sleep):
        article = {"title": "Solar"}
        self.source.results.side_effect = [requests.ConnectionError(), requests.Timeout(), [article]]
        self.assertEqual(self.fetch(), [("solar", article)])
        self.assertEqual(sleep.call_args_list, [call(1), call(2)])
        self.assertEqual(self.stage.errors, [])

    def test_five_attempts_then_next_query(self, sleep):
        self.stage.keys.append("wind")
        self.source.results.side_effect = [requests.ConnectionError()] * 5 + [[]]
        self.fetch()
        self.assertEqual(self.source.results.call_args_list, [call("solar")] * 5 + [call("wind")])
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4), call(8)])
        self.assertEqual(self.stage.errors, ["test / solar: ConnectionError"])

    @patch("search.metadata.datetime")
    def test_retry_after_http_date(self, clock, sleep):
        clock.now.return_value = datetime(2026, 1, 1, tzinfo=timezone.utc)
        response = requests.Response()
        response.status_code = 429
        response.headers["Retry-After"] = "Thu, 01 Jan 2026 00:00:15 GMT"
        self.source.results.side_effect = [requests.HTTPError(response=response), []]
        self.fetch()
        sleep.assert_called_once_with(15)
        self.assertEqual(self.stage.errors, [])

    def test_invalid_retry_after_uses_backoff(self, sleep):
        response = requests.Response()
        response.status_code = 429
        response.headers["Retry-After"] = "invalid"
        self.source.results.side_effect = requests.HTTPError(response=response)
        self.fetch()
        self.assertEqual(self.source.results.call_count, 5)
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4), call(8)])
        self.assertEqual(self.stage.errors, ["test / solar: 429"])

    def test_forbidden_is_not_retried(self, sleep):
        response = requests.Response()
        response.status_code = 403
        self.source.results.side_effect = requests.HTTPError(response=response)
        self.fetch()
        self.source.results.assert_called_once_with("solar")
        sleep.assert_not_called()
        self.assertEqual(self.stage.errors, ["test / solar: 403"])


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
