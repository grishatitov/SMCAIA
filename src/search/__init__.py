from .fulltext import Fulltext
from .metadata import Metadata


class Search:
    steps = {"metadata": Metadata, "fulltext": Fulltext}

    def run(self):
        for name, step in self.steps.items():
            print(name, flush=True)
            step().run()
