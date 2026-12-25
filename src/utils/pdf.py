import re

import pymupdf


class PDF:
    @staticmethod
    def pages(content):
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            pages = []
            for page in doc:
                blocks = [b[4].strip() for b in page.get_text("blocks") if b[6] == 0]
                text = "\n\n".join(blocks)
                pages.append(re.sub(r"(?<=\w)-\s*\n(?=\w)", "", text))
            return pages

    @classmethod
    def text(cls, content):
        return "\n".join(cls.pages(content)).strip()
