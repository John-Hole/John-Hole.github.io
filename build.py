#!/usr/bin/env python3
"""Static site generator for Giovanni Buco's Engineering Portfolio (https://john-hole.github.io/)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "projects.json"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def status_pill_class(status: str) -> str:
    low = status.lower()
    if any(k in low for k in ("wip", "sviluppo")):
        return "pill pill-wip"
    if any(k in low for k in ("produzione", "attivo", "live", "campo", "cron")):
        return "pill pill-live"
    return "pill"


def render_head(title: str, description: str, root_prefix: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23161614'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='monospace' font-size='14' font-weight='700' fill='%23FAF9F6'%3EJB%3C/text%3E%3C/svg%3E">
  <script>try{{var c=localStorage.getItem("color-scheme");document.querySelector('meta[name="color-scheme"]').content=(c==="dark"||c==="light")?c:"light";}}catch(e){{}}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{root_prefix}assets/styles.css">
</head>"""


def render_header(meta: dict[str, Any], root_prefix: str) -> str:
    return f"""  <a class="skip-link" href="#main-content">Vai al contenuto principale</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{root_prefix}index.html">
        <span>{esc(meta["name"])}</span>
        <span class="brand-handle">@{esc(meta["handle"])}</span>
      </a>
      <nav aria-label="Navigazione principale">
        <ul class="nav-links">
          <li><a href="{root_prefix}index.html#always-on">Always-On Agents</a></li>
          <li><a href="{root_prefix}index.html#progetti">Progetti Principali</a></li>
          <li><a href="{root_prefix}index.html#archivio">Altri Progetti</a></li>
          <li><a href="{root_prefix}index.html#stack">Stack</a></li>
        </ul>
      </nav>
      <div class="header-actions">
        <a class="btn btn-sm" href="{esc(meta["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
        <button id="theme-toggle" class="btn btn-sm theme-toggle" type="button" aria-label="Cambia tema chiaro o scuro">
          <span class="when-light">◐ Dark</span>
          <span class="when-dark">☀ Light</span>
        </button>
      </div>
    </div>
  </header>"""


def render_footer(meta: dict[str, Any], root_prefix: str) -> str:
    return f"""  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>{esc(meta["name"])}</strong> · {esc(meta["role"])}
        <p class="footer-note">Sito statico zero-dipendenze · Metriche verificate dal codice reale · Dati sensibili anonimizzati</p>
      </div>
      <div class="footer-links">
        <a href="mailto:{esc(meta["email"])}">{esc(meta["email"])}</a>
        <a href="{esc(meta["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub ({esc(meta["handle"])}) ↗</a>
        <a href="{root_prefix}index.html#progetti">Tutti i progetti</a>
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
        '<defs>',
        '<marker id="arrow-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"></path>',
        '</marker>',
        '</defs>',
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
            f'font-weight="650" fill="var(--ink)">{esc(l1)}</text>'
        )
        if l2:
            parts.append(
                f'<text x="{x + 12}" y="{y + 52}" font-family="var(--font-sans)" font-size="12" '
                f'font-weight="650" fill="var(--ink)">{esc(l2)}</text>'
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


def render_always_on_section(primitives: list[dict[str, Any]]) -> str:
    tabs_html: list[str] = []
    panels_html: list[str] = []
    for idx, prim in enumerate(primitives):
        sel = "true" if idx == 0 else "false"
        tindex = "0" if idx == 0 else "-1"
        hidden_attr = "" if idx == 0 else " hidden"
        pid = esc(prim["id"])
        tabs_html.append(
            f'<button class="tab-btn" type="button" role="tab" id="tab-{pid}" '
            f'aria-selected="{sel}" aria-controls="panel-{pid}" tabindex="{tindex}">{esc(prim["tab_label"])}</button>'
        )
        mods = "\n".join(f"<li>{esc(m)}</li>" for m in prim["modules"])
        panels_html.append(
            f"""<div class="tabpanel" role="tabpanel" id="panel-{pid}" aria-labelledby="tab-{pid}"{hidden_attr}>
          <div class="primitive-grid">
            <div>
              <h3 class="primitive-title">{esc(prim["title"])}</h3>
              <p class="primitive-block-label">Il pattern Always-On</p>
              <p class="primitive-text">{esc(prim["theory"])}</p>
              <p class="primitive-block-label">Come l'ho costruito sul campo</p>
              <p class="primitive-text">{esc(prim["implementation"])}</p>
              <div class="primitive-actions">
                <a class="card-link" href="projects/{esc(prim["project_slug"])}/index.html">Vedi architettura nel progetto →</a>
              </div>
            </div>
            <div>
              <p class="primitive-block-label">Moduli e primitivi reali nel codice</p>
              <ul class="module-list">
                {mods}
              </ul>
            </div>
          </div>
        </div>"""
        )

    return f"""    <section class="section" id="always-on" aria-labelledby="always-on-heading">
      <div class="container">
        <div class="section-header">
          <p class="section-kicker">Architettura Always-On Agents</p>
          <h2 id="always-on-heading">Le 5 primitive degli agenti sempre attivi, già in produzione</h2>
          <p class="section-lead">Un agente always-on non brucia token in loop: dorme a costo zero finché un evento o un timer non lo sveglia, usa memoria strutturata e passa da guardrails deterministici prima di agire.</p>
        </div>
        <div class="explorer-box">
          <div class="tablist" role="tablist" aria-label="Primitive Always-On Agents">
            {"".join(tabs_html)}
          </div>
          {"".join(panels_html)}
        </div>
      </div>
    </section>"""


def render_flagship_card(proj: dict[str, Any], featured: bool = False) -> str:
    slug = esc(proj["slug"])
    status_cls = status_pill_class(proj["status"])
    metrics_cls = "kpi-strip kpi-strip--4" if featured else "kpi-strip"
    metrics_html = "".join(
        f'<div class="kpi-box"><div class="kpi-box-val">{esc(m["value"])}</div><div class="kpi-box-lbl">{esc(m["label"])}</div></div>'
        for m in proj["metrics"][: (4 if featured else 2)]
    )
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in proj["tech_stack"][:5])
    gh_link = (
        f'<a class="card-ext" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">Repo GitHub ↗</a>'
        if proj.get("github_url")
        else '<span class="card-ext">Sistema privato in produzione</span>'
    )

    if featured:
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
              <a class="card-link" href="projects/{slug}/index.html">Apri scheda tecnica e diagramma →</a>
              {gh_link}
            </div>
          </div>
          <div>
            <div class="{metrics_cls}">{metrics_html}</div>
            <ul class="module-list">
              {"".join(f'<li>{esc(ev["name"])}</li>' for ev in proj["evidence_modules"][:3])}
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
            <a class="card-link" href="projects/{slug}/index.html">Apri scheda tecnica →</a>
            {gh_link}
          </div>
        </article>"""


def render_archive_card(proj: dict[str, Any]) -> str:
    slug = esc(proj["slug"])
    status_cls = status_pill_class(proj["status"])
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in proj["tech_stack"][:3])
    ext_parts: list[str] = []
    if proj.get("live_url"):
        ext_parts.append(f'<a class="card-ext" href="{esc(proj["live_url"])}" target="_blank" rel="noopener noreferrer">Live ↗</a>')
    elif proj.get("github_url"):
        ext_parts.append(f'<a class="card-ext" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>')
    ext_html = " ".join(ext_parts)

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
            <a class="card-link" href="projects/{slug}/index.html">Approfondisci →</a>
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

    return f"""{render_head(f'{meta["name"]} — {meta["role"]}', meta["tagline"], "")}
<body>
{render_header(meta, "")}
  <main id="main-content">
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <div class="hero-badge"><span class="dot-live" aria-hidden="true"></span><span>Builder · Sistemi Always-On, Multi-Agente &amp; Vision</span></div>
          <h1>{esc(meta["tagline"])}</h1>
          <p class="hero-intro">{esc(meta["intro"])}</p>
          <div class="hero-cta">
            <a class="btn btn-primary" href="#progetti">Esplora i sistemi principali</a>
            <a class="btn" href="#always-on">Architettura Always-On</a>
          </div>
        </div>
        <div class="metrics-grid" aria-label="Metriche principali verificate">
          {hero_metrics_html}
        </div>
      </div>
    </section>

{render_always_on_section(data["always_on_primitives"])}

    <section class="section" id="progetti" aria-labelledby="flagship-heading">
      <div class="container">
        <div class="section-header section-header-row">
          <div>
            <p class="section-kicker">Sistemi Principali</p>
            <h2 id="flagship-heading">Architetture Agentiche, Vision e Automazioni</h2>
            <p class="section-lead">Sintesi rapida qui in Home; cliccando ogni card si apre la scheda tecnica dedicata con diagramma di flusso, scelte ingegneristiche e moduli reali.</p>
          </div>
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
          <h2 id="archive-heading">Hardware, Scuola/Spaggiari, GREST &amp; Web</h2>
          <p class="section-lead">Ogni progetto ha una propria pagina esplicativa dedicata. La suite per eventi dal vivo (GREST, Realmong Us, BANS) è raggruppata per mostrare l'ecosistema completo.</p>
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
          <p class="section-kicker">Tooling &amp; Infrastruttura</p>
          <h2 id="stack-heading">Stack, Agent Harnesses &amp; Homelab</h2>
          <p class="section-lead">Oltre alle singole repo: sviluppo skill agentiche modulari, orchestrazione multi-subagent via MCP, Hermes Agent / Antigravity e un homelab Linux ARM64 operativo 24/7.</p>
        </div>
        <div class="stack-grid">
          {stack_cols}
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, "")}
"""


def build_project_page(data: dict[str, Any], proj: dict[str, Any], prev_proj: dict[str, Any], next_proj: dict[str, Any]) -> str:
    meta = data["site_meta"]
    root_prefix = "../../"
    status_cls = status_pill_class(proj["status"])

    action_btns: list[str] = []
    if proj.get("github_url"):
        action_btns.append(
            f'<a class="btn btn-primary" href="{esc(proj["github_url"])}" target="_blank" rel="noopener noreferrer">Codice su GitHub ↗</a>'
        )
    if proj.get("live_url"):
        action_btns.append(
            f'<a class="btn" href="{esc(proj["live_url"])}" target="_blank" rel="noopener noreferrer">Apri Live Demo ↗</a>'
        )
    action_btns.append(f'<a class="btn" href="{root_prefix}index.html#progetti">← Torna ai progetti</a>')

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
    if proj.get("images"):
        figs = "".join(
            f"""<figure class="gallery-figure">
              <img src="{root_prefix}{esc(img["src"])}" alt="{esc(img["alt"])}" loading="lazy">
              <figcaption>{esc(img["caption"])}</figcaption>
            </figure>"""
            for img in proj["images"]
        )
        gallery_html = f"""<section class="section" aria-labelledby="gallery-heading">
      <div class="container">
        <p class="section-kicker">Output Reali</p>
        <h2 id="gallery-heading">Anteprime di calibrazione e rendering</h2>
        <div class="gallery-grid">{figs}</div>
      </div>
    </section>"""

    return f"""{render_head(f'{proj["title"]} — {meta["name"]}', proj["subtitle"], root_prefix)}
<body>
{render_header(meta, root_prefix)}
  <main id="main-content">
    <section class="detail-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Percorso">
          <a href="{root_prefix}index.html">Home</a>
          <span aria-hidden="true">/</span>
          <a href="{root_prefix}index.html#{'progetti' if proj['tier'] == 'flagship' else 'archivio'}">{'Sistemi Principali' if proj['tier'] == 'flagship' else 'Altri Progetti'}</a>
          <span aria-hidden="true">/</span>
          <span>{esc(proj["title"])}</span>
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
        <div class="diagram-wrap">
          {diagram_svg}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="deep-dive-heading">
      <div class="container detail-columns">
        <div class="prose-block">
          <p class="section-kicker">Analisi Tecnica</p>
          <h2 id="deep-dive-heading">Il problema che risolve</h2>
          <p>{esc(proj["problem"])}</p>

          <h2>Come funziona passo dopo passo</h2>
          <ol class="step-list">
            {steps_html}
          </ol>

          <h2>Scelte ingegneristiche &amp; guardrails</h2>
          <ul class="decision-list">
            {decisions_html}
          </ul>
        </div>

        <div>
          <p class="section-kicker">Evidenze dal Codice</p>
          <h2 class="evidence-heading">Moduli e file chiave</h2>
          <table class="evidence-table">
            <thead>
              <tr><th>Modulo / File</th><th>Responsabilità</th></tr>
            </thead>
            <tbody>
              {evidence_rows}
            </tbody>
          </table>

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
    return f"""{render_head(f'Pagina non trovata — {meta["name"]}', "Pagina non trovata", "/")}
<body>
{render_header(meta, "/")}
  <main id="main-content">
    <section class="hero">
      <div class="container">
        <p class="section-kicker">404</p>
        <h1>Pagina non trovata</h1>
        <p class="hero-intro">Il percorso richiesto non esiste. Torna alla panoramica dei sistemi e dei progetti.</p>
        <div class="hero-cta">
          <a class="btn btn-primary" href="/index.html">Torna alla Home</a>
        </div>
      </div>
    </section>
  </main>
{render_footer(meta, "/")}
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    (ROOT / "index.html").write_text(build_index(data), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(data), encoding="utf-8")

    projects = data["projects"]
    n = len(projects)
    for idx, proj in enumerate(projects):
        prev_p = projects[(idx - 1) % n]
        next_p = projects[(idx + 1) % n]
        out_dir = ROOT / "projects" / proj["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            build_project_page(data, proj, prev_p, next_p),
            encoding="utf-8",
        )

    print(f"Built index.html, 404.html, and {n} dedicated project pages.")


if __name__ == "__main__":
    main()
