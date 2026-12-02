"""Export the presentation as one offline HTML file."""

import argparse
import base64
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Resources(HTMLParser):
    """Collect the exact tags whose local resources need to be embedded."""

    def __init__(self):
        super().__init__()
        self.images = []
        self.stylesheet = None
        self.script = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "img":
            self.images.append((self.get_starttag_text(), fields["src"]))
        elif tag == "source":
            self.images.append((self.get_starttag_text(), fields["srcset"]))
        elif tag == "link" and fields.get("rel") == "stylesheet":
            self.stylesheet = self.get_starttag_text(), fields["href"]
        elif tag == "script" and fields.get("src"):
            self.script = self.get_starttag_text() + "</script>", fields["src"]


def export(output):
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    resources = Resources()
    resources.feed(html)
    css_tag, css_path = resources.stylesheet
    js_tag, js_path = resources.script
    css = (ROOT / css_path).read_text(encoding="utf-8")
    font = ROOT / "assets" / "STIXGeneral.ttf"
    font_data = base64.b64encode(font.read_bytes()).decode("ascii")
    css = css.replace('url("STIXGeneral.ttf")', 'url("data:font/ttf;base64,' + font_data + '")')
    license_text = (font.parent / "LICENSE-STIX.txt").read_text(encoding="utf-8")
    css += "\n/*\n" + license_text + "\n*/\n"
    js = (ROOT / js_path).read_text(encoding="utf-8")
    html = html.replace(css_tag, "<style>\n" + css + "</style>").replace(js_tag, "")
    for tag, path in resources.images:
        data = base64.b64encode((ROOT / path).read_bytes()).decode("ascii")
        html = html.replace(tag, tag.replace(path, "data:image/png;base64," + data))
    html = html.replace("</body>", "<script>\n" + js + "</script>\n</body>")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
