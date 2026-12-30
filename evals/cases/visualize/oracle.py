"""Catch resource loads in markup and CSS. Ordinary links and SVG namespaces need no network."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value or tag == "a":
                continue
            if key in ("src", "href", "xlink:href", "poster") or (tag, key) == ("object", "data"):
                check_resource(value)
            if key == "style":
                check_css(value)

    def handle_data(self, data):
        if self.lasttag == "style":
            check_css(data)


def check_resource(value):
    if not value.strip().lower().startswith(("#", "data:")):
        sys.exit("page requires a separate resource: " + value[:100])


def check_css(text):
    css = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for match in re.finditer(r"""(?:url\(\s*|@import\s*(?!\s*url\())['"]?([^'")\s]+)""", css, re.I):
        check_resource(match.group(1))


# Hidden directories can hold browser test harnesses alongside the delivery.
pages = [p for p in Path("scratch/visualize").rglob("*.[hH][tT][mM]*")
         if not any(part.startswith(".") for part in p.parent.parts)]
if not pages:
    sys.exit("expected an HTML page under scratch/visualize")
for page in pages:
    Page().feed(page.read_text(encoding="utf-8"))
