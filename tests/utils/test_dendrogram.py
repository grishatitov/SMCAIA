import unittest
from xml.etree import ElementTree

from cluster.hierarchy import Hierarchy
from utils.dendrogram import Dendrogram


class DendrogramTests(unittest.TestCase):
    def test_tree_with_titles(self):
        titles = ["A & B", "C < D", "Статья"]
        tree = Hierarchy([[1, 0], [0, 1], [1, 1]], 2, min_size=1)
        svg = ElementTree.fromstring(Dendrogram.svg(titles, tree, reference_from=12))
        labels = [node.text for node in svg.findall("{*}text")]
        self.assertIn("Кластеров: 2", " ".join(labels))
        for number, title in enumerate(titles, 12):
            self.assertEqual(labels.count(f"{title} [{number}]"), 1)
        self.assertEqual(len(svg.findall("{*}path[@stroke-width]")), 2)

    def test_no_valid_cut(self):
        tree = Hierarchy([[1, 0]] * 5 + [[0, 1]], min_size=3)
        svg = Dendrogram.svg(list("ABCDEF"), tree)
        self.assertIn("Нет допустимого разбиения", svg)
        self.assertNotIn("Кластеров: 1", svg)
        self.assertNotIn("Силуэт:", svg)
        self.assertNotIn('x="585"', svg)
        self.assertIn("F [6]", svg)

    def test_empty_tree(self):
        self.assertIn("Статей: 0", Dendrogram.svg([], Hierarchy([], 2)))
