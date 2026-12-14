# Sapientia Reading Wrapped

Minimalist, offline-first multi-year and all-time Reading Wrapped generator for Obsidian book libraries (built around `Library_base.base`, author notes, covers, and optional Kindle highlights).

## What It Builds

- **Any Year + All-Time Selector:** Switch seamlessly between **All time** and any single reading year with sliding segmented indicators and atomic settling counters.
- **Three Minimalist Themes:** Live switchable via `[data-theme]` with zero colored top/left card stripes or visual clutter:
  - **Babel** *(default)* — Warm limestone, near-black printing ink, oxidized oxblood accent, `Newsreader` serif, and a restrained hexagonal architectural projection in the hero.
  - **Nature** — Daylight botanical linen, deep forest ink, lichen green accent, `Source Serif 4`, and a fine linen weave.
  - **Sci-Fi** — Graphite, titanium, surgical instrument orange accent, `Space Grotesk` + `IBM Plex Mono`, and a faint 48 px coordinate grid.
- **Restrained Motion:** Grounded in `chatcn.dev` timing/easing curves (`cubic-bezier(.23, 1, .32, 1)`, `scale(.97)` pointer press, instant keyboard snaps, `prefers-reduced-motion`) and `bencho.dev` tactile sliding indicators and side-sheet drawers.
- **Read-Only Vault Architecture:** Reads your Obsidian vault strictly read-only and outputs derived JSON, optimized thumbnails, and self-contained HTML outside the Git repository (`../data/site` by default), keeping personal highlights and book covers out of public Git history.

## Usage

```bash
pip install -r requirements.txt
python build.py --vault /path/to/your/obsidian/vault --out ../data/site
```

Open `../data/site/index.html` directly in any browser (no server required).

## Repository Structure

- `extract_data.py` — Read-only Obsidian vault parser, cover/portrait optimizer (Pillow), and Kindle highlights matcher.
- `themes.py` — Single source of truth for Babel, Nature, and Sci-Fi CSS tokens and hero background patterns.
- `world_geo.py` — Simplified equirectangular world coastline polygons and country coordinates (zero CDN dependencies).
- `build_app.py` — Standalone offline multi-year interactive web app generator (`index.html`).
- `build_inline.py` — Compact inline interactive view generator (`inline_preview.html`).
- `build.py` — One-command CLI orchestrator.
