import re
import unicodedata
from pathlib import Path

from dotenv import load_dotenv

from .json import JSON
from .text import Text

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
load_dotenv(ROOT / ".env")


read = JSON.read


def write(path, value):
    writer = JSON if path.suffix == ".json" else Text
    writer.write(path, value)


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.findall(r"\w+", text))


def terms(text):
    return {word.removesuffix("s") if len(word) > 3 else word
            for word in normalize(text).split()}


def leaves(tree, path=()):
    if isinstance(tree, dict) and tree:
        for name, child in tree.items():
            yield from leaves(child, (*path, name))
    elif isinstance(tree, list) and not tree and path:
        # Пустой список — значение по умолчанию для своей группы.
        yield " / ".join(path), []
    elif isinstance(tree, list) and tree and all(isinstance(k, str) and normalize(k) for k in tree):
        yield " / ".join(path), tree
    else:
        raise ValueError(f"Ожидался непустой список ключевых слов: {path}")


def config(name):
    tree = read(ROOT / "public" / f"{name}.json")
    if name == "search":
        if not isinstance(tree, dict) or "keys" not in tree or tree.keys() - {"keys", "minus"}:
            raise ValueError(f"Неверная структура {name}.json")
        for value in tree.values():
            if not isinstance(value, list) or any(not isinstance(k, str) or not normalize(k) for k in value):
                raise ValueError(f"В {name}.json нужны списки")
        return {"keys": tree["keys"], "minus": tree.get("minus", [])}
    if not isinstance(tree, dict):
        raise ValueError(f"Неверная структура {name}.json")
    if name == "compile":
        if not tree or tree.keys() - {"quote", "reference"}:
            raise ValueError("Допустимы quote и reference")
        if not isinstance(tree.setdefault("reference", True), bool):
            raise ValueError("reference должен быть true или false")
        if "quote" in tree:
            if not isinstance(tree["quote"], list):
                raise ValueError("quote должен быть списком")
            list(leaves(tree["quote"]))
        return tree
    return dict(leaves(tree))


def matches(text, rules):
    body = " " + normalize(text) + " "
    return {name: hits for name, keys in rules.items()
            if (hits := [key for key in keys if f" {normalize(key)} " in body])}
