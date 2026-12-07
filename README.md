# Giovanni Buco — Portfolio (`john-hole.github.io`)

Portfolio personale e tecnico di **Giovanni Buco (`@John-Hole`)**, ospitato su GitHub Pages:

👉 **[https://john-hole.github.io/](https://john-hole.github.io/)**

## Architettura

- **`data/projects.json`:** sorgente dati strutturata (`chi-sono`, `18` progetti con diagrammi architetturali, moduli chiave e metriche verificate).
- **`build.py`:** generatore statico zero-dipendenze (Python stdlib) che costruisce `index.html`, `chi-sono/index.html`, `404.html` e tutte le pagine progetto `projects/<slug>/index.html` con diagrammi SVG generati automaticamente.
- **`assets/styles.css` & `assets/app.js`:** design system *Engineering Editorial* con Light/Dark mode (`color-scheme: light dark`), filtro categorie accessibile e zero dipendenze runtime.
- **`verify_site.py`:** controllo automatico pre-deploy per integrità link, asset e assenza di dati personali sensibili.

## Rigenerazione e Verifica Locale

```bash
python3 build.py
python3 verify_site.py
```
