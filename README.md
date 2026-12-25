# Giovanni Buco — Portfolio (`john-hole.github.io`)

Portfolio personale e tecnico di **Giovanni Buco (`@John-Hole`)**, ospitato su GitHub Pages:

👉 **[https://john-hole.github.io/](https://john-hole.github.io/)**

## Architettura

- **`data/projects.json`:** sorgente dati strutturata (`chi-sono`, `19` progetti con diagrammi architetturali, moduli chiave e metriche verificate).
- **`build.py`:** generatore statico zero-dipendenze (Python stdlib) che costruisce `index.html`, `chi-sono/index.html`, `404.html`, tutte le pagine progetto `projects/<slug>/index.html` con diagrammi SVG, metadati SEO/OpenGraph/JSON-LD, `sitemap.xml` e `robots.txt`.
- **`assets/styles.css` & `assets/app.js`:** design system *Engineering Editorial* con Light/Dark mode accessibile (`color-scheme: light dark` + fallback `data-theme`), navigazione mobile dedicata, filtro categorie accessibile e zero dipendenze runtime.
- **`verify_site.py`:** controllo automatico pre-deploy per integrità link, asset, metadati SEO/accessibilità, `sitemap.xml` e assenza di dati personali sensibili o progetti esclusi.

## Rigenerazione e Verifica Locale

```bash
python3 build.py
python3 verify_site.py
```
