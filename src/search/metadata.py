import os
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
from xml.etree.ElementTree import ParseError

import requests

from source import sources
from utils import DATA, config, normalize, read, terms, write

SEARCH = DATA / "search"
NETWORK_ERRORS = (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError)


def retry_after(response):
    value = response.headers.get("Retry-After", "").strip()
    if value.isdecimal():
        return int(value)
    try:
        return (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
    except (TypeError, ValueError, OverflowError):
        return 0


def retry(request, *args):
    """До пяти попыток, включая первый запрос."""
    for delay in (1, 2, 4, 8):
        try:
            return request(*args)
        except requests.RequestException as error:
            if error.response is not None and error.response.status_code == 429:
                delay = max(delay, retry_after(error.response))
            elif not isinstance(error, NETWORK_ERRORS):
                raise
        time.sleep(delay)
    return request(*args)


class Metadata:
    def __init__(self):
        search = config("search")
        self.keys = search["keys"]
        self.minus = search.get("minus", [])
        self.errors = []

    def fetch(self, name, source):
        for query in self.keys:
            try:
                for article in retry(source.results, query):
                    yield query, article
            except (requests.RequestException, ParseError, KeyError, ValueError, TypeError, IndexError) as error:
                status = getattr(getattr(error, "response", None), "status_code", None)
                self.errors.append(f"{name} / {query}: {status or type(error).__name__}")
                if status in {401, 403, 429}:
                    break

    def collect(self, item):
        name, source = item
        rows = []
        for query, article in self.fetch(name, source):
            if article["title"]:
                rows.append(dict(article, source=name, query=query))
        print(name, len(rows), flush=True)
        return rows

    def run(self):
        clients = sources()
        with ThreadPoolExecutor(max_workers=5) as pool:
            raw = [x for group in pool.map(self.collect, clients.items()) for x in group]
        if not raw and self.errors:
            raise RuntimeError("Поиск не дал данных. " + ", ".join(self.errors))
        self.save(raw, clients)

    def save(self, raw, clients):
        articles = self.screen(raw)
        first = next(iter(clients.values()))
        report = dict(date=datetime.now(timezone.utc).isoformat(), keys=self.keys,
                      dates=[first.start.isoformat(), first.end.isoformat()], limit=int(os.getenv("LIMIT", first.limit)),
                      arxiv_limit=int(os.getenv("ARXIV_LIMIT", first.limit)),
                      reasons=dict(Counter(x["reason"] for x in articles if x["reason"])),
                      sources={name: sum(x["source"] == name for x in raw) for name in clients},
                      errors=self.errors, identified=len(raw), duplicates=len(raw)-len(articles),
                      screened=len(articles), excluded_metadata=sum(bool(x["reason"]) for x in articles))
        for paper in articles:
            paper["run"] = report["date"]
            write(record_path(paper), paper)
        save_report(report)

    @staticmethod
    def deduplicate(raw):
        index, articles = {}, []
        for x in raw:
            title = normalize(x["title"])
            keys = ["title:" + title]
            if x["doi"]:
                keys.append("doi:" + x["doi"])
            paper = next((index[k] for k in keys if k in index), None)
            if paper is None:
                uid = sha256(title.encode()).hexdigest()[:16]
                paper = dict(x, id=uid, origins=[], links=[])
                articles.append(paper)
            for k in keys:
                index[k] = paper
            paper["origins"].append([x["source"], x["query"]])
            if x["pdf"] and x["pdf"] not in paper["links"]:
                paper["links"].append(x["pdf"])
            if x.get("journal") and (x.get("volume") or x.get("pages")) and paper.get("journal") == "arXiv":
                for key in ("journal", "volume", "issue", "pages", "language", "year", "doi"):
                    paper[key] = x.get(key)
            for field in ("abstract", "doi", "authors"):
                if not paper[field]:
                    paper[field] = x[field]
        return articles

    def validate(self, paper):
        words = terms(paper["title"] + " " + paper["abstract"])
        return [q for q in self.keys if terms(q) <= words]

    def excluded(self, paper):
        words = terms(paper["title"] + " " + paper["abstract"])
        return [q for q in self.minus if terms(q) <= words]

    def screen(self, raw):
        articles = self.deduplicate(raw)
        path = SEARCH / "exclusions.json"
        exclusions = read(path) if path.exists() else {}
        for paper in articles:
            paper["matches"] = self.validate(paper)
            if self.excluded(paper):
                paper["reason"] = "Минус-слово"
            elif paper["matches"]:
                paper["reason"] = exclusions.get(paper["id"], "")
            else:
                paper["reason"] = "Нет совпадения"
        return articles


def record_path(paper):
    return SEARCH / "metadata" / paper["source"] / (paper["id"] + ".json")


def records():
    date = read(SEARCH / "prisma.json")["date"]
    for path in sorted(SEARCH.glob("metadata/*/*.json")):
        paper = read(path)
        if paper["run"] == date:
            yield paper


def save_report(report):
    write(SEARCH / "prisma.json", report)
    write(DATA / "prisma.json", report)
    labels = dict(date="Дата UTC", dates="Период", years="Годы", limit="Лимит на запрос", arxiv_limit="Лимит arXiv", sources="Источники",
                  reasons="Причины исключения записей",
                  identified="Найдено", duplicates="Дубликаты метаданных", screened="Проверено записей",
                  excluded_metadata="Исключено по метаданным", sought="Запрошено текстов",
                  unavailable="Не получено", assessed="Проверено текстов",
                  duplicates_fulltext="Дубликаты полных текстов", missing_keywords="Нет ключевых слов в основном тексте",
                  excluded_fulltext="Исключено по тексту", excluded="Всего исключено",
                  included="Включено", coded="Закодировано", clusters="Кластеров",
                  silhouette="Средний силуэт", errors="Ошибки")
    lines = [f"{label} — {report[k]}" for k, label in labels.items() if k in report]
    write(DATA / "prisma.txt", "\n".join(["PRISMA 2020", *lines]))
