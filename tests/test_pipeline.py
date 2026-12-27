import csv
import unittest
from datetime import date
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pymupdf

import main
from source import Source
from utils import read, write


class PipelineTests(unittest.TestCase):
    def test_offline_pipeline(self):
        client = Source("", "", date(2010, 2, 15), date(2026, 4, 9), 5)
        papers = [
            client.article("Climate", 2024, pdf="https://example.org/a.pdf"),
            client.article("Geology", 2024),
            client.article("Climate change", 2020),
        ]
        with pymupdf.open() as doc:
            doc.new_page().insert_text((50, 60), "Climate temperature July")
            pdf = doc.tobytes()

        with TemporaryDirectory() as folder, ExitStack() as stack:
            root = Path(folder)
            data = root / "data"
            write(root / "public/search.json", {"keys": ["climate"]})
            write(root / "public/compile.json", {"quote": ["temperature"]})
            write(root / "public/cluster.json", {"weather": {"summer": ["july"]}})

            stack.enter_context(patch.dict("os.environ", REFERENCE_FROM="12"))
            stack.enter_context(patch("utils.ROOT", root))
            for module in ("search.metadata", "compile", "cluster"):
                stack.enter_context(patch(module + ".DATA", data))
            for module in ("search.metadata", "search.fulltext", "compile", "cluster"):
                stack.enter_context(patch(module + ".SEARCH", data / "search"))
            stack.enter_context(patch("search.metadata.sources", return_value={"local": client}))
            stack.enter_context(patch.object(client, "results", return_value=papers))
            stack.enter_context(patch("search.fulltext.Fulltext.download", return_value=pdf))

            for stage in main.STAGES.values():
                stage().run()

            report = read(data / "prisma.json")
            self.assertEqual(report["dates"], ["2010-02-15", "2026-04-09"])
            self.assertEqual(report["excluded"], 1)
            self.assertEqual(report["unavailable"], 1)
            self.assertEqual(report["included"], 1)
            self.assertEqual(report["clusters"], 0)
            self.assertIsNone(report["silhouette"])
            self.assertIn("Climate [12]", (data / "cluster/dendrogram.svg").read_text(encoding="utf-8"))
            quote, = (data / "compile/quote/local").glob("*.txt")
            self.assertIn("temperature", quote.read_text(encoding="utf-8"))
            self.assertTrue((data / "compile/reference/local" / quote.name).is_file())
            self.assertTrue((data / "search/metadata/local" / (quote.stem + ".json")).is_file())
            with (data / "cluster/weather/summer.csv").open(encoding="utf-8-sig") as stream:
                row, = csv.DictReader(stream, delimiter=";")
            self.assertEqual(row["reference"], "12")
            self.assertEqual(row["cluster"], "")
            listing = (data / "compile/reference/all.txt").read_text(encoding="utf-8")
            self.assertEqual(listing.strip(), "12. " + row["citation"])
            self.assertTrue((data / "cluster/weather/counts.svg").is_file())
            chart = (data / "cluster/weather/summer.svg").read_text(encoding="utf-8")
            self.assertIn("Climate [12]", chart)
            self.assertIn("Без кластера", chart)
            self.assertIn("Кластеров: 0", chart)
            for name in ("index", "coverage.json", "search/raw.json", "search/metadata.json",
                         "search/fulltext.json", "compile/articles.json", "cluster/clusters.json"):
                self.assertFalse((data / name).exists(), name)
