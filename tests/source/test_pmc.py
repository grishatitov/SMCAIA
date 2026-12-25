import unittest
from unittest.mock import patch

from source.pmc import PMC


class PmcTests(unittest.TestCase):
    @patch("source.pmc.requests.get")
    def test_pdf_link(self, get):
        get.return_value.json.return_value = {"records": [{"pmcid": "PMC123"}]}
        self.assertEqual(PMC.open_pdf("10.1/test"), "https://pmc-oa-opendata.s3.amazonaws.com/PMC123.1/PMC123.1.pdf")
        get.assert_called_once_with(PMC.endpoint, params={"ids": "10.1/test", "format": "json"}, timeout=15)

    @patch("source.pmc.requests.get")
    def test_missing_copy(self, get):
        get.return_value.json.return_value = {"records": []}
        self.assertIsNone(PMC.open_pdf("10.1/test"))
