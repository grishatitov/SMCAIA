import unittest
from unittest.mock import Mock, call, patch

from search import Search
from search.fulltext import Fulltext
from search.metadata import Metadata


class SearchTests(unittest.TestCase):
    def test_metadata_before_fulltext(self):
        calls = Mock()
        with (patch("search.metadata.config", return_value={"keys": ["test"]}),
              patch.object(Metadata, "run", calls.metadata),
              patch.object(Fulltext, "run", calls.fulltext)):
            Search().run()
        self.assertEqual(calls.mock_calls, [call.metadata(), call.fulltext()])
