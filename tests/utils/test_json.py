import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from utils.json import JSON


class JsonTests(unittest.TestCase):
    def test_round_trip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data/sample.json"
            data = {"ключи": ["статья", "обзор"]}
            JSON.write(path, data)
            self.assertEqual(JSON.read(path), data)
