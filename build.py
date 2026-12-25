"""Builds the site into docs/: every page of src/ in every language, inside one layout.

GitHub Pages serves docs/ as it is, so the built site is committed with its sources;
scripts/check.sh fails when it is out of date.
"""

from __future__ import annotations

import json
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
STATIC = ROOT / "static"
OUTPUT = ROOT / "docs"


@dataclass(frozen=True)
class Site:
    url: str
    owner: str
    contact: str
    kit: str
    updated: dict[str, str]
    languages: list[str]
    routes: dict[str, dict[str, str]]
    strings: dict[str, dict[str, str]]


@dataclass(frozen=True)
class Page:
    title: str
    description: str
    body: str


def load_site() -> Site:
    raw = json.loads((SOURCE / "site.json").read_text(encoding="utf-8"))
    return Site(
        url=raw["url"],
        owner=raw["owner"],
        contact=raw["contact"],
        kit=raw["kit"],
        updated=raw["updated"],
        languages=raw["languages"],
        routes=raw["routes"],
        strings=raw["strings"],
    )


def load_page(path: Path) -> Page:
    """A page is a header of `key: value` lines inside an HTML comment, then its body."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("<!--"):
        raise SystemExit(f"{path}: a page starts with its <!-- title/description --> header")
    header, body = text[4:].split("-->", 1)
    fields: dict[str, str] = {}
    for line in header.strip().splitlines():
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return Page(title=fields["title"], description=fields["description"], body=body.strip())


def fill(template: str, values: dict[str, str], where: str) -> str:
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    if "{{" in template:
        start = template.index("{{")
        raise SystemExit(f"{where}: nothing fills {template[start : template.index('}}', start) + 2]}")
    return template


def language_links(site: Site, page_id: str, language: str) -> str:
    links = []
    for other in site.languages:
        current = ' aria-current="true"' if other == language else ""
        href = site.routes[page_id][other]
        links.append(f'<a href="{href}" hreflang="{other}" lang="{other}"{current}>{other.upper()}</a>')
    return "".join(links)


def alternates(site: Site, page_id: str) -> str:
    lines = [
        f'<link rel="alternate" hreflang="{other}" href="{site.url}{site.routes[page_id][other]}">'
        for other in site.languages
    ]
    default = site.routes[page_id][site.languages[0]]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{site.url}{default}">')
    return "\n".join(lines)


def values_for(site: Site, page_id: str, language: str) -> dict[str, str]:
    values = dict(site.strings[language])
    values.update(
        {
            "lang": language,
            "page": page_id,
            "site": site.url,
            "owner": site.owner,
            "contact": site.contact,
            "kit": site.kit,
            "updated": site.updated[language],
            "canonical": site.url + site.routes[page_id][language],
            "languages": language_links(site, page_id, language),
            "alternates": alternates(site, page_id),
        }
    )
    for other_id, paths in site.routes.items():
        values[f"route:{other_id}"] = paths[language]
        values[f"current:{other_id}"] = ' aria-current="page"' if other_id == page_id else ""
    return values


def output_path(route: str) -> Path:
    return OUTPUT / route.strip("/") / "index.html"


def build() -> list[str]:
    site = load_site()
    layout = (SOURCE / "layout.html").read_text(encoding="utf-8")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(STATIC, OUTPUT)
    built = []
    for page_id, paths in site.routes.items():
        for language in site.languages:
            source = SOURCE / language / f"{page_id}.html"
            page = load_page(source)
            values = values_for(site, page_id, language)
            body = fill(page.body, values, str(source))
            values.update({"title": page.title, "description": page.description, "body": body})
            target = output_path(paths[language])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(fill(layout, values, str(source)) + "\n", encoding="utf-8")
            built.append(site.url + paths[language])
    sitemap = "".join(f"<url><loc>{url}</loc></url>" for url in built)
    (OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap}</urlset>\n',
        encoding="utf-8",
    )
    (OUTPUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {site.url}/sitemap.xml\n", encoding="utf-8"
    )
    return built


if __name__ == "__main__":
    pages = build()
    sys.stdout.write(f"Built {len(pages)} pages into {OUTPUT.relative_to(ROOT)}/\n")
