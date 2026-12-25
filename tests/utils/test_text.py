import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from utils.text import Text


class TextTests(unittest.TestCase):
    def test_replace_contents(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data/sample.txt"
            Text.write(path, "Первая запись")
            Text.write(path, "Вторая запись")
            self.assertEqual(path.read_text(encoding="utf-8"), "Вторая запись\n")
