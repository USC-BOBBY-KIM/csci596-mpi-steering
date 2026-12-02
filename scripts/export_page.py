"""Embed the project's styles, fonts and figures in an offline HTML copy."""

import argparse
import base64
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.stylesheet = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "img":
            self.images.append((self.get_starttag_text(), fields["src"]))
        elif tag == "link" and fields.get("rel") == "stylesheet":
            self.stylesheet = self.get_starttag_text(), fields["href"]


def data_uri(path, mime):
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def export(output):
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    resources = Resources()
    resources.feed(html)
    css_tag, css_path = resources.stylesheet
    stylesheet = ROOT / css_path
    css = stylesheet.read_text(encoding="utf-8")

    def embed_font(match):
        return 'url("' + data_uri(stylesheet.parent / match.group(1), "font/otf") + '")'

    css = re.sub(r'url\("([^"]+\.otf)"\)', embed_font, css)
    fonts = stylesheet.parent / "fonts"
    notices = [path.read_text(encoding="utf-8") for path in
               (fonts / "NOTICE.txt", fonts / "GUST-FONT-LICENSE.TXT")]
    css += "\n/*\n" + "\n".join(notices) + "\n*/\n"
    html = html.replace(css_tag, "<style>\n" + css + "</style>")
    for tag, path in resources.images:
        html = html.replace(tag, tag.replace(path, data_uri(ROOT / path, "image/png")))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
