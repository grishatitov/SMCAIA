import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import groupby

import pymupdf
import requests

from source.pmc import PMC
from utils import normalize, read, terms, write
from utils.pdf import PDF
from .metadata import SEARCH, records, record_path, retry, save_report


class Fulltext:
    def __init__(self):
        self.last_request = 0

    def download(self, url):
        if url.startswith("https://arxiv.org/"):
            time.sleep(max(0, 3.1 - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
        with requests.get(url, stream=True, timeout=30) as response:
            response.raise_for_status()
            content = bytearray()
            for block in response.iter_content(131072):
                content.extend(block)
                if len(content) > 80 * 1024**2:
                    raise ValueError("size")
        if b"%PDF-" not in content[:1024]:
            raise ValueError("format")
        return content

    def retrieve(self, paper):
        path = SEARCH / "fulltext" / paper["source"] / (paper["id"] + ".pdf")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            try:
                return PDF.text(path.read_bytes()), paper.get("retrieval", "")
            except (ValueError, RuntimeError, pymupdf.FileDataError):
                pass
        reason = "no_url"
        for url in [*paper["links"], None]:
            try:
                if not url:
                    if not paper["doi"]:
                        break
                    url = retry(PMC.open_pdf, paper["doi"])
                    if not url:
                        break
                if url.startswith("https://arxiv.org/pdf/"):
                    url = re.sub(r"v\d+$", "", url)
                content = retry(self.download, url)
                body = PDF.text(content)
                if body:
                    path.write_bytes(content)
                    paper.update(size=len(content), retrieval=url)
                    return body, url
                reason = "empty_text"
            except requests.RequestException as error:
                reason = str(getattr(error.response, "status_code", type(error).__name__))
            except (ValueError, RuntimeError, pymupdf.FileDataError):
                reason = "invalid_pdf"
        return "", reason

    @staticmethod
    def validate(body, queries):
        """Все слова до библиографии, строгое большинство рядом в основной части."""
        text = re.split(r"(?im)^\s*(?:\d+\.?\s*)?(?:references|bibliography|литература|список литературы)\s*$",
                        body, maxsplit=1)[0]
        main = re.split(r"(?im)^\s*(?:1\.?\s*)?(?:introduction|введение)\s*$", text, maxsplit=1)[-1]
        words = terms(text)
        tokens = normalize(main).split()
        keys = {q: terms(q) for q in queries}
        hits = set()
        for start in range(0, len(tokens), 100):
            block = terms(" ".join(tokens[start:start + 200]))
            for query, required in keys.items():
                if required <= words and 2 * len(required & block) > len(required):
                    hits.add(query)
        return [q for q in queries if q in hits]

    @staticmethod
    def deduplicate(papers):
        seen = {}
        for paper in papers:
            paper.pop("duplicate_of", None)
            if paper["status"] != "included":
                continue
            original = seen.setdefault(paper["text_hash"], paper["id"])
            if original != paper["id"]:
                paper.update(status="duplicate_fulltext", duplicate_of=original)

    def process(self, papers):
        for paper in papers:
            body, paper["retrieval"] = self.retrieve(paper)
            paper["fulltext_matches"] = self.validate(body, paper["matches"])
            paper["status"] = "unavailable"
            paper.pop("text_hash", None)
            if body:
                paper["text_hash"] = sha256(normalize(body).encode()).hexdigest()
                paper["status"] = "included" if paper["fulltext_matches"] else "excluded_fulltext"

    def run(self, offline=False):
        papers = [x for x in records() if not x["reason"]]
        pending = [x for x in papers if not offline or x.get("status") != "unavailable"]
        batches = [list(group) for _, group in groupby(pending, key=lambda x: x["source"])]
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(self.process, batches))
        self.deduplicate(papers)
        for paper in papers:
            write(record_path(paper), paper)
        counts = Counter(x["status"] for x in papers)
        excluded = counts["excluded_fulltext"] + counts["duplicate_fulltext"]
        report = read(SEARCH / "prisma.json")
        report.update(sought=len(papers), unavailable=counts["unavailable"],
                      assessed=len(papers)-counts["unavailable"], included=counts["included"],
                      duplicates_fulltext=counts["duplicate_fulltext"], missing_keywords=counts["excluded_fulltext"],
                      excluded_fulltext=excluded,
                      excluded=report["excluded_metadata"] + excluded)
        for key in ("coded", "clusters", "silhouette", "silhouette_scores"):
            report.pop(key, None)
        save_report(report)
