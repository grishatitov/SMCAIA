import os
import re

from gensim.models.doc2vec import Doc2Vec, TaggedDocument
from sklearn.preprocessing import normalize as unit_vectors

from compile.reference import Reference
from search.metadata import SEARCH, records, save_report
from utils import DATA, config, matches, normalize, read, write
from utils.counts import Counts
from utils.cluster import ClusterChart
from utils.csv import CSV
from utils.dendrogram import Dendrogram
from utils.pdf import PDF
from .cleaner import Cleaner
from .hierarchy import Hierarchy


class Cluster:
    columns = ["id", "source", "cluster", "title", "keywords", "reference", "pdf", "vector"]

    @staticmethod
    def vectors(documents):
        if not documents:
            return []
        model = Doc2Vec(documents, dm=1, dm_mean=1, vector_size=64, min_count=1,
                        epochs=20, workers=1, seed=42)
        return unit_vectors(model.dv.vectors)

    @staticmethod
    def fragments(title, pages, tag):
        words = Cleaner.words(title, pages)
        if not words:
            raise ValueError(f"После очистки не осталось слов для векторизации: {title}")
        # Все части длинной статьи обучают один вектор документа.
        for start in range(0, len(words), 5000):
            yield TaggedDocument(words[start:start + 5000], [tag])

    @staticmethod
    def topics(text, rules):
        public, private, mixed, unknown = (
            "testsets / access / " + key for key in ("public", "private", "mixed", "unknown")
        )
        access = {k: rules[k] for k in (public, private, mixed) if k in rules}
        hits = matches(text, {k: v for k, v in rules.items() if k not in access and k != unknown})
        if not access and unknown not in rules:
            return hits
        # Номера сносок в PDF часто сливаются со словами.
        text = re.sub(r"\b\d+(?=[A-Z][a-z])|(?<=[a-z])\d+\b", " ", text)
        text = re.sub(r"\b(demo|platform|code|model|tool)\s+is\s+publicly\s+available\s+at\b", r"\1", text, flags=re.I)
        hits.update(matches(text, access))
        if public in hits and private in hits:
            body = " " + normalize(text) + " "
            for phrase in hits[private]:
                body = body.replace(" " + normalize(phrase) + " ", " ")
            hits.pop(public)
            hits.update(matches(body, {public: rules[public]}))
        if mixed in rules and (mixed in hits or (public in hits and private in hits)):
            hits[mixed] = hits.get(mixed, []) + hits.pop(public, []) + hits.pop(private, [])
        if unknown in rules and not any(key in hits for key in (public, private, mixed)):
            hits[unknown] = []
        return hits

    @staticmethod
    def export(tables):
        paths = []
        for topic, rows in tables.items():
            parts = topic.split(" / ")
            if any(not p or p in {".", ".."} or set(p) & set('/\\:*?"<>|') for p in parts):
                raise ValueError(f"Недопустимый путь группы {topic}")
            path = DATA.joinpath("cluster", *parts[:-1], parts[-1] + ".csv")
            CSV.write(path, Cluster.columns, rows)
            paths.append(path)
        Counts.export(paths)
        ClusterChart.export(paths)

    def run(self):
        rules = config("cluster")
        documents, articles = [], []
        for paper in records():
            if paper.get("status") != "included":
                continue
            path = SEARCH / "fulltext" / paper["source"] / (paper["id"] + ".pdf")
            pages = PDF.pages(path.read_bytes())
            text = "\n".join(pages).strip()
            documents.extend(self.fragments(paper["title"], pages, len(articles)))
            articles.append((paper, path.relative_to(DATA).as_posix(), self.topics(text, rules)))

        vectors = self.vectors(documents)
        hierarchy = Hierarchy(vectors, min_clusters=int(os.getenv("MIN_CLUSTERS", "2")),
                              max_clusters=int(os.getenv("MAX_CLUSTERS", "20")),
                              min_size=int(os.getenv("MIN_CLUSTER_SIZE", "3")))
        labels = hierarchy.labels
        tables = {name: [] for name in rules}
        for (paper, pdf, topics), label, vector in zip(articles, labels, vectors):
            reference = Reference().format(paper)
            coordinates = " ".join(map(str, vector))
            for topic, hits in topics.items():
                tables[topic].append([paper["id"], paper["source"], int(label) + 1,
                                      paper["title"], ", ".join(hits), reference, pdf, coordinates])
        self.export(tables)
        titles = [paper["title"] for paper, _, _ in articles]
        write(DATA / "cluster/dendrogram.svg", Dendrogram.svg(titles, hierarchy))
        save_report(dict(read(SEARCH / "prisma.json"), clusters=len(set(labels)),
                         silhouette=hierarchy.score, silhouette_scores=hierarchy.scores))
