import unittest

from cluster import Cluster
from utils import leaves


class ClusterTests(unittest.TestCase):
    def test_access(self):
        rules = dict(leaves({"testsets": {
            "access": {"public": ["public dataset"], "private": ["hidden test set"],
                       "mixed": ["public and private data"], "unknown": []},
            "type": {"reasoning": ["reasoning"]},
        }}))
        result = Cluster.topics("Public dataset and hidden test set.", rules)
        self.assertEqual(list(result), ["testsets / access / mixed"])
        self.assertEqual(Cluster.topics("Reasoning", rules),
                         {"testsets / type / reasoning": ["reasoning"], "testsets / access / unknown": []})
        for label, phrase in (("public", "public dataset"), ("private", "hidden test set"),
                              ("mixed", "public and private data")):
            self.assertEqual(list(Cluster.topics(phrase, rules)), ["testsets / access / " + label])

    def test_access_context(self):
        rules = dict(leaves({"testsets": {"access": {"unknown": [], "public": [
            "code and data are available", "is publicly available at", "data and code publicly available"
        ]}}}))
        for text in ("Our demo is publicly available at example.org.",
                     "Our platform is publicly available at example.org."):
            self.assertEqual(Cluster.topics(text, rules), {"testsets / access / unknown": []})
        for text in ("1Code and data are available.", "Data and code publicly available1."):
            self.assertEqual(list(Cluster.topics(text, rules)), ["testsets / access / public"])

    def test_long_paper_keeps_one_tag(self):
        fragments = list(Cluster.fragments("TITLE", ["text " * 12000], 7))
        self.assertEqual([len(part.words) for part in fragments], [5000, 5000, 2001])
        self.assertEqual(fragments[0].words[0], "title")
        self.assertTrue(all(part.tags == [7] for part in fragments))
