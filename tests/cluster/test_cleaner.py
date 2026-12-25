import unittest

from cluster.cleaner import Cleaner


class CleanerTests(unittest.TestCase):
    def test_noise_and_identifiers(self):
        pages = ["The LLM evaluation 2024 https://example.org a@test.org 10.1234/abc",
                 "Модели и метрики F1 GSM8K\n12"]
        self.assertEqual(Cleaner.words("AI", pages),
                         ["ai", "llm", "evaluation", "модели", "метрики", "f1", "gsm8k"])

    def test_repeated_headers_and_footers(self):
        pages = ["Journal 1\nModels\nPage 1", "Journal 2\nMetrics\nPage 2"]
        self.assertEqual(Cleaner.words("", pages), ["models", "metrics"])

    def test_sections_are_kept(self):
        pages = ["Method\n7. References\nSmith", "Jones\nAppendix A\nResults"]
        self.assertEqual(Cleaner.words("", pages),
                         ["method", "references", "smith", "jones", "appendix", "results"])
