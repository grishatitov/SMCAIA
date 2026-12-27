import unittest

from cluster.hierarchy import Hierarchy


class HierarchyTests(unittest.TestCase):
    def test_two_close_pairs(self):
        tree = Hierarchy([[1, 0], [1, 0.01], [0, 1], [0.01, 1]], min_size=1)
        self.assertEqual(tree.labels, [0, 0, 1, 1])
        self.assertEqual(tree.count, 2)
        self.assertEqual(len(tree.tree), 3)
        self.assertEqual(set(tree.scores), {2, 3})
        self.assertEqual(tree.score, tree.scores[2])
        self.assertGreater(tree.score, 0.99)

    def test_small_corpus(self):
        for n in range(3):
            tree = Hierarchy([[1, 0], [0, 1]][:n], 20)
            self.assertEqual(tree.labels, [None] * n)
            self.assertEqual(tree.count, 0)
            self.assertIsNone(tree.score)

    def test_one_possible_cut(self):
        tree = Hierarchy([[1, 0], [0, 1], [1, 1]], min_size=1)
        self.assertEqual(set(tree.scores), {2})

    def test_limit_and_equal_scores(self):
        tree = Hierarchy([[1, 0]] * 5, 3, min_size=1)
        self.assertEqual(tree.scores, {2: 0.0, 3: 0.0})
        self.assertEqual(len(set(tree.labels)), 2)

    def test_invalid_limit(self):
        for settings in ({"max_clusters": 1}, {"min_clusters": 21}, {"min_size": 0}):
            with self.assertRaises(ValueError):
                Hierarchy([], **settings)

    def test_minimum_cluster_size(self):
        vectors = [[1, 0]] * 4 + [[0, 1]] * 4 + [[-1, 0]]
        tree = Hierarchy(vectors)
        self.assertEqual(set(tree.scores), {2})
        self.assertEqual(sorted(tree.labels.count(i) for i in set(tree.labels)), [4, 5])
        rejected = Hierarchy(vectors, min_clusters=3)
        self.assertIsNone(rejected.score)
        self.assertEqual(rejected.count, 0)
        self.assertEqual(rejected.labels, [None] * len(vectors))

    def test_ward_height(self):
        tree = Hierarchy([[1, 0], [0, 1]])
        self.assertAlmostEqual(tree.tree[0, 2], 2 ** 0.5)
