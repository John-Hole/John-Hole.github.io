#!/usr/bin/env python3
"""Static site generator for Giovanni Buco's Personal Portfolio (https://john-hole.github.io/)."""

from __future__ import annotations

import html
import json
import shutil
import struct
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "projects.json"
SITE_URL = "https://john-hole.github.io"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def status_pill_class(status: str) -> str:
    low = status.lower()
    if any(k in low for k in ("wip", "sviluppo", "prototipo")):
        return "pill pill-wip"
    if any(k in low for k in ("produzione", "attivo", "live", "campo", "cron", "usato", "funzionante")):
        return "pill pill-live"
    return "pill"


def read_image_dimensions(rel_src: str) -> tuple[int, int] | None:
    """Return (width, height) for a local PNG asset using stdlib only."""
    path = ROOT / rel_src
    if not path.is_file():
        return None
    header = path.read_bytes()[:24]
    if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n":
        width, height = struct.unpack(">II", header[16:24])
        return width, height
    return None


def render_json_ld(payload: dict[str, Any] | list[dict[str, Any]] | None) -> str:
    if not payload:
        return ""
    serialized = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return f'\n  <script type="application/ld+json">{serialized}</script>'


def render_head(
    title: str,
    description: str,
    root_prefix: str,
    *,
    page_path: str | None = None,
    og_type: str = "website",
    og_image: str | None = None,
    og_image_alt: str | None = None,
    noindex: bool = False,
    json_ld: dict[str, Any] | list[dict[str, Any]] | None = None,
) -> str:
    canonical_url = f"{SITE_URL}/{page_path}" if page_path is not None else None

    seo_lines: list[str] = [
        '  <meta name="author" content="Giovanni Buco">',
    ]
    if noindex:
        seo_lines.append('  <meta name="robots" content="noindex, follow">')
    elif canonical_url:
        seo_lines.append(f'  <link rel="canonical" href="{esc(canonical_url)}">')

    seo_lines.extend(
        [
            '  <meta name="color-scheme" content="light dark">',
            '  <meta name="theme-color" content="#FAF9F6" media="(prefers-color-scheme: light)">',
            '  <meta name="theme-color" content="#121210" media="(prefers-color-scheme: dark)">',
            '  <meta property="og:locale" content="it_IT">',
            f'  <meta property="og:type" content="{esc(og_type)}">',
            '  <meta property="og:site_name" content="Giovanni Buco — Portfolio">',
            f'  <meta property="og:title" content="{esc(title)}">',
            f'  <meta property="og:description" content="{esc(description)}">',
        ]
    )
    if canonical_url and not noindex:
        seo_lines.append(f'  <meta property="og:url" content="{esc(canonical_url)}">')
    if og_image:
        full_img = f"{SITE_URL}/{og_image.lstrip('/')}"
        seo_lines.append(f'  <meta property="og:image" content="{esc(full_img)}">')
        if og_image_alt:
            seo_lines.append(f'  <meta property="og:image:alt" content="{esc(og_image_alt)}">')
        seo_lines.append('  <meta name="twitter:card" content="summary_large_image">')
        seo_lines.append(f'  <meta name="twitter:image" content="{esc(full_img)}">')
    else:
        seo_lines.append('  <meta name="twitter:card" content="summary">')
    seo_lines.append(f'  <meta name="twitter:title" content="{esc(title)}">')
    seo_lines.append(f'  <meta name="twitter:description" content="{esc(description)}">')

    seo_block = "\n".join(seo_lines)
    ld_block = render_json_ld(json_ld)

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
{seo_block}
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23161614'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='monospace' font-size='14' font-weight='700' fill='%23FAF9F6'%3EJB%3C/text%3E%3C/svg%3E">
  <script>document.documentElement.classList.add("js");try{{var c=localStorage.getItem("color-scheme");var m=(c==="dark"||c==="light")?c:"light";document.querySelector('meta[name="color-scheme"]').content=m;document.documentElement.dataset.theme=m;}}catch(e){{}}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{root_prefix}assets/styles.css">{ld_block}
</head>"""


def render_header(meta: dict[str, Any], root_prefix: str, active_nav: str = "") -> str:
    home_curr = ' aria-current="page"' if active_nav == "home" else ""
    about_curr = ' aria-current="page"' if active_nav == "about" else ""
    home_anchor_prefix = "" if root_prefix == "" else f"{root_prefix}index.html"
    return f"""  <a class="skip-link" href="#main-content">Vai al contenuto principale</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{root_prefix}index.html"{home_curr}>
        <span>{esc(meta["name"])}</span>
        <span class="brand-handle">@{esc(meta["handle"])}</span>
      </a>
      <nav id="primary-nav" class="site-nav" aria-label="Navigazione principale">
        <ul class="nav-links">
          <li><a href="{root_prefix}chi-sono/index.html"{about_curr}>Chi sono</a></li>
          <li><a href="{home_anchor_prefix}#progetti">Progetti</a></li>
          <li><a href="{home_anchor_prefix}#archivio">Altri Progetti</a></li>
          <li><a href="{home_anchor_prefix}#stack">Stack</a></li>
        </ul>
      </nav>
      <div class="header-actions">
        <a class="btn btn-sm" href="{esc(meta["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>
        <button id="theme-toggle" class="btn btn-sm theme-toggle" type="button" aria-pressed="false" aria-label="Passa al tema scuro">
          <span class="when-light"><span aria-hidden="true">◐</span> Dark</span>
          <span class="when-dark"><span aria-hidden="true">☀</span> Light</span>
        </button>
        <button id="nav-toggle" class="btn btn-sm nav-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="Apri menu di navigazione">
          <span aria-hidden="true">☰</span> Menu
        </button>
      </div>
    </div>
  </header>"""


def render_footer(meta: dict[str, Any], root_prefix: str) -> str:
    return f"""  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>{esc(meta["name"])}</strong> · {esc(meta["role"])}
        <p class="footer-note">Portfolio personale · Dati sensibili anonimizzati</p>
      </div>
      <div class="footer-links">
        <a href="{root_prefix}chi-sono/index.html">Chi sono</a>
        <a href="mailto:{esc(meta["email"])}">{esc(meta["email"])}</a>
        <a href="{esc(meta["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub ({esc(meta["handle"])}) <span aria-hidden="true">↗</span></a>
      </div>
    </div>
  </footer>
  <script src="{root_prefix}assets/app.js" defer></script>
</body>
</html>"""


def wrap_svg_text(text: str, max_chars: int) -> tuple[str, str | None]:
    if len(text) <= max_chars:
        return text, None
    split_idx = text.rfind(" ", 0, max_chars)
    if split_idx == -1:
        split_idx = max_chars
    line1 = text[:split_idx].strip()
    line2 = text[split_idx:].strip()
    if len(line2) > max_chars:
        line2 = line2[: max_chars - 1].rstrip() + "…"
    return line1, line2


def render_architecture_svg(nodes: list[dict[str, str]], title: str) -> str:
    count = len(nodes)
    box_w = 216
    gap = 34
    pad_x = 14
    box_h = 98
    svg_h = 134
    svg_w = pad_x * 2 + count * box_w + max(0, count - 1) * gap

    parts: list[str] = [
        f'<svg class="diagram-svg" viewBox="0 0 {svg_w} {svg_h}" role="img" aria-label="Diagramma architetturale di {esc(title)}">',
        f"<title>Diagramma architetturale di {esc(title)}</title>",
        "<defs>",
        '<marker id="arrow-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"></path>',
        "</marker>",
        "</defs>",
    ]
    y = 18
    for idx, node in enumerate(nodes):
        x = pad_x + idx * (box_w + gap)
        stroke = "var(--accent)" if idx in (0, count - 1) else "var(--border-strong)"
        parts.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="6" '
            f'fill="var(--surface-subtle)" stroke="{stroke}" stroke-width="1.5"></rect>'
        )
        parts.append(
            f'<text x="{x + 12}" y="{y + 20}" font-family="var(--font-mono)" font-size="10.5" '
            f'font-weight="600" fill="var(--accent-ink)">0{idx + 1}</text>'
        )
        l1, l2 = wrap_svg_text(node["label"], 25)
        parts.append(
            f'<text x="{x + 12}" y="{y + 38}" font-family="var(--font-sans)" font-size="12" '
            f'font-weight="600" fill="var(--ink)">{esc(l1)}</text>'
        )
        if l2:
            parts.append(
                f'<text x="{x + 12}" y="{y + 52}" font-family="var(--font-sans)" font-size="12" '
                f'font-weight="600" fill="var(--ink)">{esc(l2)}</text>'
            )
            sub_start_y = y + 69
        else:
            sub_start_y = y + 60

        s1, s2 = wrap_svg_text(node["sub"], 31)
        parts.append(
            f'<text x="{x + 12}" y="{sub_start_y}" font-family="var(--font-mono)" font-size="9.5" '
            f'fill="var(--ink-muted)">{esc(s1)}</text>'
        )
        if s2:
            parts.append(
                f'<text x="{x + 12}" y="{sub_start_y + 12}" font-family="var(--font-mono)" font-size="9.5" '
                f'fill="var(--ink-muted)">{esc(s2)}</text>'
            )
        if idx < count - 1:
            x1 = x + box_w + 4
            x2 = x + box_w + gap - 6
            cy = y + box_h // 2
            parts.append(
                f'<line x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" '
                f'stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arrow-head)"></line>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def render_flagship_card(proj: dict[str, Any], featured: bool = False) -> str:
    slug = esc(proj["slug"])
    status_cls = status_pill_class(proj["status"])
    metrics_cls = "kpi-strip kpi-strip--4" if featured else "kpi-strip"
    metrics_html = "".join(
        f'<div class="kpi-box"><div class="kpi-box-val">{esc(m["value"])}</div><div class="kpi-box-lbl">{esc(m["label"])}</div></div>'
        for m in proj["metrics"][: (4 if featured else 2)]
    )
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in proj["tech_stack"][:4])
    gh_link = (
        f'<a class="card-ext" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">Repo GitHub <span aria-hidden="true">↗</span></a>'
        if proj.get("github_url")
        else '<span class="card-ext">Progetto personale attivo</span>'
    )

    if featured:
        highlights_html = "".join(
            f"<li>{esc(h)}</li>" for h in proj.get("card_highlights", [])
        )
        return f"""        <article class="card flagship-card--featured">
          <div>
            <div class="card-meta">
              <span class="pill">{esc(proj["category"])}</span>
              <span class="{status_cls}">{esc(proj["status"])}</span>
            </div>
            <h3 class="card-title"><a href="projects/{slug}/index.html">{esc(proj["title"])}</a></h3>
            <p class="card-summary">{esc(proj["card_summary"])}</p>
            <div class="tag-row">{tags_html}</div>
            <div class="card-footer">
              <a class="card-link" href="projects/{slug}/index.html">Scopri come funziona <span aria-hidden="true">→</span></a>
              {gh_link}
            </div>
          </div>
          <div>
            <div class="{metrics_cls}">{metrics_html}</div>
            <ul class="highlight-list">
              {highlights_html}
            </ul>
          </div>
        </article>"""

    return f"""        <article class="card">
          <div>
            <div class="card-meta">
              <span class="pill">{esc(proj["category"])}</span>
              <span class="{status_cls}">{esc(proj["status"])}</span>
            </div>
            <h3 class="card-title"><a href="projects/{slug}/index.html">{esc(proj["title"])}</a></h3>
            <p class="card-summary">{esc(proj["card_summary"])}</p>
            <div class="{metrics_cls}">{metrics_html}</div>
            <div class="tag-row">{tags_html}</div>
          </div>
          <div class="card-footer">
            <a class="card-link" href="projects/{slug}/index.html">Scopri come funziona <span aria-hidden="true">→</span></a>
            {gh_link}
          </div>
        </article>"""


def render_archive_card(proj: dict[str, Any]) -> str:
    slug = esc(proj["slug"])
    status_cls = status_pill_class(proj["status"])
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in proj["tech_stack"][:3])
    ext_parts: list[str] = []
    if proj.get("live_url"):
        live_label = "ClasseMorta" if proj["slug"] == "scuola-spaggiari" else "Live"
        ext_parts.append(
            f'<a class="card-ext" href="{esc(proj["live_url"])}" target="_blank" rel="noopener noreferrer">{live_label} <span aria-hidden="true">↗</span></a>'
        )
    if proj.get("github_url"):
        ext_parts.append(
            f'<a class="card-ext" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>'
        )
    ext_html = '<span class="card-ext-group">' + " · ".join(ext_parts) + "</span>" if ext_parts else ""

    return f"""        <article class="card archive-card" data-category="{esc(proj["category"])}">
          <div>
            <div class="card-meta">
              <span class="pill">{esc(proj["category"])}</span>
              <span class="{status_cls}">{esc(proj["status"])}</span>
            </div>
            <h3 class="card-title"><a href="projects/{slug}/index.html">{esc(proj["title"])}</a></h3>
            <p class="card-summary">{esc(proj["card_summary"])}</p>
            <div class="tag-row">{tags_html}</div>
          </div>
          <div class="card-footer">
            <a class="card-link" href="projects/{slug}/index.html">Approfondisci <span aria-hidden="true">→</span></a>
            {ext_html}
          </div>
        </article>"""


def build_index(data: dict[str, Any]) -> str:
    meta = data["site_meta"]
    projects = data["projects"]
    flagships = [p for p in projects if p["tier"] == "flagship"]
    others = [p for p in projects if p["tier"] != "flagship"]

    categories: list[str] = []
    for p in others:
        if p["category"] not in categories:
            categories.append(p["category"])

    hero_metrics_html = "".join(
        f"""<div class="metric-cell">
          <div class="metric-value">{esc(m["value"])}</div>
          <div class="metric-label">{esc(m["label"])}</div>
          <div class="metric-detail">{esc(m["detail"])}</div>
        </div>"""
        for m in meta["hero_metrics"]
    )

    about_preview_cards = "".join(
        f"""<div class="about-strip-card">
          <h3>{esc(item["title"])}</h3>
          <p>{esc(item["text"])}</p>
        </div>"""
        for item in meta["about_preview"]
    )

    flagship_cards = "".join(
        render_flagship_card(p, featured=(idx == 0)) for idx, p in enumerate(flagships)
    )

    filter_buttons = ['<button class="filter-btn" type="button" data-filter="all" aria-pressed="true">Tutti</button>']
    for cat in categories:
        filter_buttons.append(
            f'<button class="filter-btn" type="button" data-filter="{esc(cat)}" aria-pressed="false">{esc(cat)}</button>'
        )

    archive_cards = "".join(render_archive_card(p) for p in others)

    stack_cols = "".join(
        f"""<div class="stack-col">
          <h3>{esc(col["group"])}</h3>
          <ul>{"".join(f"<li>{esc(item)}</li>" for item in col["items"])}</ul>
        </div>"""
        for col in meta["stack_matrix"]
    )

    home_ld = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": meta["name"],
        "alternateName": f"@{meta['handle']}",
        "jobTitle": meta["role"],
        "description": meta["tagline"],
        "url": f"{SITE_URL}/",
        "sameAs": [meta["github_url"]],
    }

    return f"""{render_head(f'{meta["name"]} — {meta["role"]}', meta["tagline"], "", page_path="", og_type="website", json_ld=home_ld)}
<body>
{render_header(meta, "", active_nav="home")}
  <main id="main-content" tabindex="-1">
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <div class="hero-badge"><span class="dot-live" aria-hidden="true"></span><span>{esc(meta["role"])} · Perugia</span></div>
          <h1>{esc(meta["tagline"])}</h1>
          <p class="hero-intro">{esc(meta["intro"])}</p>
          <div class="hero-cta">
            <a class="btn btn-primary" href="#progetti">Esplora i progetti</a>
            <a class="btn" href="chi-sono/index.html">Chi sono <span aria-hidden="true">→</span></a>
          </div>
        </div>
        <div class="metrics-grid" aria-label="Panoramica rapida">
          {hero_metrics_html}
        </div>
      </div>
    </section>

    <section class="section" id="chi-sono-breve" aria-labelledby="about-strip-heading">
      <div class="container">
        <div class="section-header section-header-row">
          <div>
            <p class="section-kicker">Chi sono</p>
            <h2 id="about-strip-heading">Dal codice per gioco ai sistemi che uso tutti i giorni</h2>
            <p class="section-lead">Tre cose che raccontano come lavoro e da dove nascono i progetti che trovi qui sotto.</p>
          </div>
          <a class="btn" href="chi-sono/index.html">Leggi il profilo completo <span aria-hidden="true">→</span></a>
        </div>
        <div class="about-strip-grid">
          {about_preview_cards}
        </div>
      </div>
    </section>

    <section class="section" id="progetti" aria-labelledby="flagship-heading">
      <div class="container">
        <div class="section-header">
          <p class="section-kicker">Progetti Principali</p>
          <h2 id="flagship-heading">Cosa costruisco e a cosa serve</h2>
          <p class="section-lead">Qui trovi in parole semplici cosa fa ogni progetto; aprendo la sua pagina trovi tutti i dettagli tecnici, i moduli e il flusso dati.</p>
        </div>
        <div class="flagship-grid">
          {flagship_cards}
        </div>
      </div>
    </section>

    <section class="section" id="archivio" aria-labelledby="archive-heading">
      <div class="container">
        <div class="section-header">
          <p class="section-kicker">Altri Progetti</p>
          <h2 id="archive-heading">Scuola, Hardware ESP32, GREST &amp; Primi Esperimenti</h2>
          <p class="section-lead">Ogni progetto ha una sua pagina dedicata. La suite per eventi e giochi di gruppo (GREST, Realmong Us, BANS, Tombola Online) è raggruppata insieme; gli ultimi due sono vecchi esperimenti di 3-4 anni fa.</p>
        </div>
        <div class="filter-bar" id="archive-filters" role="group" aria-label="Filtra progetti per categoria">
          {"".join(filter_buttons)}
          <span id="archive-count" class="filter-status" aria-live="polite">{len(others)} progetti</span>
        </div>
        <div class="archive-grid">
          {archive_cards}
        </div>
      </div>
    </section>

    <section class="section" id="stack" aria-labelledby="stack-heading">
      <div class="container">
        <div class="section-header">
          <p class="section-kicker">Strumenti &amp; Laboratorio</p>
          <h2 id="stack-heading">Tecnologie che uso sul serio</h2>
          <p class="section-lead">Dal Python e gli agenti AI sul mio Raspberry Pi 24/7 fino a microcontrollori ESP32, smartwatch Zepp OS, app Next.js e desktop Windows.</p>
        </div>
        <div class="stack-grid">
          {stack_cols}
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, "")}
"""


def build_about_page(data: dict[str, Any]) -> str:
    meta = data["site_meta"]
    about = meta["about_page"]
    root_prefix = "../"

    story_html = "".join(f"<p>{esc(p)}</p>" for p in about["story_paragraphs"])
    setup_html = "".join(
        f"""<li class="about-item">
          <h3>{esc(item["title"])}</h3>
          <p>{esc(item["detail"])}</p>
        </li>"""
        for item in about["setup_items"]
    )
    life_html = "".join(
        f"""<li class="about-item">
          <h3>{esc(item["title"])}</h3>
          <p>{esc(item["detail"])}</p>
        </li>"""
        for item in about["life_items"]
    )

    about_ld = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": f"{SITE_URL}/chi-sono/",
        "mainEntity": {
            "@type": "Person",
            "name": meta["name"],
            "alternateName": f"@{meta['handle']}",
            "jobTitle": meta["role"],
            "description": about["subtitle"],
            "url": f"{SITE_URL}/",
            "sameAs": [meta["github_url"]],
        },
    }

    return f"""{render_head(f'Chi sono — {meta["name"]}', about["subtitle"], root_prefix, page_path="chi-sono/", og_type="profile", json_ld=about_ld)}
<body>
{render_header(meta, root_prefix, active_nav="about")}
  <main id="main-content" tabindex="-1">
    <section class="detail-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Percorso">
          <a href="{root_prefix}index.html">Home</a>
          <span aria-hidden="true">/</span>
          <span aria-current="page">Chi sono</span>
        </nav>

        <div class="hero-badge"><span class="dot-live" aria-hidden="true"></span><span>{esc(meta["role"])}</span></div>
        <h1 class="detail-title">Chi sono</h1>
        <p class="detail-subtitle">{esc(about["subtitle"])}</p>

        <div class="detail-actions">
          <a class="btn btn-primary" href="{root_prefix}index.html#progetti">Vai ai progetti <span aria-hidden="true">→</span></a>
          <a class="btn" href="{esc(meta["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub (@{esc(meta["handle"])}) <span aria-hidden="true">↗</span></a>
          <a class="btn" href="mailto:{esc(meta["email"])}">Scrivimi via email</a>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="story-heading">
      <div class="container about-story-wrap">
        <div class="prose-block">
          <p class="section-kicker">Il mio percorso</p>
          <h2 id="story-heading">Come ho iniziato e cosa costruisco oggi</h2>
          {story_html}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="lab-heading">
      <div class="container about-page-grid">
        <div class="about-col-card">
          <p class="section-kicker">Il mio laboratorio</p>
          <h2 id="lab-heading">Sul mio banco (Server, AI &amp; Hardware)</h2>
          <ul class="about-item-list">
            {setup_html}
          </ul>
        </div>
        <div class="about-col-card">
          <p class="section-kicker">Fuori dal codice</p>
          <h2>Sport, Scout &amp; Collaborazioni</h2>
          <ul class="about-item-list">
            {life_html}
          </ul>
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, root_prefix)}
"""


def build_project_page(
    data: dict[str, Any],
    proj: dict[str, Any],
    prev_proj: dict[str, Any],
    next_proj: dict[str, Any],
) -> str:
    meta = data["site_meta"]
    root_prefix = "../../"
    status_cls = status_pill_class(proj["status"])

    action_btns: list[str] = []
    if proj.get("github_url"):
        action_btns.append(
            f'<a class="btn btn-primary" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">Codice su GitHub <span aria-hidden="true">↗</span></a>'
        )
    if proj.get("live_url"):
        live_cta = "Apri ClasseMorta (Login)" if proj["slug"] == "scuola-spaggiari" else "Apri Live Demo"
        btn_cls = "btn btn-primary" if not proj.get("github_url") else "btn"
        action_btns.append(
            f'<a class="{btn_cls}" href="{esc(proj["live_url"])}" target="_blank" rel="noopener noreferrer">{live_cta} <span aria-hidden="true">↗</span></a>'
        )
    back_anchor = "progetti" if proj["tier"] == "flagship" else "archivio"
    action_btns.append(f'<a class="btn" href="{root_prefix}index.html#{back_anchor}"><span aria-hidden="true">←</span> Torna ai progetti</a>')

    metrics_html = "".join(
        f'<div class="kpi-box"><div class="kpi-box-val">{esc(m["value"])}</div><div class="kpi-box-lbl">{esc(m["label"])}</div></div>'
        for m in proj["metrics"]
    )
    kpi_grid_cls = "kpi-strip kpi-strip--4" if len(proj["metrics"]) >= 4 else "kpi-strip"

    diagram_svg = render_architecture_svg(proj["architecture_nodes"], proj["title"])

    wip_html = ""
    if proj.get("note_wip"):
        wip_html = f"""<div class="callout-wip" role="note">
          <div class="callout-wip-title">Cantiere in Sviluppo — ClasseMorta</div>
          <p>{esc(proj["note_wip"])}</p>
        </div>"""

    steps_html = "".join(f"<li>{esc(step)}</li>" for step in proj["how_it_works"])
    decisions_html = "".join(f"<li>{esc(dec)}</li>" for dec in proj["engineering_decisions"])
    evidence_rows = "".join(
        f"<tr><td><code>{esc(ev['name'])}</code></td><td>{esc(ev['role'])}</td></tr>"
        for ev in proj["evidence_modules"]
    )
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in proj["tech_stack"])

    gallery_html = ""
    og_image: str | None = None
    og_image_alt: str | None = None
    if proj.get("images"):
        first_img = proj["images"][0]
        og_image = first_img["src"]
        og_image_alt = first_img["alt"]
        fig_parts: list[str] = []
        for img in proj["images"]:
            dims = read_image_dimensions(img["src"])
            dim_attrs = f' width="{dims[0]}" height="{dims[1]}"' if dims else ""
            fig_parts.append(
                f"""<figure class="gallery-figure">
              <img src="{root_prefix}{esc(img["src"])}" alt="{esc(img["alt"])}"{dim_attrs} loading="lazy" decoding="async">
              <figcaption>{esc(img["caption"])}</figcaption>
            </figure>"""
            )
        figs = "".join(fig_parts)
        gallery_html = f"""<section class="section" aria-labelledby="gallery-heading">
      <div class="container">
        <p class="section-kicker">Output Reali</p>
        <h2 id="gallery-heading">Anteprime di calibrazione e rendering</h2>
        <div class="gallery-grid">{figs}</div>
      </div>
    </section>"""

    page_path = f"projects/{proj['slug']}/"
    proj_ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "SoftwareSourceCode" if proj.get("github_url") else "CreativeWork",
        "name": proj["title"],
        "description": proj["subtitle"],
        "url": f"{SITE_URL}/{page_path}",
        "author": {
            "@type": "Person",
            "name": meta["name"],
            "url": f"{SITE_URL}/",
        },
        "keywords": ", ".join(proj["tech_stack"]),
    }
    if proj.get("github_url"):
        proj_ld["codeRepository"] = proj["github_url"]

    return f"""{render_head(f'{proj["title"]} — {meta["name"]}', proj["subtitle"], root_prefix, page_path=page_path, og_type="article", og_image=og_image, og_image_alt=og_image_alt, json_ld=proj_ld)}
<body>
{render_header(meta, root_prefix)}
  <main id="main-content" tabindex="-1">
    <section class="detail-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Percorso">
          <a href="{root_prefix}index.html">Home</a>
          <span aria-hidden="true">/</span>
          <a href="{root_prefix}index.html#{back_anchor}">{'Progetti Principali' if proj['tier'] == 'flagship' else 'Altri Progetti'}</a>
          <span aria-hidden="true">/</span>
          <span aria-current="page">{esc(proj["title"])}</span>
        </nav>

        <div class="card-meta">
          <span class="pill">{esc(proj["category"])}</span>
          <span class="{status_cls}">{esc(proj["status"])}</span>
        </div>

        <h1 class="detail-title">{esc(proj["title"])}</h1>
        <p class="detail-subtitle">{esc(proj["subtitle"])}</p>

        <div class="detail-actions">
          {"".join(action_btns)}
        </div>

        <div class="{kpi_grid_cls}">
          {metrics_html}
        </div>
        {wip_html}
      </div>
    </section>

    <section class="section" aria-labelledby="arch-heading">
      <div class="container">
        <div class="section-header">
          <p class="section-kicker">Flusso Dati &amp; Componenti</p>
          <h2 id="arch-heading">Architettura del sistema</h2>
        </div>
        <div class="diagram-wrap" tabindex="0" role="region" aria-label="Diagramma architetturale scorrevole di {esc(proj['title'])}">
          {diagram_svg}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="deep-dive-heading">
      <div class="container detail-columns">
        <div class="prose-block">
          <p class="section-kicker">Approfondimento</p>
          <h2 id="deep-dive-heading">Il problema che risolve</h2>
          <p>{esc(proj["problem"])}</p>

          <h2>Come funziona passo dopo passo</h2>
          <ol class="step-list">
            {steps_html}
          </ol>

          <h2>Scelte ingegneristiche &amp; dettagli tecnici</h2>
          <ul class="decision-list">
            {decisions_html}
          </ul>
        </div>

        <div>
          <p class="section-kicker">Sotto il cofano</p>
          <h2 class="evidence-heading">Moduli e file chiave</h2>
          <div class="table-wrap">
            <table class="evidence-table">
              <thead>
                <tr><th>Modulo / File</th><th>Responsabilità</th></tr>
              </thead>
              <tbody>
                {evidence_rows}
              </tbody>
            </table>
          </div>

          <p class="section-kicker stack-kicker">Stack Tecnologico</p>
          <div class="tag-row">
            {tags_html}
          </div>
        </div>
      </div>
    </section>

{gallery_html}

    <section class="section" aria-label="Navigazione tra progetti">
      <div class="container">
        <div class="pager-grid">
          <a class="pager-link" href="../{esc(prev_proj['slug'])}/index.html">
            <span class="pager-dir">← Progetto precedente</span>
            <span class="pager-name">{esc(prev_proj['title'])}</span>
          </a>
          <a class="pager-link pager-link--next" href="../{esc(next_proj['slug'])}/index.html">
            <span class="pager-dir">Progetto successivo →</span>
            <span class="pager-name">{esc(next_proj['title'])}</span>
          </a>
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, root_prefix)}
"""


def build_404(data: dict[str, Any]) -> str:
    meta = data["site_meta"]
    return f"""{render_head(f'Pagina non trovata — {meta["name"]}', "Pagina non trovata", "/", noindex=True)}
<body>
{render_header(meta, "/")}
  <main id="main-content" tabindex="-1">
    <section class="hero">
      <div class="container">
        <p class="section-kicker">404</p>
        <h1>Pagina non trovata</h1>
        <p class="hero-intro">Il percorso richiesto non esiste. Torna alla panoramica dei progetti o al mio profilo.</p>
        <div class="hero-cta">
          <a class="btn btn-primary" href="/index.html">Torna alla Home</a>
          <a class="btn" href="/chi-sono/index.html">Chi sono</a>
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, "/")}
"""


def build_sitemap(projects: list[dict[str, Any]]) -> str:
    urls = [
        f"{SITE_URL}/",
        f"{SITE_URL}/chi-sono/",
        *[f"{SITE_URL}/projects/{p['slug']}/" for p in projects],
    ]
    entries = "\n".join(f"  <url><loc>{esc(u)}</loc></url>" for u in urls)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def build_robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    (ROOT / "index.html").write_text(build_index(data), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(data), encoding="utf-8")

    about_dir = ROOT / "chi-sono"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(build_about_page(data), encoding="utf-8")

    projects = data["projects"]
    valid_slugs = {p["slug"] for p in projects}
    projects_root = ROOT / "projects"
    projects_root.mkdir(parents=True, exist_ok=True)
    for existing in projects_root.iterdir():
        if existing.is_dir() and existing.name not in valid_slugs:
            shutil.rmtree(existing)

    n = len(projects)
    for idx, proj in enumerate(projects):
        prev_p = projects[(idx - 1) % n]
        next_p = projects[(idx + 1) % n]
        out_dir = projects_root / proj["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            build_project_page(data, proj, prev_p, next_p),
            encoding="utf-8",
        )

    (ROOT / "sitemap.xml").write_text(build_sitemap(projects), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")

    print(f"Built index.html, chi-sono/index.html, 404.html, sitemap.xml, robots.txt, and {n} project pages.")


if __name__ == "__main__":
    main()
