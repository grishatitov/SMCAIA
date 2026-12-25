from html import escape
from math import ceil

from . import DATA
from .csv import CSV
from .text import Text


class Counts:
    @classmethod
    def export(cls, paths):
        folders = {}
        for path in sorted(paths):
            folders.setdefault(path.parent, {})[path.stem] = CSV.article_count(path)
        for folder, counts in folders.items():
            Text.write(folder / "counts.svg", cls.svg(folder.name, counts))

    @staticmethod
    def svg(title, counts):
        slot = max(120, 10 * max(map(len, counts)) + 24, 450 // len(counts))
        right = 90 + slot * len(counts)
        width = max(right + 30, 16 * len(title) + 60)
        peak = max(counts.values())
        step = max(1, ceil(peak / 5))
        top = max(1, ceil(peak / step)) * step
        scale = 280 / top
        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 460" '
            f'width="{width}" height="460" font-family="Arial, sans-serif" '
            'font-size="15" fill="#21364b" text-anchor="middle">',
            f'<title>Число статей по группам — {escape(title)}</title>',
            '<rect width="100%" height="100%" fill="white"/>',
            f'<text x="{width/2}" y="36" font-size="22" font-weight="bold">{escape(title)}</text>',
            '<text transform="translate(24 222) rotate(-90)">Число статей</text>',
            f'<text x="{(90+right)/2}" y="440">Группа</text>',
        ]
        for value in range(0, top + 1, step):
            y = 360 - value * scale
            lines.append(f'<path d="M90 {y} H{right}" stroke="#d7e1eb"/>')
            lines.append(f'<text x="78" y="{y+5}" text-anchor="end">{value}</text>')
        lines.append(f'<path d="M90 80 V360 H{right}" fill="none" stroke="#64788b"/>')
        for index, (name, count) in enumerate(counts.items()):
            x = 90 + (index + 0.5) * slot
            height = count * scale
            lines.extend([
                f'<rect x="{x-36}" y="{360-height}" width="72" height="{height}" fill="#186d91"/>',
                f'<text x="{x}" y="{350-height}" font-weight="bold">{count}</text>',
                f'<text x="{x}" y="388">{escape(name)}</text>',
            ])
        return "\n".join(lines + ["</svg>"])


if __name__ == "__main__":
    Counts.export((DATA / "cluster").rglob("*.csv"))
