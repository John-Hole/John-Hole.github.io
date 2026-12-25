#!/usr/bin/env python3
"""Verify static site completeness, internal links, SEO/a11y, images, and zero PII/excluded items."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "projects.json"
SITE_URL = "https://john-hole.github.io"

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
    "github_pat_",
    "aiza",
]


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str]] = []
        self.imgs: list[dict[str, str | None]] = []
        self.meta_names: dict[str, str] = {}
        self.meta_props: dict[str, str] = {}
        self.canonical: str | None = None
        self.h1_count = 0
        self.has_skip_link = False
        self.has_main_content = False
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "h1":
            self.h1_count += 1
        elem_id = attr_map.get("id")
        if elem_id:
            self.ids.append(elem_id)
        if tag == "main" and elem_id == "main-content":
            self.has_main_content = True
        if tag == "a" and attr_map.get("href") == "#main-content":
            self.has_skip_link = True
        if tag == "link" and attr_map.get("rel") == "canonical":
            self.canonical = attr_map.get("href")
        if tag == "meta":
            name = (attr_map.get("name") or "").lower()
            prop = (attr_map.get("property") or "").lower()
            content = attr_map.get("content") or ""
            if name:
                self.meta_names[name] = content
            if prop:
                self.meta_props[prop] = content
        if tag in ("a", "link") and attr_map.get("href"):
            self.refs.append((tag, attr_map["href"] or ""))
        if tag in ("script", "img") and attr_map.get("src"):
            self.refs.append((tag, attr_map["src"] or ""))
        if tag == "img":
            self.imgs.append(attr_map)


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

    # 2. Internal links, asset references, SEO, images & accessibility sanity
    for html_file in html_files:
        if not html_file.is_file():
            continue
        rel = html_file.relative_to(ROOT)
        content = html_file.read_text(encoding="utf-8")
        parser = PageInspector()
        parser.feed(content)

        if parser.h1_count != 1:
            errors.append(f"{rel} has {parser.h1_count} <h1> tags (expected 1)")
        if not parser.has_skip_link or not parser.has_main_content:
            errors.append(f"{rel} missing skip-link or <main id='main-content'>")
        if not parser.meta_names.get("description"):
            errors.append(f"{rel} missing meta description")

        seen_ids: set[str] = set()
        for elem_id in parser.ids:
            if elem_id in seen_ids:
                errors.append(f"{rel} has duplicate id='{elem_id}'")
            seen_ids.add(elem_id)

        if html_file.name == "404.html":
            if "noindex" not in parser.meta_names.get("robots", "").lower():
                errors.append("404.html missing noindex robots meta")
        else:
            if not parser.canonical or not parser.canonical.startswith(SITE_URL):
                errors.append(f"{rel} missing valid canonical link")
            for prop in ("og:title", "og:description", "og:url"):
                if not parser.meta_props.get(prop):
                    errors.append(f"{rel} missing {prop}")

        for img in parser.imgs:
            src = img.get("src") or "<unknown>"
            if not (img.get("alt") or "").strip():
                errors.append(f"{rel} image missing alt: {src}")
            if not img.get("width") or not img.get("height"):
                errors.append(f"{rel} image missing explicit width/height: {src}")
            if img.get("loading") != "lazy" or img.get("decoding") != "async":
                errors.append(f"{rel} image missing loading='lazy' decoding='async': {src}")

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
                errors.append(f"Broken {tag} ref in {rel}: {ref} -> {target}")

    # 3. Sitemap & robots.txt validation
    sitemap_path = ROOT / "sitemap.xml"
    robots_path = ROOT / "robots.txt"
    if not robots_path.is_file() or "sitemap.xml" not in robots_path.read_text(encoding="utf-8"):
        errors.append("Missing or invalid robots.txt")
    if not sitemap_path.is_file():
        errors.append("Missing sitemap.xml")
    else:
        try:
            tree = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [el.text.strip() for el in tree.findall("s:url/s:loc", ns) if el.text]
            expected_count = 2 + len(projects)  # home + chi-sono + projects
            if len(locs) != expected_count:
                errors.append(f"sitemap.xml has {len(locs)} URLs (expected {expected_count})")
            for loc in locs:
                if not loc.startswith(SITE_URL + "/"):
                    errors.append(f"Invalid sitemap URL: {loc}")
                    continue
                sub = loc[len(SITE_URL) + 1 :].strip("/")
                target = ROOT / "index.html" if not sub else ROOT / sub / "index.html"
                if not target.is_file():
                    errors.append(f"Sitemap URL does not map to file: {loc} -> {target}")
        except ET.ParseError as exc:
            errors.append(f"Invalid XML in sitemap.xml: {exc}")

    # 4. Privacy & Exclusion Audit across all generated, data & docs files (excluding verify_site.py)
    scan_patterns = ("*.html", "*.json", "*.css", "*.js", "*.xml", "*.txt", "*.md")
    scan_paths: list[Path] = []
    for pat in scan_patterns:
        scan_paths.extend(ROOT.rglob(pat))
    for path in scan_paths:
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        low = text.lower()
        for term in FORBIDDEN_TERMS:
            if term in low:
                errors.append(f"Forbidden term '{term}' found in {path.relative_to(ROOT)}")
        if re.search(r"\b(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})\b", text):
            errors.append(f"Potential API/AWS key pattern found in {path.relative_to(ROOT)}")
        if re.search(r"BEGIN [A-Z ]*PRIVATE KEY", text):
            errors.append(f"Potential private key found in {path.relative_to(ROOT)}")

    if errors:
        for err in errors:
            print("ERROR:", err, file=sys.stderr)
        return 1

    print(f"Verified {len(projects)} project pages, {len(html_files)} total HTML files, sitemap.xml & robots.txt.")
    print("0 broken links, 0 SEO/a11y/image issues, 0 privacy/exclusion violations.")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
