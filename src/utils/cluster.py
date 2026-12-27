import csv
from collections import defaultdict
from html import escape
from textwrap import wrap

from sklearn.metrics.pairwise import cosine_similarity

from . import DATA
from .text import Text


class ClusterChart:
    @classmethod
    def export(cls, paths):
        for path in paths:
            groups = defaultdict(list)
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream, delimiter=";"):
                    groups[int(row["cluster"] or 0)].append(row)
            Text.write(path.with_suffix(".svg"), cls.svg(path.stem, groups))

    @staticmethod
    def color(value):
        if value < 0:
            return "#ffe1c9"
        return "rgb({},{},{})".format(round(240 - 233 * value),
                                      round(247 - 157 * value), round(250 - 139 * value))

    @classmethod
    def svg(cls, title, groups):
        count = sum(map(len, groups.values()))
        width = max(1040, 620 + 44 * max(map(len, groups.values()), default=0), len(title) * 24 + 80)
        lines = []

        def text(x, y, label, size=14, color="#18344b", bold=False, center=False):
            anchor = "middle" if center else "start"
            weight = "bold" if bold else "normal"
            lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                         f'font-weight="{weight}" fill="{color}">{escape(str(label))}</text>')

        text(32, 42, title, 26, bold=True)
        text(32, 72, f"Статей в группе: {count}     •     Кластеров: {len(groups.keys() - {0})}", 16)
        text(32, 102, "Косинусное сходство Doc2Vec. Слева — номер столбца, в скобках — номер в списке литературы.")
        text(32, 126, "Чем темнее ячейка, тем выше сходство. Оранжевый — ниже нуля. Прочерк — та же статья.")
        y = 156
        for number, rows in sorted(groups.items()):
            rows = sorted(rows, key=lambda row: row["title"].casefold())
            text(32, y + 22, f"Кластер {number}" if number else "Без кластера", 19, bold=True)
            text(182, y + 22, f"Статей: {len(rows)}", color="#49677d")
            scores = None
            if len(rows) == 1:
                text(590, y + 22, "Нет пары для сравнения")
            elif all(row.get("vector") for row in rows):
                vectors = [[float(v) for v in row["vector"].split()] for row in rows]
                scores = cosine_similarity(vectors)
                for j in range(len(rows)):
                    text(612 + 44 * j, y + 22, j + 1, bold=True, center=True)
            else:
                text(590, y + 22, "Нет векторов в CSV. Повторите этап cluster.")
            y += 36
            for i, row in enumerate(rows):
                article = row["title"] or row["id"]
                if row.get("reference", "").isdigit():
                    article += f" [{row['reference']}]"
                title_lines = wrap(article, width=63)
                height = max(40, 18 * len(title_lines) + 14)
                middle = y + height // 2 + 5
                lines.append(f'<rect x="32" y="{y}" width="554" height="{height-2}" fill="#f1f5f8"/>')
                text(54, middle, i + 1, bold=True, center=True)
                for line, label in enumerate(title_lines):
                    text(78, middle + 18 * line - 9 * (len(title_lines) - 1), label)
                if scores is not None:
                    for j, value in enumerate(scores[i]):
                        x = 590 + 44 * j
                        color = "#e5ebef" if i == j else cls.color(value)
                        lines.append(f'<rect x="{x}" y="{y}" width="42" height="{height-2}" fill="{color}"/>')
                        label = "—" if i == j else f"{value:.2f}"
                        ink = "white" if i != j and value >= 0.62 else "#18344b"
                        text(x + 21, middle, label, 13, ink, center=True)
                y += height
            y += 28
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y}" '
            f'viewBox="0 0 {width} {y}" font-family="Arial, sans-serif">',
            f'<title>Сходство статей — {escape(title)}</title>',
            '<rect width="100%" height="100%" fill="white"/>',
            *lines, "</svg>",
        ])


if __name__ == "__main__":
    ClusterChart.export((DATA / "cluster").rglob("*.csv"))
