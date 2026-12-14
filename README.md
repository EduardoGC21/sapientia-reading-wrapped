# Sapientia Reading Wrapped

Minimalist multi-year and all-time Reading Wrapped generator for Obsidian book libraries (designed around `Library_base.base` + author notes + optional Kindle highlights).

## Features

- **Any Year & All-Time Selector:** Inspect any single reading year or switch to All Time across your complete vault history.
- **Three Minimalist Themes:** Switch live between **Babel** (Library of Babel / Borges editorial), **Nature** (quiet botanical archival paper), and **Sci-Fi** (architectural monochrome precision).
- **Restrained Tactile Motion:** Motion timing, easing, and sliding indicators grounded in `chatcn.dev` and `bencho.dev` interaction principles.
- **Read-Only Against Your Vault:** Reads your Obsidian library strictly read-only and writes generated JSON, optimized cover/portrait thumbnails, and standalone offline HTML to an external output directory (workspace-level `../data/` by default).

## Quick Start

```bash
pip install -r requirements.txt
python build.py --vault /path/to/your/obsidian/vault --out ../data/site
```

Open `<out>/index.html` directly in any browser—no local server required.
