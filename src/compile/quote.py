import re

from utils import normalize


class Quote:
    def __init__(self, keys):
        self.keys = {key: f" {normalize(key)} " for key in keys}

    def format(self, pages):
        quotes = []
        for number, page in enumerate(pages, 1):
            sentences = re.split(r"(?<=[.!?])\s+|\n\n+", page)
            for sentence in sentences:
                sentence = " ".join(sentence.split())
                text = f" {normalize(sentence)} "
                hits = [key for key, phrase in self.keys.items() if phrase in text]
                if hits:
                    quotes.append(f"[PDF {number} | {', '.join(hits)}]\n{sentence}")
        return "\n\n".join(quotes)
