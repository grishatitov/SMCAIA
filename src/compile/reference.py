import os
import re


class Reference:
    @staticmethod
    def start():
        return int(os.getenv("REFERENCE_FROM", "1"))

    @classmethod
    def format_list(cls, references):
        return "\n".join(f"{number}. {text}" for number, text in enumerate(references, cls.start()))

    @staticmethod
    def author(person):
        if person.get("name"):
            return person["name"]
        initials = "".join(word[0].upper() + "." for word in
                           re.findall(r"[^\W\d_]+", person.get("given") or ""))
        return f"{person.get('family', '')} {initials}".strip()

    def format(self, paper):
        names = [self.author(a) for a in paper.get("people", [])]
        if not names:
            for name in (paper.get("authors") or "").split(";"):
                words = name.strip().split()
                if words:
                    names.append(self.author(dict(family=words[-1], given=" ".join(words[:-1]))))
        authors = ", ".join(filter(None, names))
        title = paper["title"]
        language = paper.get("language")
        russian = language in {"ru", "rus"} if language else bool(re.search("[А-Яа-яЁё]", title))
        journal = paper.get("journal") or ("arXiv" if "arxiv.org/abs/" in paper.get("url", "") else "")
        head = f"{authors} {title}".strip()
        if journal:
            head += " // " + journal
        parts = [head.rstrip("."), str(paper["year"])]
        if paper.get("volume"):
            parts.append(("Т. " if russian else "Vol. ") + str(paper["volume"]))
        if paper.get("issue"):
            issue = "№" + str(paper["issue"])
            if paper.get("volume"):
                parts[-1] += " – " + issue
            else:
                parts.append(issue)
        if paper.get("pages"):
            parts.append(("С. " if russian else "P. ") + str(paper["pages"]))
        doi = paper.get("doi")
        if not doi and paper.get("url", "").startswith("https://arxiv.org/abs/"):
            doi = "10.48550/arXiv." + re.sub(r"v\d+$", "", paper["url"].split("/abs/")[1])
        if doi:
            parts.append("DOI: " + doi)
        elif paper.get("url"):
            parts.append(paper["url"])
        return ". – ".join(parts)
