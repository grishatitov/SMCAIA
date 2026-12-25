import time

from .base import Source


class Crossref(Source):
    def search(self, query):
        params = {"query.title": query, "rows": min(self.limit, 100),
                  "filter": f"from-pub-date:{self.start},until-pub-date:{self.end}",
                  "select": "title,author,DOI,issued,abstract,link,URL,container-title,volume,issue,page"}
        time.sleep(1)
        yield from self.parse(self.get(params).json()["message"]["items"])

    def parse(self, items):
        for x in items:
            authors = "; ".join((a.get("given", "") + " " + a.get("family", "")).strip()
                                for a in x.get("author", []))
            pdf = next((a["URL"] for a in x.get("link", [])
                        if "pdf" in a.get("content-type", "")), "")
            published = "-".join(str(part).zfill(2) for part in x["issued"]["date-parts"][0])
            paper = self.article((x.get("title") or [""])[0], published,
                               authors, x.get("abstract"), x.get("DOI"), pdf, x.get("URL"))
            yield dict(paper, journal=(x.get("container-title") or [""])[0],
                       volume=x.get("volume"), issue=x.get("issue"), pages=x.get("page"),
                       language=x.get("language"), people=x.get("author", []))
