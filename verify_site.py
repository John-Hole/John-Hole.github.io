#!/usr/bin/env python3
"""Verify static site completeness, internal links, images, and zero PII/excluded items."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "projects.json"

FORBIDDEN_TERMS = [
    # Excluded / removed projects
    "giornalino",
    "dealfinder",
    "pluviometro",
    "rizzo-flow",
    "rizzo flow",
    "libri digitali",
    "screenshot ebook",
    "hub young",
    "sanoma",
    "gb_browser",
    "streamdownload",
    "streamgrid",
    "360pallix",
    "cssbuy",
    "allarme",
    "hikvision",
    "cpu_scheduler",
    "codingcolor",
    # Personal / family PII from Contratti & run
    "enrico buco",
    "anna maria",
    "rotoloni",
    "gian luca",
    "angeletti",
    "cristofani",
    "tiberina",
    "deruta",
    "it001e",
    "0161130",
    # Printer network & credentials
    "192.168.1.25",
    "c044646f",
    "bblp",
    # Secret prefixes
    "ghp_",
    "aiza",
]


class LinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str]] = []
        self.h1_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "h1":
            self.h1_count += 1
        attr_map = dict(attrs)
        if tag in ("a", "link") and attr_map.get("href"):
            self.refs.append((tag, attr_map["href"] or ""))
        if tag in ("script", "img") and attr_map.get("src"):
            self.refs.append((tag, attr_map["src"] or ""))


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    projects = data["projects"]
    errors: list[str] = []

    # 1. Expected HTML files
    html_files = [ROOT / "index.html", ROOT / "404.html", ROOT / "chi-sono" / "index.html"]
    for hf in list(html_files):
        if not hf.is_file() or hf.stat().st_size < 1000:
            errors.append(f"Missing or empty core HTML file: {hf}")

    for p in projects:
        page = ROOT / "projects" / p["slug"] / "index.html"
        if not page.is_file() or page.stat().st_size < 2000:
            errors.append(f"Missing or empty project page: {page}")
        else:
            html_files.append(page)

    # Ensure no leftover stale directories inside projects/
    expected_slugs = {p["slug"] for p in projects}
    for d in (ROOT / "projects").iterdir():
        if d.is_dir() and d.name not in expected_slugs:
            errors.append(f"Stale project directory found: {d.relative_to(ROOT)}")

    # 2. Internal links, asset references & H1 sanity
    for html_file in html_files:
        if not html_file.is_file():
            continue
        content = html_file.read_text(encoding="utf-8")
        parser = LinkExtractor()
        parser.feed(content)
        if parser.h1_count != 1:
            errors.append(f"{html_file.relative_to(ROOT)} has {parser.h1_count} <h1> tags (expected 1)")

        for tag, ref in parser.refs:
            if ref.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            clean_ref = urlparse(ref).path
            if not clean_ref:
                continue
            if clean_ref.startswith("/"):
                target = ROOT / clean_ref.lstrip("/")
            else:
                target = (html_file.parent / clean_ref).resolve()
            if not target.exists():
                errors.append(f"Broken {tag} ref in {html_file.relative_to(ROOT)}: {ref} -> {target}")

    # 3. Privacy & Exclusion Audit across all generated & data files (excluding verify_site.py itself)
    scan_paths = list(ROOT.rglob("*.html")) + list(ROOT.rglob("*.json")) + list(ROOT.rglob("*.css")) + list(ROOT.rglob("*.js"))
    for path in scan_paths:
        text = path.read_text(encoding="utf-8", errors="ignore")
        low = text.lower()
        for term in FORBIDDEN_TERMS:
            if term in low:
                errors.append(f"Forbidden term '{term}' found in {path.relative_to(ROOT)}")
        if re.search(r"\bsk-[A-Za-z0-9]{16,}", text):
            errors.append(f"Potential API key pattern 'sk-...' found in {path.relative_to(ROOT)}")

    if errors:
        for err in errors:
            print("ERROR:", err, file=sys.stderr)
        return 1

    print(f"Verified {len(projects)} project pages, {len(html_files)} total HTML files.")
    print("0 broken links, 0 privacy/exclusion violations.")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
