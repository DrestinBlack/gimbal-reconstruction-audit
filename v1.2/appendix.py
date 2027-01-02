"""Export the offline illustrated appendix as native GitHub Markdown."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path

names = iter(["sampling", "optical-area", "screen-replay", "partition",
              "cut-sensitivity", "axis-change"])


class Appendix(HTMLParser):
    def __init__(self):
        super().__init__()
        self.body = False
        self.text = ""
        self.row = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "h1":
            self.body = True
            self.text += "# "
        if not self.body:
            return
        if tag == "h2":
            self.text += "## "
        if tag == "aside":
            self.text += "> "
        if tag == "a":
            self.link = props["href"].replace("#new", "#7-can-a-model-get-the-area-and-the-axes-right")
            self.text += "["
        if tag == "b":
            self.text += "**"
        if tag == "tr":
            self.row = []
            self.header = False
        if tag == "th":
            self.header = True
        if tag in ("th", "td"):
            self.row.append("")
        if tag == "img":
            name = f"figures/{next(names)}.png"
            Path(name).write_bytes(b64decode(props["src"].split(",")[1]))
            self.text += f'![{props["alt"]}]({name})\n\n'

    def handle_data(self, data):
        if not self.body or not data.strip():
            return
        if self.row:
            self.row[-1] += data
        else:
            self.text += data

    def handle_endtag(self, tag):
        if not self.body:
            return
        if tag in ("p", "h1", "h2", "aside"):
            self.text = self.text.rstrip() + "\n\n"
        if tag == "h1":
            self.text += "[Version 1.2](README.md) · Tests 1–10 · [Data and methods](REPRODUCE.md)\n\n"
        if tag == "b":
            self.text += "**"
        if tag == "a":
            self.text += f"]({self.link})"
        if tag == "tr":
            self.text += "| " + " | ".join(self.row) + " |\n"
            if self.header:
                self.text += "|" + "---|" * len(self.row) + "\n"
            self.row = []
        if tag == "table":
            self.text += "\n"


if __name__ == "__main__":
    doc = Appendix()
    doc.feed(Path("Gimbal-1.2-Review.html").read_text(encoding="utf-8"))
    Path("APPENDIX.md").write_text(doc.text.rstrip() + "\n", encoding="utf-8")
