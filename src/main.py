import argparse
import os

from cluster import Cluster
from compile import Compile
from search import Search

STAGES = {"search": Search, "compile": Compile, "cluster": Cluster}


def main():
    parser = argparse.ArgumentParser()
    commands = {**STAGES, **Search.steps}
    parser.add_argument("stage", nargs="?", choices=commands)
    stage = parser.parse_args().stage
    dev = os.getenv("DEV", "false").lower()
    if dev not in {"true", "false"}:
        parser.error("DEV должен быть true или false")
    if dev == "true" and not stage:
        parser.error("Укажите этап разработки")
    for name in [stage] if dev == "true" else STAGES:
        print(name, flush=True)
        commands[name]().run()


if __name__ == "__main__":
    main()
