import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import utils
from utils import leaves, matches


class UtilsTests(unittest.TestCase):
    def test_arbitrary_topic(self):
        tree = {"География": {"Океан": {"Вода": ["морской лёд", "лед"]}}}
        self.assertEqual(matches("Морской лёд, след.", dict(leaves(tree))),
                         {"География / Океан / Вода": ["морской лёд"]})
        self.assertEqual(dict(leaves({"x": []})), {"x": []})
        with self.assertRaises(ValueError):
            dict(leaves({"x": [""]}))

    def test_search_config(self):
        with TemporaryDirectory() as folder, patch.object(utils, "ROOT", Path(folder)):
            path = Path(folder) / "public/search.json"
            utils.write(path, {"keys": ["climate"]})
            self.assertEqual(utils.config("search"), {"keys": ["climate"], "minus": []})
            utils.write(path, {"keys": ["climate"], "minus": ["battery"]})
            self.assertEqual(utils.config("search")["minus"], ["battery"])
            utils.write(path, {"keys": ["climate"], "other": []})
            with self.assertRaises(ValueError):
                utils.config("search")

    def test_reference_switch(self):
        with TemporaryDirectory() as folder, patch.object(utils, "ROOT", Path(folder)):
            path = Path(folder) / "public/compile.json"
            utils.write(path, {"quote": ["climate"]})
            self.assertTrue(utils.config("compile")["reference"])
            utils.write(path, {"reference": False})
            self.assertFalse(utils.config("compile")["reference"])
