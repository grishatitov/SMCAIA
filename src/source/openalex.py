import os

from .base import Source


class OpenAlex(Source):
    def search(self, query):
        params = {"per_page": 100, "sort": "cited_by_count:desc",
                  "filter": (f"from_publication_date:{self.start},to_publication_date:{self.end},"
                             f"title_and_abstract.search:{query}"),
                  "api_key": self.token or None, "mailto": os.getenv("MAILTO")}
        for x in self.get(params).json()["results"]:
            index = x.get("abstract_inverted_index") or {}
            positions = sorted((i, word) for word, places in index.items() for i in places)
            authors = "; ".join(a["author"]["display_name"] or "" for a in x["authorships"])
            pdf = next((a["pdf_url"] for a in x["locations"] if a.get("pdf_url")), "")
            paper = self.article(x["title"], x.get("publication_date") or x.get("publication_year"), authors,
                               " ".join(w for _, w in positions), x["doi"], pdf, x["id"])
            info = x.get("biblio") or {}
            journal = (x.get("primary_location") or {}).get("source") or {}
            pages = "-".join(dict.fromkeys(filter(None, [info.get("first_page"), info.get("last_page")])))
            yield dict(paper, journal=journal.get("display_name"), volume=info.get("volume"),
                       issue=info.get("issue"), language=x.get("language"), pages=pages)
