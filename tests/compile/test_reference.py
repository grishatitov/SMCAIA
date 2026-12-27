import os
import unittest
from unittest.mock import patch

from compile.reference import Reference


class ReferenceTests(unittest.TestCase):
    def test_numbering(self):
        with patch.dict(os.environ):
            os.environ.pop("REFERENCE_FROM", None)
            self.assertEqual(Reference.format_list(["A", "B"]), "1. A\n2. B")
            os.environ["REFERENCE_FROM"] = "12"
            self.assertEqual(Reference.format_list(["A", "B"]), "12. A\n13. B")

    def test_reference(self):
        row = dict(title="Статья", people=[dict(family="Иванов", given="Иван Петрович")],
                   year=2025, volume=8, issue=2, pages="31-39", journal="Журнал", doi="10.1/test")
        self.assertEqual(Reference().format(row),
                         "Иванов И.П. Статья // Журнал. – 2025. – Т. 8 – №2. – С. 31-39. – DOI: 10.1/test")
        row.update(title="Article", people=[dict(family="Smith", given="John A.")])
        self.assertIn("Smith J.A. Article // Журнал. – 2025. – Vol. 8 – №2. – P. 31-39.", Reference().format(row))
