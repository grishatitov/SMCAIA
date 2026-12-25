class Text:
    @staticmethod
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        temp.write_text(value.rstrip() + "\n", encoding="utf-8")
        temp.replace(path)
