"""Fails when a page of the built site links to a file of the site that is not there."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

SITE = Path(__file__).resolve().parent.parent / "docs"


class References(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.found.append(value)


def target(reference: str) -> Path | None:
    """The file a reference within the site points at; None for one outside it."""
    parsed = urlparse(reference)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/"):
        return None
    path = SITE / parsed.path.lstrip("/")
    return path / "index.html" if parsed.path.endswith("/") else path


def main() -> int:
    broken = []
    pages = sorted(SITE.rglob("*.html"))
    for page in pages:
        parser = References()
        parser.feed(page.read_text(encoding="utf-8"))
        for reference in parser.found:
            path = target(reference)
            if path is not None and not path.is_file():
                broken.append(f"{page.relative_to(SITE)}: {reference}")
    for line in broken:
        sys.stderr.write(f"broken link: {line}\n")
    sys.stdout.write(f"{len(pages)} pages, {len(broken)} broken links\n")
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
