import unittest

from compile.quote import Quote


class QuoteTests(unittest.TestCase):
    def test_quotes(self):
        result = Quote(["human preference"]).format(["No hits.", "Human\npreference matters. Other text."])
        self.assertEqual(result, "[PDF 2 | human preference]\nHuman preference matters.")

    def test_partial_word_is_ignored(self):
        self.assertEqual(Quote(["test"]).format(["Testing."]), "")
