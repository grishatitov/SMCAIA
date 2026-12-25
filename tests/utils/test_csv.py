import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from utils.csv import CSV


class CsvTests(unittest.TestCase):
    def test_unique_articles(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data/sample.csv"
            CSV.write(path, ["id", "title"], [["1", "А; Б"], ["1", "В"], ["2", "Г"]])
            self.assertEqual(CSV.article_count(path), 2)
