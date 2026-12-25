import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from utils.counts import Counts
from utils.csv import CSV


class CountsTests(unittest.TestCase):
    def test_group_chart(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            CSV.write(root / "А & Б.csv", ["id"], [["1"], ["1"], ["2"]])
            CSV.write(root / "Пусто.csv", ["id"], [])
            Counts.export(root.glob("*.csv"))
            chart = ElementTree.parse(root / "counts.svg")
            labels = [node.text for node in chart.findall("{*}text")]
            self.assertEqual(labels[-4:], ["2", "А & Б", "0", "Пусто"])
