# Sapientia Reading Wrapped

Minimalist, offline-first multi-year and all-time Reading Wrapped generator for Obsidian book libraries (built around `Library_base.base`, author notes, and book covers).

## Design System (Babel Edition)

- **Warm Limestone & Oxidized Oxblood Palette:** Single cohesive archival theme (`#F5F1E8` limestone ground, `#1C1B19` printing ink, `#82382F` oxidized oxblood accent) with zero wireframe divider lines and zero colored border stripes.
- **Swiss Helvetica Typography:** Neo-Grotesque hierarchy (`"Helvetica Neue", Helvetica, "Inter", Arial, sans-serif`) locked to a strict 4-step typographic scale (`display`, `heading`, `body`, `meta`) with tabular numerals across all stats and ranked ledgers.
- **Floating Timeline Scrubber:** Drag continuously or click across **All time** and every tracked reading year, with tactile settling counters and instant keyboard arrow navigation.
- **Six Ambient Piranesi Etchings:** Six monochrome Piranesi × John Martin *Library of Babel* copperplate etchings (`static/babel-plates/`) cross-faded gently across the six scroll chapters at 1:1 native sharpness (`mix-blend-mode: multiply`, chapter-lazy hydrated), adding architectural atmosphere without acting as opaque content blocks.
- **Interactive Archive & Cartography:** Title-first Reading Waves across years, Natural Earth 110m interactive 3D Globe and 2D Choropleth, Daily Reading Beads / Volume Curve / Format Trajectory charts, straight-stem Cover Chronoscope, draggable Thematic Constellation, Author Portrait Gallery with on-demand Biography Dossiers, re-read tracking, Archive Q&A, tactile Book Catalogue, Wrapped Recap, and `1080 × 1350` Share Poster export.
- **Performance & Mobile First:** WebP covers/portraits/thumbnails, deferred `assets/author_bios.js`, responsive phone layouts (`≤ 640px`), iOS safe-area dock padding, and `content-visibility: auto` on the catalogue grid.
- **Read-Only Vault Architecture:** Reads your Obsidian vault strictly read-only and outputs derived JSON, WebP media, and static HTML outside the Git repository (`../data/site` by default).

## Usage

```bash
pip install -r requirements.txt
python build.py --vault /path/to/your/obsidian/vault --out ../data/site
```

Open `../data/site/index.html` directly in any browser (no server required).

### Publishing to GitHub Pages (`gh-pages`)

Deploy a built `../data/site` directory to the repository's orphan `gh-pages` branch without committing personal covers or derived JSON to `main`:

```bash
python deploy_pages.py --site ../data/site --repo .
```

## Repository Structure

- `extract_data.py` — Read-only Obsidian vault parser and cover/portrait optimizer (Pillow).
- `themes.py` — Single source of truth for Babel palette, 4-step Swiss Helvetica typography, and motion tokens.
- `world_geo.py` — Simplified equirectangular world coastline polygons and country coordinates (zero CDN dependencies).
- `static/babel-plates/` — WebP monochrome Piranesi × John Martin *Library of Babel* ambient background etchings.
- `build_app.py` — Standalone offline multi-year interactive web app generator (`index.html`).
- `build_inline.py` — Compact inline interactive view generator (`inline_preview.html`).
- `build.py` — One-command CLI orchestrator.
- `deploy_pages.py` — Clean same-repo orphan `gh-pages` publisher.
