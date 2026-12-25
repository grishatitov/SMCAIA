from .base import Source


class EuropePMC(Source):
    def search(self, query):
        params = {"query": f"TITLE_ABS:({query}) AND FIRST_PDATE:[{self.start} TO {self.end}]",
                  "format": "json", "resultType": "core", "pageSize": min(self.limit, 2)}
        for x in self.get(params).json()["resultList"]["result"]:
            links = x.get("fullTextUrlList", {}).get("fullTextUrl", [])
            pdf = next((a["url"] for a in links if a.get("documentStyle") == "pdf"), "")
            yield self.article(x.get("title"), x.get("firstPublicationDate") or x.get("pubYear"), x.get("authorString"),
                               x.get("abstractText"), x.get("doi"), pdf)
