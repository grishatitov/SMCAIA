import re
import time
from xml.etree import ElementTree

from .base import Source


class Arxiv(Source):
    def search(self, query):
        time.sleep(3.1)
        words = " AND ".join("all:" + w for w in re.findall(r"\w+", query))
        dates = f"submittedDate:[{self.start:%Y%m%d}0000 TO {self.end:%Y%m%d}2359]"
        response = self.get({"search_query": f"{words} AND {dates}", "max_results": 200,
                             "sortBy": "submittedDate", "sortOrder": "ascending"})
        for x in ElementTree.fromstring(response.content).findall("{*}entry"):
            url = x.findtext("{*}id").replace("http:", "https:")
            url = re.sub(r"v\d+$", "", url)
            authors = "; ".join(a.text for a in x.findall("{*}author/{*}name"))
            yield self.article(x.findtext("{*}title"), x.findtext("{*}published"), authors,
                               x.findtext("{*}summary"), x.findtext("{*}doi"),
                               url.replace("/abs/", "/pdf/"), url)
