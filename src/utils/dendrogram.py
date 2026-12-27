from html import escape
from math import ceil
from textwrap import wrap

from scipy.cluster.hierarchy import leaves_list


class Dendrogram:
    colors = ("#126c83", "#aa501c", "#6553ac", "#28744f", "#ac3960", "#486396")

    @classmethod
    def svg(cls, titles, hierarchy, reference_from=1):
        labels = hierarchy.labels
        tree = hierarchy.tree
        n = len(titles)
        order = leaves_list(tree) if len(tree) else range(n)
        maximum = max(0.1, ceil(tree[-1, 2] * 10) / 10) if len(tree) else 1
        result = ("Нет допустимого разбиения" if hierarchy.score is None else
                  f"Кластеров: {hierarchy.count} · Силуэт: {hierarchy.score:.4f}")
        lines = [
            '<text x="32" y="41" font-size="25" font-weight="bold">Сходство научных статей</text>',
            f'<text x="32" y="72">PV-DM · Ward · Статей: {n} · {result}</text>',
            '<text x="32" y="104">Высота объединения по методу Уорда</text>',
            '<text x="558" y="104">Кластер</text><text x="648" y="104">Название статьи</text>',
        ]
        y = 148
        nodes = {}
        for i in order:
            title = wrap(f"{titles[i] or 'Без названия'} [{reference_from + i}]", width=82)
            height = 20 * len(title) + 18
            center = y + height / 2
            label = labels[i]
            nodes[i] = (532, center, label)
            if label is not None:
                color = cls.colors[label % len(cls.colors)]
                lines.append(f'<rect x="562" y="{center-13}" width="46" height="26" rx="5" fill="{color}"/>')
                lines.append(f'<text x="585" y="{center+5}" text-anchor="middle" fill="white">{label+1}</text>')
            for j, part in enumerate(title):
                lines.append(f'<text x="648" y="{y+24+20*j}">{escape(part)}</text>')
            y += height

        for tick in range(6):
            x = 532 - 96 * tick
            lines.append(f'<path d="M{x} 144 V{y}" stroke="#dce6eb"/>')
            lines.append(f'<text x="{x}" y="133" text-anchor="middle">{maximum*tick/5:.2f}</text>')

        for index, (left, right, distance, _) in enumerate(tree, n):
            x1, y1, a = nodes[int(left)]
            x2, y2, b = nodes[int(right)]
            x = 532 - distance / maximum * 480
            label = a if a == b else None
            color = cls.colors[label % len(cls.colors)] if label is not None else "#8194a4"
            lines.append(f'<path d="M{x1} {y1} H{x} V{y2} H{x2}" fill="none" stroke="{color}" stroke-width="2"/>')
            nodes[index] = (x, (y1+y2)/2, label)
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="{y+20}" '
            f'viewBox="0 0 1480 {y+20}" font-family="Arial, sans-serif" font-size="15" fill="#18344b">',
            '<title>Дендрограмма статей</title>',
            '<rect width="100%" height="100%" fill="white"/>',
            *lines, "</svg>",
        ])
