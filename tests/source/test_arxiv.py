import unittest
from datetime import date
from unittest.mock import patch

from source.arxiv import Arxiv


class ArxivTests(unittest.TestCase):
    @patch("source.arxiv.time.sleep", return_value=None)
    @patch.object(Arxiv, "get")
    def test_search(self, get, sleep):
        client = Arxiv("https://example.org", "sample", date(2020, 2, 15), date(2026, 4, 9), 5)
        get.return_value.content = b"""
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <id>http://arxiv.org/abs/2501.12345v2</id>
            <published>2025-01-03T00:00:00Z</published>
            <title>Solar energy</title>
            <author><name>Jane Smith</name></author>
            <summary>Study</summary>
          </entry>
        </feed>"""
        paper, = client.results("solar energy")
        query = get.call_args.args[0]["search_query"]
        self.assertIn("all:solar AND all:energy", query)
        self.assertIn("submittedDate:[202002150000 TO 202604092359]", query)
        self.assertEqual(paper["authors"], "Jane Smith")
        self.assertEqual(paper["year"], 2025)
        self.assertEqual(paper["pdf"], "https://arxiv.org/pdf/2501.12345")
