import json

from .text import Text


class JSON:
    @staticmethod
    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))

    @staticmethod
    def write(path, value):
        Text.write(path, json.dumps(value, ensure_ascii=False, indent=2))
