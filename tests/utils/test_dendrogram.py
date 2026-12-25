import unittest
from xml.etree import ElementTree

from cluster.hierarchy import Hierarchy
from utils.dendrogram import Dendrogram


class DendrogramTests(unittest.TestCase):
    def test_tree_with_titles(self):
        titles = ["A & B", "C < D", "Статья"]
        tree = Hierarchy([[1, 0], [0, 1], [1, 1]], 2)
        svg = ElementTree.fromstring(Dendrogram.svg(titles, tree))
        labels = [node.text for node in svg.findall("{*}text")]
        for title in titles:
            self.assertEqual(labels.count(title), 1)
        self.assertEqual(len(svg.findall("{*}path[@stroke-width]")), 2)

    def test_empty_tree(self):
        self.assertIn("Статей: 0", Dendrogram.svg([], Hierarchy([], 2)))
