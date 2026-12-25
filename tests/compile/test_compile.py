import unittest
from unittest.mock import patch

from compile import Compile


class CompileTests(unittest.TestCase):
    def test_excluded_articles_are_skipped(self):
        with (patch("compile.config", return_value={"reference": True}),
              patch("compile.records", return_value=[{"status": "excluded"}]),
              patch("compile.read", return_value={"clusters": 3}),
              patch("compile.save_report") as save):
            Compile().run()
        save.assert_called_once_with({"coded": 0})
