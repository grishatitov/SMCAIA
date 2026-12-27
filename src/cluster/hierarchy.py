from collections import Counter

from scipy.cluster.hierarchy import cut_tree, linkage
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_distances


class Hierarchy:
    def __init__(self, vectors, max_clusters=20, min_clusters=2, min_size=3):
        if not 2 <= min_clusters <= max_clusters or min_size < 1:
            raise ValueError("Нужно 2 ≤ MIN_CLUSTERS ≤ MAX_CLUSTERS и MIN_CLUSTER_SIZE ≥ 1")
        n = len(vectors)
        self.tree = []
        self.labels = [None] * n
        self.count = 0
        self.scores = {}
        self.score = None
        if n < 2:
            return

        self.tree = linkage(vectors, method="ward", metric="euclidean")
        upper = min(max_clusters, n // min_size, n - 1)
        if upper < min_clusters:
            return

        # Один и тот же набор расстояний используется для всех срезов дерева.
        matrix = cosine_distances(vectors)
        counts = list(range(min_clusters, upper + 1))
        cuts = cut_tree(self.tree, n_clusters=counts)
        for k, labels in zip(counts, cuts.T):
            if min(Counter(labels).values()) < min_size:
                continue
            score = float(silhouette_score(matrix, labels, metric="precomputed"))
            self.scores[k] = score
            if self.score is None or score > self.score:
                self.score = score
                self.count = k
                self.labels = labels.tolist()
