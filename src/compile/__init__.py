from search.metadata import SEARCH, records, save_report
from utils import DATA, config, read, write
from utils.text import Text
from utils.pdf import PDF
from .quote import Quote
from .reference import Reference


class Compile:
    def run(self):
        rules = config("compile")
        quote = Quote(rules.get("quote", []))
        references, count = [], 0
        for paper in records():
            if paper.get("status") != "included":
                continue
            name = paper["source"] + "/" + paper["id"]
            path = SEARCH / "fulltext" / (name + ".pdf")
            pages = PDF.pages(path.read_bytes())
            if "quote" in rules:
                Text.write(DATA / "compile/quote" / (name + ".txt"), quote.format(pages))
            if rules["reference"]:
                reference = Reference().format(paper)
                Text.write(DATA / "compile/reference" / (name + ".txt"), reference)
                references.append(reference)
            count += 1
        if references:
            Text.write(DATA / "compile/reference/all.txt",
                       "\n".join(f"{number}. {reference}" for number, reference in enumerate(references, 1)))
        report = read(SEARCH / "prisma.json")
        for key in ("clusters", "silhouette", "silhouette_scores"):
            report.pop(key, None)
        save_report(dict(report, coded=count))
