import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from utils.cluster import ClusterChart
from utils.csv import CSV


class ClusterChartTests(unittest.TestCase):
    def test_similarity_within_each_cluster(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "А & Б.csv"
            CSV.write(path, ["cluster", "title", "vector"], [
                [2, "Отдельная статья", "1 0"],
                [1, "A & B", "1 0"],
                [1, "C", "3 4"],
            ])
            ClusterChart.export([path])
            svg = ElementTree.parse(path.with_suffix(".svg"))
            labels = [node.text for node in svg.findall("{*}text")]
            self.assertLess(labels.index("A & B"), labels.index("Кластер 2"))
            self.assertGreater(labels.index("Отдельная статья"), labels.index("Кластер 2"))
            self.assertEqual(labels.count("0.60"), 2)
            self.assertIn("Нет пары для сравнения", labels)

    def test_empty_group(self):
        svg = ClusterChart.svg("Группа", {})
        self.assertIn("Статей в группе: 0", svg)

    def test_old_csv_without_vectors(self):
        svg = ClusterChart.svg("Группа", {1: [{"title": "First"}, {"title": "Second"}]})
        self.assertIn("Нет векторов", svg)
        self.assertIn("Second", svg)
