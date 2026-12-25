import re
from collections import Counter

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from utils import normalize


class Cleaner:
    stopwords = ENGLISH_STOP_WORDS
    links = re.compile(r"https?://\S+|www\.\S+|\S+@\S+|\b10\.\d{4,9}/\S+", re.I)

    @staticmethod
    def margins(lines):
        return {re.sub(r"\d+", "#", line) for line in lines[:2] + lines[-2:]}

    @classmethod
    def words(cls, title, pages):
        pages = [[s.strip() for s in page.splitlines() if s.strip()] for page in pages]
        counts = Counter(line for lines in pages for line in cls.margins(lines))
        repeated = {line for line, count in counts.items() if count >= 2 and count * 2 >= len(pages)}
        body = [title]
        for lines in pages:
            for i, line in enumerate(lines):
                if (i < 2 or i >= len(lines) - 2) and re.sub(r"\d+", "#", line) in repeated:
                    continue
                body.append(line)
        text = cls.links.sub(" ", " ".join(body))
        return [word for word in normalize(text).split()
                if len(word) > 1 and word not in cls.stopwords and any(c.isalpha() for c in word)]
