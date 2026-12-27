import csv


class CSV:
    columns = ["id", "source", "cluster", "title", "keywords", "reference", "citation", "pdf", "vector"]

    @staticmethod
    def article_count(path):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, delimiter=";")
            return len({row["id"] for row in rows if row["id"]})

    @staticmethod
    def write(path, columns, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(columns)
            writer.writerows(rows)
