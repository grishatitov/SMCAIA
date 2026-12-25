import re
from calendar import monthrange
from dataclasses import dataclass
from datetime import date

import requests

from utils import terms


@dataclass
class Source:
    url: str
    token: str
    start: date
    end: date
    limit: int

    def get(self, params, headers=None):
        response = requests.get(self.url, params=params, headers=headers, timeout=35)
        response.raise_for_status()
        return response

    def in_period(self, published):
        # Неполная дата подходит, только если весь месяц или год входит в период.
        try:
            if len(published) == 4:
                year = int(published)
                return self.start <= date(year, 1, 1) and date(year, 12, 31) <= self.end
            if len(published) == 7:
                first = date.fromisoformat(published + "-01")
                last = first.replace(day=monthrange(first.year, first.month)[1])
                return self.start <= first and last <= self.end
            return self.start <= date.fromisoformat(published) <= self.end
        except ValueError:
            return False

    def results(self, query):
        rows = [row for row in self.search(query) if self.in_period(row["published"])]
        limit = self.limit
        if len(rows) <= limit:
            return rows
        words = terms(query)

        def score(row):
            title = terms(row["title"])
            return (len(words & (title | terms(row["abstract"]))), len(words & title), -row["year"])

        return sorted(rows, key=score, reverse=True)[:limit]

    def article(self, title, published, authors="", abstract="", doi="", pdf="", url=""):
        published = str(published or "")[:10]
        doi = (doi or "").lower().removeprefix("https://doi.org/")
        if doi.startswith("10.18653/v1/"):
            pdf = "https://aclanthology.org/" + re.sub(r"^([a-z])(?=\d{2}-)", lambda m: m[1].upper(), doi.split("/")[-1]) + ".pdf"
        year = int(published[:4]) if published[:4].isdigit() else 0
        return dict(title=" ".join((title or "").split()), year=year, published=published,
                    authors=authors, abstract=" ".join(re.sub("<[^>]+>", " ", abstract or "").split()),
                    doi=doi, pdf=pdf or "", url=url or ("https://doi.org/" + doi if doi else ""))
