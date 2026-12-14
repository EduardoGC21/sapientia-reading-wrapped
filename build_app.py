"""
Builds the standalone offline multi-year & all-time Reading Wrapped web app:
  <out>/index.html

Implements the Astra 6.3 minimalist three-theme design system (Babel, Nature, Sci-Fi)
and restrained chatcn.dev + bencho.dev motion tokens. Zero external JS dependencies.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from themes import GOOGLE_FONTS_LINK, HERO_PATTERNS_CSS, THEME_META, THEME_TOKENS_CSS
from world_geo import polygons_to_svg_paths


def build_poster_data_uris(out_root: Path, books: list[dict]) -> dict[int, str]:
    """Pre-embed tiny base64 thumbnails for top 3 landmark books per year so Canvas PNG export works on file:///."""
    chosen_ids: set[int] = set()
    by_year: dict[int, list[dict]] = {}
    for b in books:
        by_year.setdefault(b["year"], []).append(b)
    for yr, bs in by_year.items():
        ranked = sorted(bs, key=lambda x: (-(x["rating"] or 0), -x["pages"], x["id"]))
        for b in ranked[:4]:
            chosen_ids.add(b["id"])
    # Also ensure top all-time books are covered
    for b in sorted(books, key=lambda x: (-(x["rating"] or 0), -x["pages"]))[:12]:
        chosen_ids.add(b["id"])

    out: dict[int, str] = {}
    for b in books:
        if b["id"] in chosen_ids and b.get("thumb"):
            p = out_root / b["thumb"]
            if p.exists():
                out[b["id"]] = "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return out


def render_standalone_html(data: dict, out_root: Path) -> str:
    world_paths = polygons_to_svg_paths(width=760, height=360, lat_min=-56.0, lat_max=82.0)
    poster_uris = build_poster_data_uris(out_root, data["books"])

    payload = {
        **data,
        "world_paths": world_paths,
        "poster_uris": poster_uris,
        "theme_meta": THEME_META,
    }
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="babel" data-input="keyboard">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Reading Archive — Multi-Year &amp; All-Time Wrapped</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="stylesheet" href="{GOOGLE_FONTS_LINK}" />
<style>
{THEME_TOKENS_CSS}
{HERO_PATTERNS_CSS}

*, *::before, *::after {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font: 400 15.5px/1.6 var(--body);
  font-optical-sizing: auto;
  -webkit-font-smoothing: antialiased;
}}
img {{ display: block; max-width: 100%; }}
button, input, select {{ font-family: inherit; }}
::selection {{ background: var(--accent-soft); color: var(--accent); }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}

/* Layout Shell */
.shell {{
  width: min(var(--page-width), calc(100% - 2 * var(--gutter)));
  margin-inline: auto;
}}

/* Masthead & Controls */
.masthead {{
  padding-block: 24px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}}
.brand {{
  display: flex;
  align-items: baseline;
  gap: 12px;
}}
.brand-name {{
  font: 500 12px/1 var(--mono);
  letter-spacing: var(--label-tracking);
  text-transform: uppercase;
  color: var(--ink);
}}
.brand-meta {{
  font: 400 12px/1 var(--mono);
  color: var(--ink-muted);
}}
.masthead-right {{
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}}

/* Action buttons (chatcn pressable) */
.btn-quiet {{
  border: 1px solid var(--hairline);
  background: transparent;
  color: var(--ink-secondary);
  border-radius: var(--radius-pill);
  padding: 7px 14px;
  font: 500 12.5px/1 var(--body);
  cursor: pointer;
}}
.btn-quiet:hover {{ background: var(--surface-2); color: var(--ink); }}

.pressable {{
  transition:
    transform 100ms var(--ease-out),
    background-color 150ms var(--ease-out),
    color 150ms var(--ease-out),
    border-color 150ms var(--ease-out);
}}
html[data-input="pointer"] .pressable:active {{ transform: scale(.97); }}

/* Sliding Segmented Controls (bencho + chatcn) */
.period-bar {{
  padding-bottom: 18px;
  border-bottom: 1px solid var(--hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}}
.segment-scroll {{
  max-width: 100%;
  overflow-x: auto;
  scrollbar-width: thin;
  padding: 2px 0;
}}
.segments {{
  position: relative;
  isolation: isolate;
  display: flex;
  width: max-content;
  padding: 3px;
  background: var(--surface-2);
  border-radius: var(--radius-pill);
}}
.segments label {{
  position: relative;
  display: grid;
  place-items: center;
  min-height: 34px;
  padding-inline: 13px;
  border-radius: var(--radius-pill);
  font: 500 13px/1 var(--body);
  font-variant-numeric: tabular-nums;
  color: var(--ink-muted);
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
  transition: color 150ms var(--ease-out);
}}
.segments label:hover {{ color: var(--ink-secondary); }}
.segments input {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  opacity: 0;
  cursor: pointer;
}}
.segments label:has(:checked) {{ color: var(--ink); }}
.segments label:has(:focus-visible) {{ outline: 2px solid var(--accent); outline-offset: 1px; }}
.indicator {{
  position: absolute;
  z-index: -1;
  inset-block: 3px;
  left: 0;
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: var(--radius-pill);
  pointer-events: none;
}}
.segments[data-motion] .indicator {{
  transition:
    transform 220ms var(--ease-out),
    width 220ms var(--ease-out);
}}

/* Typography */
h1, h2, h3, .stat {{
  margin: 0;
  font-family: var(--display);
  font-weight: var(--display-weight);
  letter-spacing: var(--display-tracking);
  text-wrap: balance;
  color: var(--ink);
}}
h1 {{ font-size: clamp(46px, 6.8vw, 94px); line-height: 1.02; }}
h2 {{ font-size: clamp(28px, 3.2vw, 42px); line-height: 1.12; }}
h3 {{ font-size: 19px; line-height: 1.3; }}
.eyebrow {{
  font: 500 11px/1.4 var(--mono);
  text-transform: uppercase;
  letter-spacing: var(--label-tracking);
  color: var(--ink-muted);
}}
.numeric {{ font-family: var(--mono); font-variant-numeric: tabular-nums; letter-spacing: -.015em; }}
.counter {{ display: inline-block; font-variant-numeric: lining-nums tabular-nums; }}
.stat {{
  font-size: clamp(38px, 4.4vw, 64px);
  line-height: 1.05;
  font-variant-numeric: lining-nums tabular-nums;
}}
.lead {{
  margin: 16px 0 0;
  max-width: 56ch;
  color: var(--ink-secondary);
  font-size: 15.5px;
}}

/* Opening Hero Composition */
.hero {{
  padding-block: clamp(40px, 6vw, 76px) clamp(32px, 5vw, 56px);
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: clamp(28px, 5vw, 64px);
  align-items: center;
}}
.hero-covers {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: clamp(14px, 2vw, 24px);
  align-items: end;
}}
.hero-cover-btn {{
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  display: grid;
  gap: 8px;
  text-align: start;
  color: inherit;
}}
.hero-cover-btn:nth-child(1) {{ transform: translateY(16px); }}
.hero-cover-btn:nth-child(2) {{ transform: translateY(-10px); }}
.hero-cover-btn:nth-child(3) {{ transform: translateY(6px); }}
.hero-cover-frame {{
  aspect-ratio: 2 / 3;
  display: grid;
  align-items: end;
}}
.hero-cover-frame img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
  transition: transform 180ms var(--ease-out), box-shadow 180ms var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .hero-cover-btn:hover .hero-cover-frame img {{ transform: translateY(-3px); }}
}}
.hero-cover-cap {{
  font: 400 11.5px/1.3 var(--mono);
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}

/* KPI Strip (directly on page, neutral hairlines only) */
.kpi-strip {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.kpi-cell {{
  padding: 26px 24px 26px 0;
}}
.kpi-cell + .kpi-cell {{
  padding-inline-start: 28px;
  border-inline-start: 1px solid var(--hairline);
}}
.kpi-label {{
  margin-top: 8px;
  font: 500 11px/1.4 var(--mono);
  text-transform: uppercase;
  letter-spacing: var(--label-tracking);
  color: var(--ink-muted);
}}
.kpi-sub {{
  margin-top: 4px;
  font: 400 12.5px/1.4 var(--body);
  color: var(--ink-secondary);
}}

/* Sections */
main section {{
  margin-block-start: var(--section-gap);
}}
.section-head {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  margin-bottom: 28px;
}}
.section-lead {{
  margin: 10px 0 0;
  max-width: 60ch;
  color: var(--ink-secondary);
  font-size: 14.5px;
}}

/* Breakdown Columns (Acts / Eras) — zero colored stripes */
.breakdown {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.breakdown article {{
  padding: 28px 28px 28px 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.breakdown article + article {{
  padding-inline-start: 28px;
  border-inline-start: 1px solid var(--hairline);
}}
.breakdown-title {{ font-size: 21px; }}
.breakdown-meta {{
  font: 400 12.5px/1.4 var(--mono);
  color: var(--ink-muted);
  font-variant-numeric: tabular-nums;
}}
.breakdown-desc {{
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
  flex: 1;
}}
.breakdown-covers {{
  display: grid;
  grid-template-columns: repeat(3, 56px);
  gap: 10px;
  margin-top: 8px;
  align-items: end;
}}
.breakdown-covers button {{
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  aspect-ratio: 2 / 3;
  display: grid;
  align-items: end;
}}
.breakdown-covers img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
  transition: transform 180ms var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .breakdown-covers button:hover img {{ transform: translateY(-3px); }}
}}

/* Charts (pure SVG, transparent background, hairline rules) */
.chart-legend {{
  display: flex;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
  margin-bottom: 14px;
  font: 400 12px/1.4 var(--mono);
  color: var(--ink-muted);
}}
.leg-item {{ display: inline-flex; align-items: center; gap: 7px; }}
.sw {{ width: 9px; height: 9px; border-radius: 2px; display: inline-block; }}
.chart-wrap {{ width: 100%; overflow-x: auto; }}
.chart {{ display: block; width: 100%; overflow: visible; }}
.chart .grid {{ stroke: var(--hairline); stroke-width: 1; vector-effect: non-scaling-stroke; }}
.chart .baseline {{ stroke: var(--hairline-strong); stroke-width: 1; vector-effect: non-scaling-stroke; }}
.chart text {{ fill: var(--ink-muted); font: 400 11px var(--mono); font-variant-numeric: tabular-nums; }}
.chart .val-label {{ fill: var(--ink-secondary); font: 500 11px var(--mono); }}
.chart .bar-hit {{ cursor: pointer; }}
.chart .bar-hit rect {{ transition: fill 150ms var(--ease-out); }}
.chart .bar-hit:hover rect.primary-seg {{ fill: var(--accent); }}
.chart-note {{
  margin: 12px 0 0;
  font: 400 12px/1.5 var(--mono);
  color: var(--ink-muted);
}}

/* World Atlas 8:4 Split */
.atlas-layout {{
  display: grid;
  grid-template-columns: minmax(0, 8fr) minmax(0, 4fr);
  gap: clamp(24px, 3vw, 44px);
  align-items: start;
  border-block: 1px solid var(--hairline);
  padding-block: 28px;
}}
.country-list {{
  display: flex;
  flex-direction: column;
  max-height: 360px;
  overflow-y: auto;
  scrollbar-width: thin;
}}
.country-row {{
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 12px;
  padding: 9px 10px;
  border: 0;
  border-bottom: 1px solid var(--hairline);
  background: transparent;
  color: var(--ink-secondary);
  text-align: start;
  cursor: pointer;
  font-size: 13.5px;
  transition: background-color 150ms var(--ease-out), color 150ms var(--ease-out);
}}
.country-row:hover {{ background: var(--surface-2); color: var(--ink); }}
.country-row[data-active="true"] {{
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 500;
}}
.country-selected-strip {{
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid var(--hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  flex-wrap: wrap;
}}
.country-thumbs {{
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: end;
}}
.country-thumbs button {{
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  width: 42px;
  aspect-ratio: 2 / 3;
  display: grid;
  align-items: end;
}}
.country-thumbs img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
}}

/* Two-Column Editorial Split (Taxonomy / Authors / Languages / Translators) */
.two-col {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: clamp(28px, 4vw, 56px);
  border-top: 1px solid var(--hairline);
  padding-top: 28px;
}}
.rank-list {{ display: flex; flex-direction: column; gap: 11px; margin-top: 16px; }}
.rank-row {{
  display: grid;
  grid-template-columns: minmax(110px, 150px) minmax(0, 1fr) 54px;
  align-items: center;
  gap: 12px;
  background: none;
  border: 0;
  padding: 3px 0;
  text-align: start;
  color: inherit;
  cursor: pointer;
}}
.rank-row:hover .rank-name {{ color: var(--accent); }}
.rank-name {{
  font-size: 13.5px;
  color: var(--ink-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  transition: color 150ms var(--ease-out);
}}
.rank-track {{ display: block; height: 6px; background: var(--surface-2); border-radius: 2px; overflow: hidden; }}
.rank-fill {{ display: block; height: 100%; background: var(--chart-2); border-radius: 2px; transition: background-color 150ms var(--ease-out); }}
.rank-row:hover .rank-fill {{ background: var(--accent); }}
.rank-val {{ font: 400 12px/1 var(--mono); color: var(--ink-muted); text-align: right; }}

/* Author Roster */
.author-list {{ display: flex; flex-direction: column; margin-top: 14px; }}
.author-row {{
  display: grid;
  grid-template-columns: 36px minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  padding: 9px 6px;
  border: 0;
  border-bottom: 1px solid var(--hairline);
  background: transparent;
  color: inherit;
  text-align: start;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out);
}}
.author-row:hover {{ background: var(--surface-2); }}
.avatar {{
  width: 34px;
  height: 34px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid var(--hairline);
}}
.avatar-mono {{
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--surface-2);
  border: 1px solid var(--hairline);
  display: grid;
  place-items: center;
  font: 500 11px/1 var(--mono);
  color: var(--ink-muted);
}}
.author-tag {{
  font: 400 11px/1 var(--mono);
  color: var(--ink-muted);
  margin-left: 6px;
}}

/* Split Distribution Strip */
.dist-group {{ margin-top: 24px; padding-top: 20px; border-top: 1px solid var(--hairline); }}
.dist-bar {{ display: flex; height: 8px; gap: 2px; margin: 10px 0 8px; }}
.dist-bar span {{ height: 100%; border-radius: 1px; }}
.dist-meta {{
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  font: 400 12px/1.4 var(--mono);
  color: var(--ink-muted);
}}

/* Translator Chips (minimal text links separated by middle dot or quiet hairline pills) */
.translator-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 18px;
  margin-top: 14px;
}}
.trans-row {{
  padding: 8px 0;
  border: 0;
  border-bottom: 1px solid var(--hairline);
  background: none;
  text-align: start;
  cursor: pointer;
  color: inherit;
}}
.trans-row:hover .trans-name {{ color: var(--accent); }}
.trans-name {{ font-size: 13.5px; font-weight: 500; color: var(--ink); transition: color 150ms var(--ease-out); }}
.trans-sub {{ font: 400 11.5px/1.35 var(--mono); color: var(--ink-muted); margin-top: 2px; }}

/* Landmarks Strip */
.landmarks {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.landmark {{
  padding: 24px 22px 24px 0;
  border: 0;
  background: transparent;
  text-align: start;
  color: inherit;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 6px;
  transition: background-color 150ms var(--ease-out);
}}
.landmark + .landmark {{
  padding-inline-start: 24px;
  border-inline-start: 1px solid var(--hairline);
}}
.landmark:hover .landmark-val {{ color: var(--accent); }}
.landmark-val {{
  font-family: var(--display);
  font-size: 24px;
  line-height: 1.15;
  color: var(--ink);
  transition: color 150ms var(--ease-out);
}}
.landmark-sub {{ font-size: 13px; color: var(--ink-secondary); }}

/* Quote Salon (generous quiet space, no giant quote decoration) */
.quote-salon {{
  padding-block: clamp(32px, 5vw, 56px);
  border-block: 1px solid var(--hairline);
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 28px;
  align-items: end;
}}
blockquote {{
  margin: 14px 0 0;
  max-width: 42ch;
  font: 400 clamp(22px, 2.7vw, 34px)/1.42 var(--literary);
  letter-spacing: -.018em;
  text-wrap: pretty;
  color: var(--ink);
}}
.quote-attr {{
  margin-top: 18px;
  font: 400 13px/1.5 var(--mono);
  color: var(--ink-muted);
}}
.quote-controls {{
  display: flex;
  align-items: center;
  gap: 8px;
}}

/* Book Shelf (the visual centerpiece) */
.shelf-controls {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding-bottom: 18px;
  margin-bottom: 24px;
  border-bottom: 1px solid var(--hairline);
}}
.shelf-inputs {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
.text-input, .select-quiet {{
  background: transparent;
  border: 1px solid var(--hairline);
  border-radius: var(--radius-sm);
  padding: 7px 11px;
  font-size: 13px;
  color: var(--ink);
  outline: none;
}}
.text-input {{ min-width: 210px; }}
.text-input:focus, .select-quiet:focus {{ border-color: var(--accent); }}
.select-quiet option {{ background: var(--surface); color: var(--ink); }}

.shelf {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(128px, 1fr));
  gap: 32px clamp(14px, 2vw, 24px);
}}
.book {{
  display: grid;
  align-content: start;
  gap: 9px;
  padding: 0;
  background: none;
  border: 0;
  color: inherit;
  text-align: start;
  cursor: pointer;
}}
.cover {{
  display: grid;
  align-items: end;
  aspect-ratio: 2 / 3;
  background: transparent;
}}
.cover img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  transition: transform 180ms var(--ease-out), box-shadow 180ms var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .book:hover .cover img {{
    transform: translateY(-3px);
    box-shadow: var(--cover-shadow);
  }}
}}
.book-title {{
  font-size: 13px;
  font-weight: 500;
  line-height: 1.3;
  color: var(--ink);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}
.book-author {{
  font-size: 12px;
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.book-date {{
  font: 400 11px/1 var(--mono);
  color: var(--ink-muted);
}}
.shelf-more {{
  margin-top: 28px;
  text-align: center;
}}

/* Currently Reading Nightstand */
.nightstand {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.night-item {{
  padding: 24px 24px 24px 0;
  display: flex;
  gap: 16px;
  align-items: end;
}}
.night-item + .night-item {{
  padding-inline-start: 24px;
  border-inline-start: 1px solid var(--hairline);
}}
.night-item img {{
  width: 58px;
  height: 87px;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
  flex-shrink: 0;
}}

/* Tooltip (neutral surface, thin border, zero shadow) */
.tooltip {{
  position: fixed;
  z-index: 60;
  padding: 8px 12px;
  border: 1px solid var(--hairline-strong);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--ink);
  font: 400 12px/1.45 var(--mono);
  pointer-events: none;
  opacity: 0;
  visibility: hidden;
  transform: translateY(3px);
  max-width: 280px;
  transition:
    opacity 94ms var(--ease-out),
    transform 94ms var(--ease-out),
    visibility 0s linear 94ms;
}}
.tooltip[data-open] {{
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
  transition-duration: 125ms, 125ms, 0s;
  transition-delay: 0s;
}}

/* Native Dialog & Side Dossier Drawer (exact chatcn + Astra spec, zero vh/dvh units) */
dialog {{
  --enter: 220ms;
  --exit: 165ms;
  --curve: var(--ease-out);
  --closed: scale(.96);

  padding: clamp(24px, 3.5vw, 36px);
  border: 1px solid var(--hairline);
  border-radius: var(--radius);
  background: var(--surface);
  color: var(--ink);
  max-width: min(680px, 92vw);
  width: 100%;
  opacity: 0;
  transform: var(--closed);
  transition:
    opacity var(--exit) var(--curve),
    transform var(--exit) var(--curve),
    display var(--exit) allow-discrete,
    overlay var(--exit) allow-discrete;
}}
dialog[open] {{
  opacity: 1;
  transform: none;
  transition-duration: var(--enter);
}}
dialog::backdrop {{
  background: var(--scrim);
  opacity: 0;
  transition:
    opacity var(--exit) var(--ease-out),
    display var(--exit) allow-discrete,
    overlay var(--exit) allow-discrete;
}}
dialog[open]::backdrop {{
  opacity: 1;
  transition-duration: var(--enter);
}}
dialog.drawer {{
  --enter: 280ms;
  --exit: 210ms;
  --curve: var(--ease-drawer);
  --closed: translateX(100%);

  position: fixed;
  inset: 0 0 0 auto;
  width: min(500px, 94vw);
  max-width: none;
  height: auto;
  max-height: none;
  margin: 0;
  padding: clamp(24px, 3.5vw, 38px);
  border: 0;
  border-inline-start: 1px solid var(--hairline);
  border-radius: 0;
  overscroll-behavior: contain;
  overflow-y: auto;
}}
html:has(dialog[open]) {{ overflow: hidden; }}
@starting-style {{
  dialog[open] {{ opacity: 0; transform: var(--closed); }}
  dialog[open]::backdrop {{ opacity: 0; }}
}}

.drawer-top {{
  position: sticky;
  top: 0;
  background: var(--surface);
  padding-bottom: 14px;
  margin-bottom: 20px;
  border-bottom: 1px solid var(--hairline);
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.dossier-head {{
  display: grid;
  grid-template-columns: 124px minmax(0, 1fr);
  gap: 20px;
  align-items: start;
  padding-bottom: 22px;
  border-bottom: 1px solid var(--hairline);
}}
.dossier-head img {{
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: contain;
  object-position: top;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
}}
.meta-table {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px 20px;
  padding-block: 20px;
  border-bottom: 1px solid var(--hairline);
}}
.meta-k {{ font: 500 10.5px/1.3 var(--mono); text-transform: uppercase; letter-spacing: var(--label-tracking); color: var(--ink-muted); }}
.meta-v {{ font-size: 14px; color: var(--ink); margin-top: 3px; }}
.tag-list {{ display: flex; flex-wrap: wrap; gap: 6px; padding-block: 18px; }}
.tag-btn {{
  border: 1px solid var(--hairline);
  background: transparent;
  color: var(--ink-secondary);
  border-radius: var(--radius-pill);
  padding: 4px 10px;
  font: 400 11.5px/1.2 var(--mono);
  cursor: pointer;
}}
.tag-btn:hover {{ border-color: var(--accent); color: var(--accent); }}

/* Recap Dialog */
.recap-progress {{ display: grid; gap: 5px; margin-bottom: 24px; }}
.recap-seg {{ height: 2px; background: var(--hairline); cursor: pointer; }}
.recap-seg.done {{ background: var(--ink-muted); }}
.recap-seg.active {{ background: var(--accent); }}
.recap-stage {{ min-height: 280px; display: flex; flex-direction: column; justify-content: center; }}
.recap-foot {{
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--hairline);
  display: flex;
  justify-content: space-between;
  align-items: center;
}}

/* Colophon */
footer {{
  margin-block: var(--section-gap) 48px;
  padding-top: 20px;
  border-top: 1px solid var(--hairline);
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  font: 400 12px/1.5 var(--mono);
  color: var(--ink-muted);
}}

/* Live region for screen readers */
.sr-only {{
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}}

@media (max-width: 960px) {{
  .hero {{ grid-template-columns: 1fr; }}
  .hero-covers {{ max-width: 440px; }}
  .kpi-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .kpi-cell:nth-child(3) {{ padding-inline-start: 0; border-inline-start: 0; border-top: 1px solid var(--hairline); }}
  .kpi-cell:nth-child(4) {{ border-top: 1px solid var(--hairline); }}
  .atlas-layout, .two-col {{ grid-template-columns: 1fr; }}
  .landmarks {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .landmark:nth-child(3) {{ padding-inline-start: 0; border-inline-start: 0; border-top: 1px solid var(--hairline); }}
  .landmark:nth-child(4) {{ border-top: 1px solid var(--hairline); }}
}}
@media (max-width: 720px) {{
  .breakdown, .nightstand {{ grid-template-columns: 1fr; }}
  .breakdown article + article, .night-item + .night-item {{
    padding-inline-start: 0;
    border-inline-start: 0;
    border-block-start: 1px solid var(--hairline);
  }}
  .quote-salon {{ grid-template-columns: 1fr; }}
  .translator-grid {{ grid-template-columns: 1fr; }}
  .hero-surface::before {{ opacity: calc(var(--pattern-opacity) * .6); }}
}}
@media (max-width: 520px) {{
  dialog.drawer {{ width: 100vw; }}
  .dossier-head {{ grid-template-columns: 1fr; }}
}}

/* Input Modality & Reduced Motion (must remain at end of stylesheet) */
html[data-input="keyboard"] *,
html[data-input="keyboard"] *::before,
html[data-input="keyboard"] *::after,
html[data-input="keyboard"] dialog::backdrop {{
  transition-duration: 0s !important;
  animation-duration: 0s !important;
  transition-delay: 0s !important;
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after, dialog::backdrop {{
    transition-duration: 0s !important;
    animation-duration: 0s !important;
    transition-delay: 0s !important;
    scroll-behavior: auto !important;
  }}
}}
</style>
</head>
<body>

<div class="hero-surface">
  <div class="shell">
    <header class="masthead">
      <div class="brand">
        <span class="brand-name">Reading Archive</span>
        <span class="brand-meta" id="brandMeta"></span>
      </div>
      <div class="masthead-right">
        <button class="btn-quiet pressable" id="openRecap" type="button">Recap</button>
        <button class="btn-quiet pressable" id="openPoster" type="button">Export card</button>
        <div class="segment-scroll">
          <div class="segments" id="themeGroup" role="radiogroup" aria-label="Theme">
            <span class="indicator" aria-hidden="true"></span>
            <label><input type="radio" name="theme" value="babel" checked /><span>Babel</span></label>
            <label><input type="radio" name="theme" value="nature" /><span>Nature</span></label>
            <label><input type="radio" name="theme" value="scifi" /><span>Sci-Fi</span></label>
          </div>
        </div>
      </div>
    </header>

    <nav class="period-bar" aria-label="Reading period">
      <div class="segment-scroll">
        <div class="segments" id="periodGroup" role="radiogroup" aria-label="Reading period">
          <span class="indicator" aria-hidden="true"></span>
        </div>
      </div>
      <span class="eyebrow" id="periodSpanNote"></span>
    </nav>

    <div class="hero">
      <div>
        <div class="eyebrow" id="heroEyebrow"></div>
        <h1 id="heroTitle" style="margin-top:12px;"></h1>
        <p class="lead" id="heroLead"></p>
      </div>
      <div class="hero-covers" id="heroCovers" aria-label="Selected covers"></div>
    </div>
  </div>
</div>

<div class="shell">
  <div class="kpi-strip" id="kpiStrip">
    <div class="kpi-cell"><div class="stat"><span class="counter" id="kBooks">—</span></div><div class="kpi-label">Books</div><div class="kpi-sub" id="kBooksSub"></div></div>
    <div class="kpi-cell"><div class="stat"><span class="counter" id="kPages">—</span></div><div class="kpi-label">Pages</div><div class="kpi-sub" id="kPagesSub"></div></div>
    <div class="kpi-cell"><div class="stat"><span class="counter" id="kAuthors">—</span></div><div class="kpi-label">Authors</div><div class="kpi-sub" id="kAuthorsSub"></div></div>
    <div class="kpi-cell"><div class="stat"><span class="counter" id="kCountries">—</span></div><div class="kpi-label">Countries</div><div class="kpi-sub" id="kCountriesSub"></div></div>
  </div>
</div>

<main class="shell">
  <!-- 01. CHRONOLOGICAL BREAKDOWN -->
  <section id="sec-breakdown">
    <div class="section-head">
      <div>
        <div class="eyebrow">01 / Chronology</div>
        <h2 id="breakdownHeading">Three movements</h2>
      </div>
    </div>
    <div class="breakdown" id="breakdownGrid"></div>
  </section>

  <!-- 02. CADENCE & FORMAT -->
  <section id="sec-cadence">
    <div class="section-head">
      <div>
        <div class="eyebrow">02 / Rhythm</div>
        <h2 id="cadenceHeading">Reading cadence</h2>
        <p class="section-lead" id="cadenceLead"></p>
      </div>
      <div class="segment-scroll">
        <div class="segments" id="cadenceGroup" role="radiogroup" aria-label="Cadence view">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="cadence" value="pages" checked /><span>Pages</span></label>
          <label><input type="radio" name="cadence" value="books" /><span>Books</span></label>
          <label><input type="radio" name="cadence" value="third" /><span id="cadenceThirdLabel">Ribbon</span></label>
        </div>
      </div>
    </div>
    <div class="chart-legend" id="cadenceLegend"></div>
    <div class="chart-wrap" id="cadenceChart"></div>
    <p class="chart-note" id="cadenceNote"></p>
  </section>

  <!-- 03. CHRONOSCOPE -->
  <section id="sec-chronoscope">
    <div class="section-head">
      <div>
        <div class="eyebrow">03 / Chronoscope</div>
        <h2 id="chronoHeading">Publication era and length</h2>
        <p class="section-lead" id="chronoLead"></p>
      </div>
    </div>
    <div class="chart-legend" id="chronoLegend"></div>
    <div class="chart-wrap" id="chronoChart"></div>
    <p class="chart-note" id="chronoNote"></p>
  </section>

  <!-- 04. WORLD ATLAS -->
  <section id="sec-atlas">
    <div class="section-head">
      <div>
        <div class="eyebrow">04 / Geography</div>
        <h2 id="atlasHeading">Origins of authorship</h2>
        <p class="section-lead" id="atlasLead"></p>
      </div>
    </div>
    <div class="atlas-layout">
      <div>
        <div class="chart-wrap" id="atlasMap"></div>
        <div class="country-selected-strip" id="countryDetail"></div>
      </div>
      <div>
        <div class="eyebrow" style="margin-bottom:10px;">Ranked by books</div>
        <div class="country-list" id="countryList"></div>
      </div>
    </div>
  </section>

  <!-- 05. TAXONOMY, LANGUAGES, TRANSLATORS & AUTHORS -->
  <section id="sec-taxonomy">
    <div class="section-head">
      <div>
        <div class="eyebrow">05 / Composition</div>
        <h2>Shelves, voices, and tongues</h2>
      </div>
    </div>
    <div class="two-col">
      <div>
        <div class="eyebrow">Bookshelves — click to filter shelf</div>
        <div class="rank-list" id="shelfRank"></div>

        <div class="dist-group" id="langFormatBlock"></div>
      </div>
      <div>
        <div class="eyebrow" id="authorHeading">Most read authors</div>
        <div class="author-list" id="authorRank"></div>

        <div class="dist-group" id="translatorBlock"></div>
      </div>
    </div>
  </section>

  <!-- 06. LANDMARKS -->
  <section id="sec-landmarks">
    <div class="section-head">
      <div>
        <div class="eyebrow">06 / Landmarks</div>
        <h2>Notable coordinates</h2>
      </div>
    </div>
    <div class="landmarks" id="landmarksStrip"></div>
  </section>

  <!-- 07. QUOTE SALON -->
  <section id="sec-quotes">
    <div class="section-head" style="margin-bottom:16px;">
      <div>
        <div class="eyebrow">07 / Excerpts</div>
        <h2>From your highlights</h2>
      </div>
    </div>
    <div class="quote-salon" id="quoteSalon"></div>
  </section>

  <!-- 08. THE SHELF -->
  <section id="sec-shelf">
    <div class="section-head">
      <div>
        <div class="eyebrow">08 / Catalogue</div>
        <h2 id="shelfHeading">The shelf</h2>
      </div>
      <div class="eyebrow" id="shelfCount"></div>
    </div>
    <div class="shelf-controls">
      <div class="shelf-inputs">
        <input class="text-input" id="shelfSearch" type="search" placeholder="Filter by title, author, shelf..." aria-label="Search shelf" />
        <select class="select-quiet" id="filterMedium" aria-label="Filter by medium">
          <option value="all">All media</option>
          <option value="prose">Prose &amp; text</option>
          <option value="visual">Visual (manga, graphic, art)</option>
        </select>
        <select class="select-quiet" id="filterLang" aria-label="Filter by language">
          <option value="all">All languages</option>
          <option value="English">English</option>
          <option value="Spanish">Spanish</option>
        </select>
        <select class="select-quiet" id="filterFormat" aria-label="Filter by format">
          <option value="all">All formats</option>
          <option value="physical">Physical</option>
          <option value="virtual">Virtual</option>
          <option value="audiobook">Audiobook</option>
        </select>
        <span id="activeTagWrap"></span>
      </div>
      <select class="select-quiet" id="shelfSort" aria-label="Sort shelf">
        <option value="date-desc">Most recent first</option>
        <option value="date-asc">Chronological</option>
        <option value="pages-desc">Longest first</option>
        <option value="year-asc">Oldest published</option>
        <option value="title-asc">Title A–Z</option>
      </select>
    </div>
    <div class="shelf" id="shelfGrid"></div>
    <div class="shelf-more" id="shelfMore"></div>
  </section>

  <!-- 09. CURRENTLY READING -->
  <section id="sec-nightstand">
    <div class="section-head">
      <div>
        <div class="eyebrow">09 / Open now</div>
        <h2>On the nightstand</h2>
      </div>
    </div>
    <div class="nightstand" id="nightstandGrid"></div>
  </section>
</main>

<footer class="shell">
  <span id="footerLeft"></span>
  <span>Built read-only from Sapientia &middot; Library_base.base</span>
</footer>

<div class="sr-only" id="liveStatus" aria-live="polite"></div>
<div class="tooltip" id="tooltip" role="tooltip"></div>

<!-- Native Side Dossier Drawer -->
<dialog id="dossier" class="drawer" aria-labelledby="dossierTitle">
  <div class="drawer-top">
    <span class="eyebrow" id="dossierKicker">Bibliographic dossier</span>
    <form method="dialog"><button class="btn-quiet pressable" aria-label="Close dossier">Close</button></form>
  </div>
  <div id="dossierContent"></div>
</dialog>

<!-- Recap Dialog -->
<dialog id="recapDialog" aria-labelledby="recapTitle">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
    <span class="eyebrow" id="recapEyebrow">Period recap</span>
    <form method="dialog"><button class="btn-quiet pressable" aria-label="Close recap">Close</button></form>
  </div>
  <div class="recap-progress" id="recapProgress"></div>
  <div class="recap-stage" id="recapStage"></div>
  <div class="recap-foot">
    <button class="btn-quiet pressable" id="recapPrev" type="button">&larr; Previous</button>
    <span class="numeric" style="font-size:12px;color:var(--ink-muted);" id="recapCount"></span>
    <button class="btn-quiet pressable" id="recapNext" type="button">Next &rarr;</button>
  </div>
</dialog>

<!-- Export Card Dialog -->
<dialog id="posterDialog" aria-labelledby="posterTitle" style="max-width:480px;">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
    <span class="eyebrow" id="posterTitle">1080 &times; 1350 Summary Card</span>
    <form method="dialog"><button class="btn-quiet pressable" aria-label="Close export">Close</button></form>
  </div>
  <canvas id="posterCanvas" width="1080" height="1350" style="width:100%;max-width:360px;margin:0 auto 16px;display:block;border:1px solid var(--hairline);border-radius:var(--radius-sm);"></canvas>
  <div style="display:flex;justify-content:center;gap:10px;">
    <button class="btn-quiet pressable" id="downloadPoster" type="button" style="border-color:var(--ink);color:var(--ink);">Download PNG</button>
  </div>
</dialog>

<script>
const DATA = {json_blob};
const ALL_BOOKS = DATA.books;
const BOOK_BY_ID = Object.fromEntries(ALL_BOOKS.map(b => [b.id, b]));
const AUTHOR_BY_NAME = Object.fromEntries(DATA.authors.map(a => [a.name, a]));
const YEARS_ASC = [...DATA.meta.years].sort((a, b) => a - b);
const LATEST_YEAR = YEARS_ASC[YEARS_ASC.length - 1];
const FIRST_YEAR = YEARS_ASC[0];

const root = document.documentElement;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
document.addEventListener("pointerdown", () => {{ root.dataset.input = "pointer"; }}, true);
document.addEventListener("keydown", () => {{ root.dataset.input = "keyboard"; }}, true);
const canAnimate = () => !reducedMotion.matches && root.dataset.input === "pointer";

const numFmt = new Intl.NumberFormat("en-US");
const fmt = n => n == null ? "—" : numFmt.format(n);
const fmtYr = y => y == null ? "Undated" : (y < 0 ? `${{Math.abs(y)}} BCE` : String(y));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
const initials = name => name.split(/\\s+/).filter(Boolean).slice(0, 2).map(w => w[0].toUpperCase()).join("") || "?";

// State
let currentPeriod = String(LATEST_YEAR);
let currentTheme = "babel";
let cadenceMode = "pages";
let selectedCountry = null;
let quoteIdx = 0;
let shelfTag = "";
let shelfLimit = 48;

// Restore saved theme & period before wiring segments
try {{
  const savedTheme = localStorage.getItem("reading-theme");
  if (savedTheme && ["babel", "nature", "scifi"].includes(savedTheme)) currentTheme = savedTheme;
  const savedPeriod = localStorage.getItem("reading-period");
  if (savedPeriod && (savedPeriod === "all" || YEARS_ASC.map(String).includes(savedPeriod))) currentPeriod = savedPeriod;
}} catch {{}}
root.dataset.theme = currentTheme;

// Tooltip
const tipEl = document.getElementById("tooltip");
function showTip(evt, html) {{
  tipEl.innerHTML = html;
  tipEl.setAttribute("data-open", "");
  moveTip(evt);
}}
function moveTip(evt) {{
  const pad = 12;
  let x = evt.clientX + pad, y = evt.clientY + pad;
  const r = tipEl.getBoundingClientRect();
  if (x + r.width > window.innerWidth - 8) x = evt.clientX - r.width - pad;
  if (y + r.height > window.innerHeight - 8) y = evt.clientY - r.height - pad;
  tipEl.style.left = Math.max(8, x) + "px";
  tipEl.style.top = Math.max(8, y) + "px";
}}
function hideTip() {{ tipEl.removeAttribute("data-open"); }}

// Atomic settling counter (Astra 6.3 + chatcn spec)
function updateCounter(el, value) {{
  const next = value == null ? "—" : fmt(value);
  if (el.textContent === next) return;
  el.getAnimations().forEach(a => a.cancel());
  el.textContent = next;
  if (!canAnimate()) return;
  el.animate(
    [{{ opacity: .35, transform: "translateY(5px)" }}, {{ opacity: 1, transform: "translateY(0)" }}],
    {{ duration: 180, easing: "cubic-bezier(.23, 1, .32, 1)" }}
  );
}}

// Build period selector radios
function buildPeriodRadios() {{
  const pg = document.getElementById("periodGroup");
  let html = `<span class="indicator" aria-hidden="true"></span>`;
  html += `<label><input type="radio" name="period" value="all" ${{currentPeriod === "all" ? "checked" : ""}} /><span>All time</span></label>`;
  YEARS_ASC.forEach(y => {{
    html += `<label><input type="radio" name="period" value="${{y}}" ${{currentPeriod === String(y) ? "checked" : ""}} /><span>${{y}}</span></label>`;
  }});
  pg.innerHTML = html;
  const themeInput = document.querySelector(`#themeGroup input[value="${{currentTheme}}"]`);
  if (themeInput) themeInput.checked = true;
}}

// Sliding indicator engine
const indicatorUpdaters = [];
function initSegmentedControls() {{
  document.querySelectorAll(".segments").forEach(group => {{
    const indicator = group.querySelector(".indicator");
    function pos(animate = false) {{
      const sel = group.querySelector(":checked")?.closest("label");
      if (!sel || !indicator) return;
      group.toggleAttribute("data-motion", animate && canAnimate());
      indicator.style.width = `${{sel.offsetWidth}}px`;
      indicator.style.transform = `translateX(${{sel.offsetLeft}}px)`;
    }}
    indicatorUpdaters.push(pos);
    group.addEventListener("change", ({{ target }}) => {{
      const {{ name, value }} = target;
      if (name === "theme") {{
        currentTheme = value;
        root.dataset.theme = value;
        try {{ localStorage.setItem("reading-theme", value); }} catch {{}}
      }} else if (name === "period") {{
        currentPeriod = value;
        selectedCountry = null;
        quoteIdx = 0;
        shelfTag = "";
        shelfLimit = 48;
        try {{ localStorage.setItem("reading-period", value); }} catch {{}}
        renderAll();
      }} else if (name === "cadence") {{
        cadenceMode = value;
        renderCadence(getPeriodView());
      }}
      pos(true);
      target.closest("label").scrollIntoView({{ block: "nearest", inline: "nearest", behavior: canAnimate() ? "smooth" : "instant" }});
    }});
    const ro = new ResizeObserver(() => pos(false));
    group.querySelectorAll("label").forEach(l => ro.observe(l));
    pos(false);
  }});
  if (document.fonts && document.fonts.ready) {{
    document.fonts.ready.then(() => indicatorUpdaters.forEach(fn => fn(false)));
  }}
}}

// Compute view model for selected period
function getPeriodView() {{
  const isAll = currentPeriod === "all";
  const yr = isAll ? null : Number(currentPeriod);
  const books = isAll ? ALL_BOOKS : ALL_BOOKS.filter(b => b.year === yr);
  const prevBooks = (!isAll && YEARS_ASC.includes(yr - 1)) ? ALL_BOOKS.filter(b => b.year === yr - 1) : null;

  const pages = books.reduce((a, b) => a + b.pages, 0);
  const prevPages = prevBooks ? prevBooks.reduce((a, b) => a + b.pages, 0) : null;

  const authorMap = new Map();
  books.forEach(b => {{
    b.authors.forEach(an => {{
      if (!authorMap.has(an)) authorMap.set(an, {{ name: an, books: [], pages: 0 }});
      const e = authorMap.get(an);
      e.books.push(b);
      e.pages += b.pages;
    }});
  }});
  const authors = [...authorMap.values()].map(a => {{
    const meta = AUTHOR_BY_NAME[a.name] || {{}};
    const isNew = !isAll && meta.first_read_year === yr;
    return {{ ...a, meta, isNew, count: a.books.length }};
  }}).sort((a, b) => b.count - a.count || b.pages - a.pages || a.name.localeCompare(b.name));

  // Country stats (distinct books per country)
  const countryMap = new Map();
  books.forEach(b => {{
    b.countries.forEach(c => {{
      if (!DATA.countries_geo[c]) return;
      if (!countryMap.has(c)) countryMap.set(c, {{ country: c, geo: DATA.countries_geo[c], books: [], authors: new Set(), pages: 0 }});
      const e = countryMap.get(c);
      e.books.push(b);
      e.pages += b.pages;
      b.authors.forEach(an => {{
        const am = AUTHOR_BY_NAME[an];
        if (am && am.country === c) e.authors.add(an);
      }});
    }});
  }});
  const countries = [...countryMap.values()].map(c => ({{ ...c, count: c.books.length, authorList: [...c.authors] }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages || a.country.localeCompare(b.country));

  // Shelves
  const shelfMap = new Map();
  books.forEach(b => {{
    new Set(b.shelves).forEach(s => {{
      if (!shelfMap.has(s)) shelfMap.set(s, {{ shelf: s, count: 0, pages: 0 }});
      const e = shelfMap.get(s);
      e.count += 1;
      e.pages += b.pages;
    }});
  }});
  const shelves = [...shelfMap.values()].sort((a, b) => b.count - a.count || b.pages - a.pages);

  // Translators
  const transMap = new Map();
  books.forEach(b => {{
    b.translators.forEach(t => {{
      if (!transMap.has(t)) transMap.set(t, {{ name: t, books: [], pages: 0 }});
      const e = transMap.get(t);
      e.books.push(b);
      e.pages += b.pages;
    }});
  }});
  const translators = [...transMap.values()].sort((a, b) => b.books.length - a.books.length || b.pages - a.pages);

  // Highlights matched to books in this period
  const bookIds = new Set(books.map(b => b.id));
  const highlights = DATA.highlights.filter(h => bookIds.has(h.book_id));

  // Rated
  const rated = books.filter(b => b.rating != null);
  const avgRating = rated.length ? (rated.reduce((a, b) => a + b.rating, 0) / rated.length).toFixed(2) : null;

  return {{ isAll, yr, books, prevBooks, pages, prevPages, authors, countries, shelves, translators, highlights, rated, avgRating }};
}}

function renderHeroAndKPIs(v) {{
  document.getElementById("brandMeta").textContent = `${{DATA.meta.read_books_count}} books · ${{FIRST_YEAR}}–${{LATEST_YEAR}}`;
  document.getElementById("periodSpanNote").textContent = v.isAll
    ? `${{YEARS_ASC.length}} tracked years`
    : `${{v.books.length}} books · ${{fmt(v.pages)}} pages`;

  document.getElementById("heroEyebrow").textContent = v.isAll
    ? `YOUR LIBRARY · ${{FIRST_YEAR}}–${{LATEST_YEAR}}`
    : `YOUR LIBRARY · ${{v.yr}}`;

  document.getElementById("heroTitle").textContent = v.isAll
    ? "A decade of reading."
    : "Your year in books.";

  const datedPub = v.books.filter(b => b.original_publish_year != null);
  const oldest = datedPub.length ? datedPub.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b) : null;
  const newest = datedPub.length ? datedPub.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b) : null;
  const spanStr = oldest && newest ? `spanning ${{fmtYr(oldest.original_publish_year)}} to ${{fmtYr(newest.original_publish_year)}}` : "";

  const proseN = v.books.filter(b => b.broad_medium === "prose").length;
  const visN = v.books.length - proseN;
  const virtN = v.books.filter(b => b.format === "virtual").length;
  const virtPct = v.books.length ? Math.round(100 * virtN / v.books.length) : 0;

  document.getElementById("heroLead").textContent = v.isAll
    ? `${{fmt(v.books.length)}} finished volumes across ${{YEARS_ASC.length}} years—${{fmt(v.pages)}} pages, ${{v.authors.length}} authors, and ${{v.countries.length}} countries, ${{spanStr}}.`
    : `${{fmt(v.books.length)}} volumes (${{proseN}} prose, ${{visN}} visual) and ${{fmt(v.pages)}} pages${{spanStr ? ", " + spanStr : ""}}. Virtual format accounted for ${{virtPct}}% of your reading.`;

  // 3 aligned landmark covers for the period (longest/highest-rated varied authors)
  const picks = [];
  const usedAuth = new Set();
  const sortedForHero = [...v.books].sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages);
  for (const b of sortedForHero) {{
    const key = b.authors[0] || b.id;
    if (!usedAuth.has(key) && b.cover) {{
      picks.push(b);
      usedAuth.add(key);
    }}
    if (picks.length === 3) break;
  }}
  while (picks.length < 3 && picks.length < v.books.length) {{
    const next = v.books.find(b => !picks.includes(b));
    if (!next) break;
    picks.push(next);
  }}

  document.getElementById("heroCovers").innerHTML = picks.map(b => `
    <button class="hero-cover-btn" type="button" data-book-id="${{b.id}}">
      <span class="hero-cover-frame"><img src="${{b.cover}}" alt="${{esc(b.short_title)}}" /></span>
      <span class="hero-cover-cap">${{esc(b.short_title)}}</span>
    </button>
  `).join("");
  document.querySelectorAll("#heroCovers .hero-cover-btn").forEach(btn => {{
    btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
  }});

  // KPIs
  updateCounter(document.getElementById("kBooks"), v.books.length);
  updateCounter(document.getElementById("kPages"), v.pages);
  updateCounter(document.getElementById("kAuthors"), v.authors.length);
  updateCounter(document.getElementById("kCountries"), v.countries.length);

  if (!v.isAll && v.prevBooks && v.prevBooks.length > 0) {{
    const dB = Math.round(100 * (v.books.length - v.prevBooks.length) / v.prevBooks.length);
    const dP = Math.round(100 * (v.pages - v.prevPages) / v.prevPages);
    document.getElementById("kBooksSub").textContent = `${{dB >= 0 ? "+" : ""}}${{dB}}% vs ${{v.yr - 1}} (${{v.prevBooks.length}})`;
    document.getElementById("kPagesSub").textContent = `${{dP >= 0 ? "+" : ""}}${{dP}}% · avg ${{Math.round(v.pages / Math.max(1, v.books.length))}}p/book`;
  }} else {{
    const avgP = v.books.length ? Math.round(v.pages / v.books.length) : 0;
    document.getElementById("kBooksSub").textContent = v.isAll ? `${{YEARS_ASC.length}} active years` : (v.avgRating ? `${{v.avgRating}}★ avg (${{v.rated.length}} rated)` : "—");
    document.getElementById("kPagesSub").textContent = `avg ${{fmt(avgP)}} pages / book`;
  }}
  const newAuth = v.authors.filter(a => a.isNew).length;
  document.getElementById("kAuthorsSub").textContent = v.isAll
    ? `${{v.avgRating ? v.avgRating + "★ all-time avg" : ""}}`
    : `${{newAuth}} first-time (${{v.authors.length ? Math.round(100 * newAuth / v.authors.length) : 0}}%)`;
  const continents = new Set(v.countries.map(c => c.geo.continent)).size;
  document.getElementById("kCountriesSub").textContent = `${{continents}} continent${{continents === 1 ? "" : "s"}}`;
}}

function renderBreakdown(v) {{
  let groups;
  if (v.isAll) {{
    document.getElementById("breakdownHeading").textContent = "Three chapters of the archive";
    groups = [
      {{ idx: "01", label: "Early Archive", range: "2016 — 2019", books: v.books.filter(b => b.year <= 2019) }},
      {{ idx: "02", label: "Peak Expansion", range: "2020 — 2021", books: v.books.filter(b => b.year >= 2020 && b.year <= 2021) }},
      {{ idx: "03", label: "Curated Years", range: "2022 — 2026", books: v.books.filter(b => b.year >= 2022) }},
    ];
  }} else {{
    document.getElementById("breakdownHeading").textContent = `Three movements of ${{v.yr}}`;
    groups = [
      {{ idx: "01", label: "The Opening", range: "January — April", books: v.books.filter(b => b.month <= 4) }},
      {{ idx: "02", label: "The Middle", range: "May — August", books: v.books.filter(b => b.month >= 5 && b.month <= 8) }},
      {{ idx: "03", label: "The Close", range: "September — December", books: v.books.filter(b => b.month >= 9) }},
    ];
  }}

  document.getElementById("breakdownGrid").innerHTML = groups.map(g => {{
    const gPages = g.books.reduce((a, b) => a + b.pages, 0);
    // Top 2 shelves in this partition
    const sc = new Map();
    g.books.forEach(b => b.shelves.forEach(s => sc.set(s, (sc.get(s) || 0) + 1)));
    const topSh = [...sc.entries()].sort((a, b) => b[1] - a[1]).slice(0, 3).map(x => x[0]);
    const longest = g.books.length ? g.books.reduce((a, b) => a.pages >= b.pages ? a : b) : null;
    const desc = g.books.length
      ? `Anchored by ${{longest.short_title}} (${{fmt(longest.pages)}}p)${{topSh.length ? " · " + topSh.join(", ") : ""}}.`
      : "No finished books logged in this interval.";
    // 3 distinct covers
    const sample = [];
    const seenA = new Set();
    for (const b of [...g.books].sort((a, b) => b.pages - a.pages)) {{
      const k = b.authors[0] || b.id;
      if (!seenA.has(k)) {{ sample.push(b); seenA.add(k); }}
      if (sample.length === 3) break;
    }}
    while (sample.length < 3 && sample.length < g.books.length) {{
      const n = g.books.find(b => !sample.includes(b));
      if (!n) break;
      sample.push(n);
    }}
    return `
      <article>
        <div class="eyebrow">${{g.idx}} / ${{esc(g.label)}}</div>
        <h3 class="breakdown-title">${{esc(g.range)}}</h3>
        <div class="breakdown-meta">${{g.books.length}} book${{g.books.length === 1 ? "" : "s"}} &middot; ${{fmt(gPages)}} pages</div>
        <p class="breakdown-desc">${{esc(desc)}}</p>
        <div class="breakdown-covers">
          ${{sample.map(b => `<button type="button" data-book-id="${{b.id}}" title="${{esc(b.short_title)}}"><img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" /></button>`).join("")}}
        </div>
      </article>
    `;
  }}).join("");

  document.querySelectorAll("#breakdownGrid button[data-book-id]").forEach(btn => {{
    btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
  }});
}}

function renderCadence(v) {{
  const thirdLbl = document.getElementById("cadenceThirdLabel");
  thirdLbl.textContent = v.isAll ? "Format shift" : "Ribbon";
  // Recalculate indicator widths when label changes
  indicatorUpdaters.forEach(fn => fn(false));

  const leg = document.getElementById("cadenceLegend");
  const stage = document.getElementById("cadenceChart");
  const note = document.getElementById("cadenceNote");

  if (v.isAll) {{
    document.getElementById("cadenceHeading").textContent = "Annual cadence & format shift";
    document.getElementById("cadenceLead").textContent = "Ten tracked years in Sapientia. Notice how physical editions dominated every year until 2026 crossed into digital majority (55.8% virtual).";
    const rows = YEARS_ASC.map(y => {{
      const bs = ALL_BOOKS.filter(b => b.year === y);
      return {{
        label: String(y),
        year: y,
        books: bs.length,
        pages: bs.reduce((a, b) => a + b.pages, 0),
        proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0),
        visP: bs.filter(b => b.broad_medium === "visual").reduce((a, b) => a + b.pages, 0),
        proseB: bs.filter(b => b.broad_medium === "prose").length,
        visB: bs.filter(b => b.broad_medium === "visual").length,
        phys: bs.filter(b => b.format === "physical").length,
        virt: bs.filter(b => b.format === "virtual").length,
        aud: bs.filter(b => b.format === "audiobook").length,
      }};
    }});

    const W = 960, H = 270, padL = 50, padR = 16, padT = 26, padB = 34;
    const pW = W - padL - padR, pH = H - padT - padB;
    const step = pW / rows.length, barW = Math.min(48, step * 0.56);

    if (cadenceMode === "third") {{
      leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-2)"></span>Physical</span><span class="leg-item"><span class="sw" style="background:var(--accent)"></span>Virtual / Digital</span><span class="leg-item"><span class="sw" style="background:var(--chart-4)"></span>Audiobook</span>`;
      const yMax = 120;
      let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
      [0, 30, 60, 90, 120].forEach(val => {{
        const y = padT + pH - (val / yMax) * pH;
        svg += `<line class="${{val === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" />`;
        svg += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{val}}</text>`;
      }});
      rows.forEach((r, i) => {{
        const cx = padL + i * step + step / 2, x = cx - barW / 2;
        const hPhys = (r.phys / yMax) * pH, hVirt = (r.virt / yMax) * pH, hAud = (r.aud / yMax) * pH;
        const yPhys = padT + pH - hPhys, yVirt = yPhys - hVirt, yAud = yVirt - hAud;
        svg += `<g class="bar-hit" data-yr="${{r.year}}">`;
        if (r.phys) svg += `<rect x="${{x}}" y="${{yPhys}}" width="${{barW}}" height="${{hPhys}}" rx="2" fill="var(--chart-2)" />`;
        if (r.virt) svg += `<rect x="${{x}}" y="${{yVirt}}" width="${{barW}}" height="${{hVirt}}" rx="2" fill="var(--accent)" />`;
        if (r.aud) svg += `<rect x="${{x}}" y="${{yAud}}" width="${{barW}}" height="${{Math.max(2, hAud)}}" rx="2" fill="var(--chart-4)" />`;
        svg += `<text class="val-label" x="${{cx}}" y="${{yAud - 6}}" text-anchor="middle">${{r.books}}</text>`;
        svg += `<text x="${{cx}}" y="${{H - 10}}" text-anchor="middle">${{r.label}}</text></g>`;
      }});
      svg += `</svg>`;
      stage.innerHTML = svg;
      note.textContent = "Click any year column to inspect that year in detail. Virtual share rose from 12.1% in 2025 to 55.8% in 2026.";
    }} else {{
      const isP = cadenceMode === "pages";
      leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-2)"></span>Prose &amp; text</span><span class="leg-item"><span class="sw" style="background:var(--chart-4)"></span>Visual (manga, graphic novels, artbooks)</span>`;
      const maxRaw = Math.max(...rows.map(r => isP ? r.pages : r.books));
      const yMax = isP ? Math.ceil(maxRaw / 10000) * 10000 : Math.ceil(maxRaw / 20) * 20;
      let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
      for (let i = 0; i <= 4; i++) {{
        const val = Math.round(yMax * i / 4);
        const y = padT + pH - (val / yMax) * pH;
        svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" />`;
        svg += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{isP ? (val ? (val / 1000) + "k" : "0") : val}}</text>`;
      }}
      rows.forEach((r, i) => {{
        const cx = padL + i * step + step / 2, x = cx - barW / 2;
        const a = isP ? r.proseP : r.proseB, b = isP ? r.visP : r.visB, tot = isP ? r.pages : r.books;
        const hA = (a / yMax) * pH, hB = (b / yMax) * pH;
        const yA = padT + pH - hA, yB = yA - hB;
        svg += `<g class="bar-hit" data-yr="${{r.year}}">`;
        if (a) svg += `<rect class="primary-seg" x="${{x}}" y="${{yA}}" width="${{barW}}" height="${{Math.max(2, hA)}}" rx="2" fill="var(--chart-2)" />`;
        if (b) svg += `<rect x="${{x}}" y="${{yB}}" width="${{barW}}" height="${{Math.max(2, hB)}}" rx="2" fill="var(--chart-4)" />`;
        svg += `<text class="val-label" x="${{cx}}" y="${{yB - 6}}" text-anchor="middle">${{isP ? (tot / 1000).toFixed(1) + "k" : tot}}</text>`;
        svg += `<text x="${{cx}}" y="${{H - 10}}" text-anchor="middle">${{r.label}}</text></g>`;
      }});
      svg += `</svg>`;
      stage.innerHTML = svg;
      note.textContent = "2017 had no recorded finish dates and is omitted rather than interpolated. Click any year bar to switch periods.";
    }}

    stage.querySelectorAll(".bar-hit").forEach(g => {{
      const yr = Number(g.dataset.yr);
      const r = rows.find(x => x.year === yr);
      g.addEventListener("mouseenter", e => {{
        showTip(e, `<strong>${{yr}}</strong><br>${{r.books}} books &middot; ${{fmt(r.pages)}}p<br>Phys ${{r.phys}} &middot; Virt ${{r.virt}} &middot; Aud ${{r.aud}}`);
      }});
      g.addEventListener("mousemove", moveTip);
      g.addEventListener("mouseleave", hideTip);
      g.addEventListener("click", () => selectPeriod(String(yr)));
    }});
    return;
  }}

  // Single Year view
  document.getElementById("cadenceHeading").textContent = `Monthly cadence in ${{v.yr}}`;
  const mNames = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const mRows = mNames.map((label, idx) => {{
    const bs = v.books.filter(b => b.month === idx + 1);
    return {{
      month: idx + 1, label, books: bs, count: bs.length,
      pages: bs.reduce((a, b) => a + b.pages, 0),
      proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0),
      visP: bs.filter(b => b.broad_medium === "visual").reduce((a, b) => a + b.pages, 0),
      proseB: bs.filter(b => b.broad_medium === "prose").length,
      visB: bs.filter(b => b.broad_medium === "visual").length,
    }};
  }});
  const activeMo = mRows.filter(m => m.count > 0).length;
  const peakM = mRows.reduce((a, b) => b.pages > a.pages ? b : a, mRows[0]);
  document.getElementById("cadenceLead").textContent = `Active in ${{activeMo}} of 12 months. Peak month: ${{peakM.label}} (${{peakM.count}} book${{peakM.count===1?"":"s"}}, ${{fmt(peakM.pages)}} pages).`;

  if (cadenceMode === "third") {{
    // Reading Ribbon Gantt for single year
    leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-2)"></span>Added &rarr; Read span (prose)</span><span class="leg-item"><span class="sw" style="background:var(--chart-4)"></span>Visual</span><span class="leg-item"><span class="sw" style="background:var(--accent)"></span>Multi-year TBR finish</span>`;
    const list = v.books.slice(0, 60);
    const W = 960, rowH = 18, padL = 200, padR = 24, padT = 26, padB = 18;
    const H = padT + list.length * rowH + padB;
    const pW = W - padL - padR;
    const t0 = new Date(`${{v.yr}}-01-01T00:00:00`).getTime();
    const t1 = new Date(`${{v.yr}}-12-31T00:00:00`).getTime();
    const xOf = iso => padL + Math.max(0, Math.min(1, (new Date(iso + "T00:00:00").getTime() - t0) / (t1 - t0))) * pW;

    let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
    mNames.forEach((ml, i) => {{
      const x = xOf(`${{v.yr}}-${{String(i+1).padStart(2,"0")}}-01`);
      svg += `<line class="grid" x1="${{x}}" y1="${{padT - 6}}" x2="${{x}}" y2="${{H - padB}}" />`;
      svg += `<text x="${{x + 4}}" y="15">${{ml}}</text>`;
    }});
    list.forEach((b, i) => {{
      const y = padT + i * rowH;
      const xE = xOf(b.date_read);
      const isTbr = !b.added_same_year && b.date_added;
      const xS = isTbr ? xE : (b.date_added ? xOf(b.date_added) : xE);
      const w = Math.max(5, xE - xS);
      const lbl = b.short_title.length > 26 ? b.short_title.slice(0, 25) + "…" : b.short_title;
      svg += `<g class="rib-hit" data-id="${{b.id}}" style="cursor:pointer;">`;
      svg += `<text x="${{padL - 10}}" y="${{y + 12}}" text-anchor="end">${{esc(lbl)}}</text>`;
      if (isTbr) {{
        svg += `<line x1="${{padL}}" y1="${{y + 8.5}}" x2="${{xE}}" y2="${{y + 8.5}}" stroke="var(--hairline-strong)" stroke-dasharray="2,3" />`;
        svg += `<circle cx="${{xE}}" cy="${{y + 8.5}}" r="4" fill="var(--accent)" />`;
        if (b.days_since_added != null) svg += `<text x="${{xE + 8}}" y="${{y + 12}}" fill="var(--accent)">+${{b.days_since_added}}d</text>`;
      }} else {{
        svg += `<rect x="${{xS}}" y="${{y + 4.5}}" width="${{w}}" height="7" rx="2" fill="${{b.broad_medium === "visual" ? "var(--chart-4)" : "var(--chart-2)"}}" />`;
        svg += `<circle cx="${{xE}}" cy="${{y + 8}}" r="2.6" fill="var(--ink)" />`;
      }}
      svg += `</g>`;
    }});
    svg += `</svg>`;
    stage.innerHTML = svg;
    note.textContent = v.books.length > 60
      ? `Showing first 60 of ${{v.books.length}} books in ${{v.yr}} chronologically. Click any row to open its bibliographic dossier.`
      : "Each span shows date_added to date_read inside the selected year; accent markers indicate multi-year TBR completions. Click any row for dossier.";
    stage.querySelectorAll(".rib-hit").forEach(g => {{
      const b = BOOK_BY_ID[Number(g.dataset.id)];
      g.addEventListener("mouseenter", e => showTip(e, `<strong>${{esc(b.short_title)}}</strong><br>${{b.date_added || "—"}} &rarr; ${{b.date_read}}${{b.days_since_added != null ? ` (${{b.days_since_added}}d)` : ""}}<br>${{fmt(b.pages)}}p · ${{b.format}}`));
      g.addEventListener("mousemove", moveTip);
      g.addEventListener("mouseleave", hideTip);
      g.addEventListener("click", () => openDossier(b.id, g));
    }});
    return;
  }}

  const isP = cadenceMode === "pages";
  leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-2)"></span>Prose &amp; text</span><span class="leg-item"><span class="sw" style="background:var(--chart-4)"></span>Visual</span>`;
  const W = 960, H = 260, padL = 50, padR = 16, padT = 26, padB = 34;
  const pW = W - padL - padR, pH = H - padT - padB;
  const maxRaw = Math.max(1, ...mRows.map(m => isP ? m.pages : m.count));
  const yMax = isP ? Math.ceil(maxRaw / 500) * 500 : Math.max(4, Math.ceil(maxRaw / 2) * 2);
  const step = pW / 12, barW = Math.min(40, step * 0.54);

  let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
  for (let i = 0; i <= 4; i++) {{
    const val = Math.round(yMax * i / 4);
    const y = padT + pH - (val / yMax) * pH;
    svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" />`;
    svg += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{isP ? fmt(val) : val}}</text>`;
  }}
  mRows.forEach((m, i) => {{
    const cx = padL + i * step + step / 2, x = cx - barW / 2;
    const a = isP ? m.proseP : m.proseB, b = isP ? m.visP : m.visB, tot = isP ? m.pages : m.count;
    const hA = (a / yMax) * pH, hB = (b / yMax) * pH;
    const yA = padT + pH - hA, yB = yA - hB;
    svg += `<g class="bar-hit" data-m="${{m.month}}">`;
    if (a) svg += `<rect class="primary-seg" x="${{x}}" y="${{yA}}" width="${{barW}}" height="${{Math.max(2, hA)}}" rx="2" fill="var(--chart-2)" />`;
    if (b) svg += `<rect x="${{x}}" y="${{yB}}" width="${{barW}}" height="${{Math.max(2, hB)}}" rx="2" fill="var(--chart-4)" />`;
    if (tot > 0) svg += `<text class="val-label" x="${{cx}}" y="${{yB - 6}}" text-anchor="middle">${{isP ? fmt(tot) : tot}}</text>`;
    svg += `<text x="${{cx}}" y="${{H - 10}}" text-anchor="middle">${{m.label}}</text></g>`;
  }});
  svg += `</svg>`;
  stage.innerHTML = svg;
  note.textContent = "Hover any month for titles; click a bar to inspect its first finished book.";
  stage.querySelectorAll(".bar-hit").forEach(g => {{
    const m = mRows.find(x => x.month === Number(g.dataset.m));
    if (!m.count) return;
    g.addEventListener("mouseenter", e => {{
      const list = m.books.slice(0, 5).map(b => b.short_title).join("<br>");
      showTip(e, `<strong>${{m.label}} ${{v.yr}}</strong> · ${{m.count}}b · ${{fmt(m.pages)}}p<br>${{list}}${{m.count > 5 ? `<br>+${{m.count - 5}} more` : ""}}`);
    }});
    g.addEventListener("mousemove", moveTip);
    g.addEventListener("mouseleave", hideTip);
    g.addEventListener("click", () => openDossier(m.books[0].id, g));
  }});
}}

function renderChronoscope(v) {{
  const dated = v.books.filter(b => b.original_publish_year != null);
  const undatedN = v.books.length - dated.length;
  const stage = document.getElementById("chronoChart");
  const leg = document.getElementById("chronoLegend");
  const note = document.getElementById("chronoNote");

  leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-1)"></span>Prose &amp; text</span><span class="leg-item"><span class="sw" style="background:var(--chart-4)"></span>Visual</span><span class="leg-item"><span class="sw" style="background:var(--accent)"></span>Click any point for dossier</span>`;

  if (!dated.length) {{
    stage.innerHTML = `<p class="chart-note">No publication years recorded for this period.</p>`;
    note.textContent = "";
    return;
  }}
  const oldest = dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b);
  const newest = dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b);
  const span = newest.original_publish_year - oldest.original_publish_year;
  document.getElementById("chronoHeading").textContent = `${{fmt(span)}} years of publication`;
  document.getElementById("chronoLead").textContent = `From ${{oldest.short_title}} (${{fmtYr(oldest.original_publish_year)}}) to ${{newest.short_title}} (${{fmtYr(newest.original_publish_year)}}), plotted against page length.`;

  const W = 960, H = 290, padL = 52, padR = 24, padT = 24, padB = 36;
  const pW = W - padL - padR, pH = H - padT - padB;
  const minY = oldest.original_publish_year;
  const knots = minY < -600
    ? [[-2100, 0], [-500, 0.14], [500, 0.24], [1500, 0.36], [1800, 0.50], [1900, 0.65], [2000, 0.85], [2026, 1]]
    : (minY < 1400
      ? [[-500, 0], [1400, 0.12], [1600, 0.24], [1800, 0.38], [1900, 0.56], [2000, 0.80], [2026, 1]]
      : [[Math.min(1800, minY - 20), 0], [1900, 0.28], [1960, 0.52], [2000, 0.78], [2026, 1]]);

  const xY = yr => {{
    for (let i = 0; i < knots.length - 1; i++) {{
      const [y0, p0] = knots[i], [y1, p1] = knots[i + 1];
      if (yr <= y1) return padL + (p0 + Math.max(0, Math.min(1, (yr - y0) / (y1 - y0))) * (p1 - p0)) * pW;
    }}
    return padL + pW;
  }};
  const maxPages = Math.max(600, Math.ceil(Math.max(...dated.map(b => b.pages)) / 250) * 250);
  const yP = p => padT + pH - (p / maxPages) * pH;

  let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
  const ticks = minY < -600
    ? [[-2000, "2000 BCE"], [-400, "400 BCE"], [1500, "1500"], [1800, "1800"], [1900, "1900"], [2000, "2000"], [2025, "2025"]]
    : (minY < 1400
      ? [[-423, "423 BCE"], [1485, "1485"], [1700, "1700"], [1850, "1850"], [1950, "1950"], [2000, "2000"], [2025, "2025"]]
      : [[1850, "1850"], [1900, "1900"], [1960, "1960"], [2000, "2000"], [2025, "2025"]]);
  ticks.forEach(([yr, lbl]) => {{
    const x = xY(yr);
    svg += `<text x="${{x}}" y="${{H - 10}}" text-anchor="middle">${{lbl}}</text>`;
  }});
  for (let i = 0; i <= 4; i++) {{
    const val = Math.round(maxPages * i / 4);
    const y = yP(val);
    svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" />`;
    svg += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{fmt(val)}}p</text>`;
  }}

  const longest = dated.reduce((a, b) => a.pages > b.pages ? a : b);
  const r = v.isAll ? 4.2 : 5.4;
  dated.forEach(b => {{
    const cx = xY(b.original_publish_year), cy = yP(b.pages);
    const isKey = b.id === oldest.id || b.id === longest.id;
    const fill = b.broad_medium === "visual" ? "var(--chart-4)" : "var(--chart-1)";
    svg += `<circle class="c-dot" data-id="${{b.id}}" cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="${{isKey ? r + 1.5 : r}}" fill="${{isKey ? "var(--accent)" : fill}}" fill-opacity="${{v.isAll ? 0.72 : 0.88}}" stroke="var(--bg)" stroke-width="1.2" style="cursor:pointer;" />`;
  }});

  // Clean non-overlapping callouts strictly for oldest & longest
  const ox = xY(oldest.original_publish_year), oy = yP(oldest.pages);
  const oLabelY = Math.max(padT + 12, oy - 28);
  svg += `<line x1="${{ox.toFixed(1)}}" y1="${{(oy - 7).toFixed(1)}}" x2="${{ox.toFixed(1)}}" y2="${{(oLabelY + 4).toFixed(1)}}" stroke="var(--hairline-strong)" stroke-width="1" />`;
  svg += `<text class="val-label" x="${{ox.toFixed(1)}}" y="${{oLabelY.toFixed(1)}}">${{esc(oldest.short_title)}} (${{fmtYr(oldest.original_publish_year)}})</text>`;
  if (longest.id !== oldest.id) {{
    const lx = xY(longest.original_publish_year), ly = yP(longest.pages);
    const anchor = lx > W * 0.68 ? "end" : "start";
    const dx = anchor === "end" ? -10 : 10;
    svg += `<text class="val-label" x="${{(lx + dx).toFixed(1)}}" y="${{(ly + 4).toFixed(1)}}" text-anchor="${{anchor}}">${{esc(longest.short_title)}} · ${{fmt(longest.pages)}}p</text>`;
  }}
  svg += `</svg>`;
  stage.innerHTML = svg;
  note.textContent = undatedN
    ? `Plotted: ${{dated.length}} volumes. Omitted (${{undatedN}} without original_publish_year in vault frontmatter).`
    : `All ${{dated.length}} volumes plotted.`;

  stage.querySelectorAll(".c-dot").forEach(el => {{
    const b = BOOK_BY_ID[Number(el.dataset.id)];
    el.addEventListener("mouseenter", e => {{
      el.setAttribute("fill", "var(--accent)");
      showTip(e, `<strong>${{esc(b.short_title)}}</strong><br>${{esc(b.authors.join(", "))}}<br>${{fmtYr(b.original_publish_year)}} · ${{fmt(b.pages)}}p · ${{b.date_read}}`);
    }});
    el.addEventListener("mousemove", moveTip);
    el.addEventListener("mouseleave", () => {{
      const isKey = b.id === oldest.id || b.id === longest.id;
      el.setAttribute("fill", isKey ? "var(--accent)" : (b.broad_medium === "visual" ? "var(--chart-4)" : "var(--chart-1)"));
      hideTip();
    }});
    el.addEventListener("click", () => openDossier(b.id, el));
  }});
}}

function renderAtlas(v) {{
  if (!v.countries.length) {{
    document.getElementById("atlasMap").innerHTML = `<p class="chart-note">No author countries recorded for this period.</p>`;
    document.getElementById("countryList").innerHTML = "";
    document.getElementById("countryDetail").innerHTML = "";
    return;
  }}
  if (!selectedCountry || !v.countries.some(c => c.country === selectedCountry)) {{
    selectedCountry = v.countries[0].country;
  }}
  const continents = new Set(v.countries.map(c => c.geo.continent)).size;
  document.getElementById("atlasHeading").textContent = `${{v.countries.length}} countries across ${{continents}} continent${{continents === 1 ? "" : "s"}}`;
  const unattributed = v.books.filter(b => !b.countries.length).length;
  document.getElementById("atlasLead").textContent = unattributed
    ? `Books mapped by author nationality (co-authored works counted once per country). ${{unattributed}} volume${{unattributed === 1 ? "" : "s"}} lack country metadata in the vault.`
    : "Books mapped by author nationality (co-authored works counted once per country). Select any marker or row to inspect its titles.";

  const W = 760, H = 360, latMin = -56, latMax = 82;
  const proj = (lon, lat) => [(lon + 180) / 360 * W, (latMax - lat) / (latMax - latMin) * H];
  const maxC = v.countries[0].count;
  const tone = cnt => {{
    const ratio = cnt / maxC;
    if (ratio >= 0.66) return "var(--chart-1)";
    if (ratio >= 0.35) return "var(--chart-2)";
    if (ratio >= 0.16) return "var(--chart-3)";
    return "var(--chart-4)";
  }};

  let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
  DATA.world_paths.forEach(d => {{
    svg += `<path d="${{d}}" fill="var(--surface-2)" stroke="var(--hairline-strong)" stroke-width="0.6" />`;
  }});
  v.countries.forEach(c => {{
    const [x, y] = proj(c.geo.lon, c.geo.lat);
    const r = Math.min(18, 4.5 + Math.sqrt(c.count) * (v.isAll ? 2.1 : 3.2));
    const isSel = c.country === selectedCountry;
    svg += `<g class="map-hit" data-country="${{esc(c.country)}}" style="cursor:pointer;">`;
    if (isSel) svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{(r + 4.5).toFixed(1)}}" fill="none" stroke="var(--accent)" stroke-width="1.6" />`;
    svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{r.toFixed(1)}}" fill="${{isSel ? "var(--accent)" : tone(c.count)}}" stroke="var(--bg)" stroke-width="1.2" />`;
    if (r >= 8.5) svg += `<text x="${{x.toFixed(1)}}" y="${{(y + 3.4).toFixed(1)}}" text-anchor="middle" fill="var(--surface)" style="font-size:9px;font-weight:500;">${{c.count}}</text>`;
    svg += `</g>`;
  }});
  svg += `</svg>`;
  document.getElementById("atlasMap").innerHTML = svg;

  document.getElementById("countryList").innerHTML = v.countries.map(c => `
    <button class="country-row" type="button" data-country="${{esc(c.country)}}" data-active="${{c.country === selectedCountry}}">
      <span>${{esc(c.country)}}</span>
      <span class="numeric">${{c.count}}b &middot; ${{fmt(c.pages)}}p</span>
    </button>
  `).join("");

  const cur = v.countries.find(c => c.country === selectedCountry) || v.countries[0];
  document.getElementById("countryDetail").innerHTML = `
    <div>
      <div class="eyebrow">${{esc(cur.geo.continent)}} &middot; Selected origin</div>
      <h3 style="margin-top:4px;">${{esc(cur.country)}} &mdash; ${{cur.count}} book${{cur.count === 1 ? "" : "s"}}, ${{fmt(cur.pages)}} pages</h3>
      <div style="font-size:13px;color:var(--ink-secondary);margin-top:3px;">${{esc(cur.authorList.slice(0, 8).join(", "))}}${{cur.authorList.length > 8 ? ` + ${{cur.authorList.length - 8}} more` : ""}}</div>
    </div>
    <div class="country-thumbs">
      ${{cur.books.slice(0, 7).map(b => `<button type="button" data-book-id="${{b.id}}" title="${{esc(b.short_title)}}"><img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" /></button>`).join("")}}
    </div>
  `;

  document.querySelectorAll(".map-hit, .country-row").forEach(el => {{
    const cn = el.dataset.country;
    const cObj = v.countries.find(x => x.country === cn);
    el.addEventListener("click", () => {{ selectedCountry = cn; renderAtlas(v); }});
    if (el.classList.contains("map-hit")) {{
      el.addEventListener("mouseenter", e => showTip(e, `<strong>${{esc(cObj.country)}}</strong><br>${{cObj.count}} book${{cObj.count===1?"":"s"}} · ${{cObj.authorList.length}} author${{cObj.authorList.length===1?"":"s"}} · ${{fmt(cObj.pages)}}p`));
      el.addEventListener("mousemove", moveTip);
      el.addEventListener("mouseleave", hideTip);
    }}
  }});
  document.querySelectorAll("#countryDetail button[data-book-id]").forEach(btn => {{
    btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
  }});
}}

function renderTaxonomy(v) {{
  // Top shelves
  const maxS = v.shelves.length ? v.shelves[0].count : 1;
  document.getElementById("shelfRank").innerHTML = v.shelves.slice(0, 10).map(s => `
    <button class="rank-row" type="button" data-shelf="${{esc(s.shelf)}}">
      <span class="rank-name">${{esc(s.shelf)}}</span>
      <span class="rank-track"><span class="rank-fill" style="width:${{(100 * s.count / maxS).toFixed(1)}}%"></span></span>
      <span class="rank-val">${{s.count}}</span>
    </button>
  `).join("") || `<p class="chart-note">No shelves tagged in this period.</p>`;
  document.querySelectorAll("#shelfRank .rank-row").forEach(btn => {{
    btn.addEventListener("click", () => filterShelfByTag(btn.dataset.shelf));
  }});

  // Languages, Formats, Media splits
  const n = Math.max(1, v.books.length);
  const en = v.books.filter(b => b.language === "English").length;
  const es = v.books.filter(b => b.language === "Spanish").length;
  const otherL = v.books.length - en - es;
  const phys = v.books.filter(b => b.format === "physical").length;
  const virt = v.books.filter(b => b.format === "virtual").length;
  const aud = v.books.filter(b => b.format === "audiobook").length;
  const prose = v.books.filter(b => b.broad_medium === "prose").length;
  const vis = v.books.length - prose;

  document.getElementById("langFormatBlock").innerHTML = `
    <div class="eyebrow">Languages</div>
    <div class="dist-bar">
      <span style="width:${{(100*en/n).toFixed(1)}}%;background:var(--chart-1);"></span>
      <span style="width:${{(100*es/n).toFixed(1)}}%;background:var(--chart-3);"></span>
      ${{otherL ? `<span style="width:${{(100*otherL/n).toFixed(1)}}%;background:var(--chart-4);"></span>` : ""}}
    </div>
    <div class="dist-meta"><span>English ${{en}} (${{Math.round(100*en/n)}}%)</span><span>Spanish ${{es}} (${{Math.round(100*es/n)}}%)${{otherL ? ` · Other ${{otherL}}` : ""}}</span></div>

    <div class="eyebrow" style="margin-top:20px;">Formats</div>
    <div class="dist-bar">
      <span style="width:${{(100*phys/n).toFixed(1)}}%;background:var(--chart-2);"></span>
      <span style="width:${{(100*virt/n).toFixed(1)}}%;background:var(--accent);"></span>
      ${{aud ? `<span style="width:${{(100*aud/n).toFixed(1)}}%;background:var(--chart-4);"></span>` : ""}}
    </div>
    <div class="dist-meta"><span>Physical ${{phys}} (${{Math.round(100*phys/n)}}%)</span><span>Virtual ${{virt}} (${{Math.round(100*virt/n)}}%)${{aud ? ` · Audio ${{aud}}` : ""}}</span></div>

    <div class="eyebrow" style="margin-top:20px;">Medium</div>
    <div class="dist-bar">
      <span style="width:${{(100*prose/n).toFixed(1)}}%;background:var(--chart-1);"></span>
      <span style="width:${{(100*vis/n).toFixed(1)}}%;background:var(--chart-4);"></span>
    </div>
    <div class="dist-meta"><span>Prose &amp; text ${{prose}} (${{Math.round(100*prose/n)}}%)</span><span>Visual ${{vis}} (${{Math.round(100*vis/n)}}%)</span></div>
  `;

  // Top Authors
  const newCount = v.authors.filter(a => a.isNew).length;
  document.getElementById("authorHeading").textContent = v.isAll
    ? `Most read authors (${{v.authors.length}} total)`
    : `Authors in ${{v.yr}} (${{newCount}} new · ${{v.authors.length - newCount}} returning)`;
  document.getElementById("authorRank").innerHTML = v.authors.slice(0, 8).map(a => `
    <button class="author-row" type="button" data-author="${{esc(a.name)}}">
      ${{a.meta.portrait_thumb
        ? `<img class="avatar" src="${{a.meta.portrait_thumb}}" alt="${{esc(a.name)}}" />`
        : `<span class="avatar-mono">${{initials(a.name)}}</span>`}}
      <span style="min-width:0;">
        <span style="display:block;font-size:13.5px;font-weight:500;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(a.name)}}${{!v.isAll ? `<span class="author-tag">${{a.isNew ? "new" : `#${{a.meta.all_time_count}} all-time`}}</span>` : ""}}</span>
        <span style="display:block;font-size:12px;color:var(--ink-muted);">${{esc(a.meta.country || "Origin unrecorded")}}</span>
      </span>
      <span class="numeric" style="font-size:12px;color:var(--ink-muted);">${{a.count}}b · ${{fmt(a.pages)}}p</span>
    </button>
  `).join("");
  document.querySelectorAll("#authorRank .author-row").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const name = btn.dataset.author;
      const aObj = v.authors.find(x => x.name === name);
      if (aObj && aObj.books.length === 1) openDossier(aObj.books[0].id, btn);
      else {{
        document.getElementById("shelfSearch").value = name;
        renderShelf(v);
        document.getElementById("sec-shelf").scrollIntoView({{ behavior: canAnimate() ? "smooth" : "instant" }});
      }}
    }});
  }});

  // Translators
  const transBlock = document.getElementById("translatorBlock");
  if (v.translators.length) {{
    transBlock.innerHTML = `
      <div class="eyebrow">Translators (${{v.translators.length}} recorded)</div>
      <div class="translator-grid">
        ${{v.translators.slice(0, 8).map(t => `
          <button class="trans-row" type="button" data-book-id="${{t.books[0].id}}">
            <div class="trans-name">${{esc(t.name)}}</div>
            <div class="trans-sub">${{esc(t.books[0].short_title)}}${{t.books.length > 1 ? ` +${{t.books.length - 1}}` : ""}} · ${{fmt(t.pages)}}p</div>
          </button>
        `).join("")}}
      </div>
    `;
    transBlock.querySelectorAll(".trans-row").forEach(btn => {{
      btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
    }});
  }} else {{
    transBlock.innerHTML = `<div class="eyebrow">Translators</div><p class="chart-note">No translator credits recorded in this period.</p>`;
  }}
}}

function renderLandmarks(v) {{
  if (!v.books.length) return;
  const longest = v.books.reduce((a, b) => b.pages > a.pages ? b : a);
  const shortest = v.books.filter(b => b.pages > 0).reduce((a, b) => b.pages < a.pages ? b : a, v.books[0]);
  const dated = v.books.filter(b => b.original_publish_year != null);
  const oldest = dated.length ? dated.reduce((a, b) => b.original_publish_year < a.original_publish_year ? b : a) : null;
  const waited = v.books.filter(b => b.days_since_added != null && b.days_since_added > 0);
  const longestWait = waited.length ? waited.reduce((a, b) => b.days_since_added > a.days_since_added ? b : a) : null;

  const items = [
    {{ k: "Longest volume", val: `${{fmt(longest.pages)}} pages`, sub: `${{longest.short_title}} — ${{longest.authors.join(", ")}}`, id: longest.id }},
    {{ k: "Shortest volume", val: `${{fmt(shortest.pages)}} pages`, sub: `${{shortest.short_title}} — ${{shortest.authors.join(", ")}}`, id: shortest.id }},
    oldest
      ? {{ k: "Oldest work", val: fmtYr(oldest.original_publish_year), sub: `${{oldest.short_title}} — ${{oldest.authors.join(", ")}}`, id: oldest.id }}
      : {{ k: "Average length", val: `${{Math.round(v.pages / v.books.length)}} pages`, sub: `Across ${{v.books.length}} finished volumes`, id: longest.id }},
    longestWait
      ? {{ k: "Longest shelf wait", val: `${{fmt(longestWait.days_since_added)}} days`, sub: `${{longestWait.short_title}} (${{longestWait.date_added}} → ${{longestWait.date_read}})`, id: longestWait.id }}
      : {{ k: "Average rating", val: v.avgRating ? `${{v.avgRating}} / 5` : "Unrated", sub: `${{v.rated.length}} of ${{v.books.length}} rated`, id: longest.id }},
  ];

  document.getElementById("landmarksStrip").innerHTML = items.map(it => `
    <button class="landmark" type="button" data-book-id="${{it.id}}">
      <span class="eyebrow">${{esc(it.k)}}</span>
      <span class="landmark-val">${{esc(it.val)}}</span>
      <span class="landmark-sub">${{esc(it.sub)}}</span>
    </button>
  `).join("");
  document.querySelectorAll("#landmarksStrip .landmark").forEach(btn => {{
    btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
  }});
}}

function renderQuotes(v) {{
  const el = document.getElementById("quoteSalon");
  if (!v.highlights.length) {{
    el.innerHTML = `
      <div>
        <div class="eyebrow">Archive note</div>
        <p class="lead" style="margin-top:8px;">No matched Kindle highlights were found for ${{v.isAll ? "this collection" : v.yr}}. Switch to 2020, 2021, 2022, 2026, or All time to browse your ${{DATA.highlights.length}} matched vault highlights.</p>
      </div>
    `;
    return;
  }}
  const idx = ((quoteIdx % v.highlights.length) + v.highlights.length) % v.highlights.length;
  const h = v.highlights[idx];
  el.innerHTML = `
    <div>
      <div class="eyebrow">${{esc(h.book)}} &middot; ${{h.date_read}}${{h.location ? ` &middot; Loc. ${{h.location}}` : ""}}</div>
      <blockquote>${{esc(h.text)}}</blockquote>
      <div class="quote-attr">
        <button class="btn-quiet pressable" type="button" data-book-id="${{h.book_id}}" style="padding:4px 10px;margin-right:10px;">Open dossier</button>
        ${{esc(h.author)}}
      </div>
    </div>
    <div class="quote-controls">
      <button class="btn-quiet pressable" type="button" id="qPrev" aria-label="Previous quotation">&larr;</button>
      <span class="numeric" style="font-size:12px;color:var(--ink-muted);min-width:62px;text-align:center;">${{String(idx + 1).padStart(2, "0")}} / ${{String(v.highlights.length).padStart(2, "0")}}</span>
      <button class="btn-quiet pressable" type="button" id="qNext" aria-label="Next quotation">&rarr;</button>
    </div>
  `;
  el.querySelector("#qPrev").addEventListener("click", () => {{ quoteIdx--; renderQuotes(v); }});
  el.querySelector("#qNext").addEventListener("click", () => {{ quoteIdx++; renderQuotes(v); }});
  el.querySelector("button[data-book-id]").addEventListener("click", e => openDossier(h.book_id, e.currentTarget));
}}

function renderShelf(v) {{
  const q = document.getElementById("shelfSearch").value.trim().toLowerCase();
  const med = document.getElementById("filterMedium").value;
  const lang = document.getElementById("filterLang").value;
  const fmtF = document.getElementById("filterFormat").value;
  const sort = document.getElementById("shelfSort").value;

  let list = v.books.filter(b => {{
    if (med !== "all" && b.broad_medium !== med) return false;
    if (lang !== "all" && b.language !== lang) return false;
    if (fmtF !== "all" && b.format !== fmtF) return false;
    if (shelfTag && !b.shelves.includes(shelfTag)) return false;
    if (q) {{
      const hay = `${{b.title}} ${{b.authors.join(" ")}} ${{b.shelves.join(" ")}} ${{b.translators.join(" ")}} ${{b.publisher}}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});

  const sorters = {{
    "date-desc": (a, b) => b.date_read.localeCompare(a.date_read) || b.id - a.id,
    "date-asc": (a, b) => a.date_read.localeCompare(b.date_read) || a.id - b.id,
    "pages-desc": (a, b) => b.pages - a.pages,
    "year-asc": (a, b) => (a.original_publish_year ?? 9999) - (b.original_publish_year ?? 9999),
    "title-asc": (a, b) => a.short_title.localeCompare(b.short_title),
  }};
  list.sort(sorters[sort]);

  document.getElementById("activeTagWrap").innerHTML = shelfTag
    ? `<button class="tag-btn pressable" type="button" id="clearTagBtn" style="border-color:var(--accent);color:var(--accent);">${{esc(shelfTag)}} &times;</button>`
    : "";
  const clearBtn = document.getElementById("clearTagBtn");
  if (clearBtn) clearBtn.addEventListener("click", () => {{ shelfTag = ""; renderShelf(v); }});

  document.getElementById("shelfHeading").textContent = v.isAll ? "The complete archive" : `Books of ${{v.yr}}`;
  const totP = list.reduce((a, b) => a + b.pages, 0);
  document.getElementById("shelfCount").textContent = `${{list.length}} of ${{v.books.length}} · ${{fmt(totP)}}p`;

  const visible = list.slice(0, shelfLimit);
  document.getElementById("shelfGrid").innerHTML = visible.map(b => `
    <button class="book" type="button" data-book-id="${{b.id}}">
      <span class="cover">
        ${{b.cover
          ? `<img src="${{b.cover}}" alt="${{esc(b.short_title)}}" loading="lazy" />`
          : `<span style="width:100%;height:100%;background:var(--surface-2);border:1px solid var(--hairline);border-radius:var(--radius-sm);padding:10px;display:grid;align-content:end;font-size:12px;">${{esc(b.short_title)}}</span>`}}
      </span>
      <span class="book-title">${{esc(b.short_title)}}</span>
      <span class="book-author">${{esc(b.authors.join(", "))}}</span>
      <span class="book-date">${{b.date_read}} &middot; ${{fmt(b.pages)}}p</span>
    </button>
  `).join("");

  document.querySelectorAll("#shelfGrid .book").forEach(btn => {{
    btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn));
  }});

  const moreEl = document.getElementById("shelfMore");
  if (list.length > visible.length) {{
    moreEl.innerHTML = `<button class="btn-quiet pressable" type="button" id="loadMoreBtn">Show remaining ${{list.length - visible.length}} books</button>`;
    moreEl.querySelector("#loadMoreBtn").addEventListener("click", () => {{ shelfLimit = list.length; renderShelf(v); }});
  }} else {{
    moreEl.innerHTML = "";
  }}
}}

function filterShelfByTag(tag) {{
  shelfTag = tag;
  renderShelf(getPeriodView());
  document.getElementById("sec-shelf").scrollIntoView({{ behavior: canAnimate() ? "smooth" : "instant" }});
}}

function renderNightstand(v) {{
  const sec = document.getElementById("sec-nightstand");
  const show = (v.isAll || v.yr === LATEST_YEAR) && DATA.currently_reading.length > 0;
  sec.style.display = show ? "" : "none";
  if (!show) return;
  document.getElementById("nightstandGrid").innerHTML = DATA.currently_reading.map(c => `
    <div class="night-item">
      <img src="${{c.thumb}}" alt="${{esc(c.short_title)}}" />
      <div>
        <div class="eyebrow">Started ${{c.date_added}}</div>
        <h3 style="margin-top:4px;font-size:16.5px;">${{esc(c.short_title)}}</h3>
        <div style="font-size:13px;color:var(--ink-secondary);margin-top:2px;">${{esc(c.authors.join(", "))}}</div>
        <div class="numeric" style="font-size:11.5px;color:var(--ink-muted);margin-top:5px;">${{fmt(c.pages)}}p &middot; ${{esc(c.format)}}</div>
      </div>
    </div>
  `).join("");
}}

// Native Side Dossier Drawer
const dossier = document.getElementById("dossier");
let originatingTrigger = null;
function openDossier(bookId, trigger) {{
  const b = BOOK_BY_ID[bookId];
  if (!b) return;
  originatingTrigger = trigger || document.activeElement;
  const bookHighlights = DATA.highlights.filter(h => h.book_id === b.id);
  const stars = b.rating ? `${{"★".repeat(b.rating)}}${{"☆".repeat(5 - b.rating)}} (${{b.rating}}/5)` : "Unrated";
  const wait = b.days_since_added != null ? (b.days_since_added === 0 ? "Same day" : `${{fmt(b.days_since_added)}} days`) : "—";

  document.getElementById("dossierKicker").textContent = `Volume #${{String(b.id).padStart(3, "0")}} · ${{b.year}}`;
  document.getElementById("dossierContent").innerHTML = `
    <div class="dossier-head">
      <img src="${{b.cover}}" alt="${{esc(b.title)}}" />
      <div>
        <h2 id="dossierTitle" style="font-size:24px;line-height:1.18;">${{esc(b.title)}}</h2>
        <div style="margin-top:8px;font-size:14px;color:var(--ink-secondary);">${{esc(b.authors.join(", "))}}</div>
        ${{b.countries.length ? `<div class="eyebrow" style="margin-top:8px;">${{esc(b.countries.join(" · "))}}</div>` : ""}}
      </div>
    </div>
    <div class="meta-table">
      <div><div class="meta-k">Date read</div><div class="meta-v numeric">${{b.date_read}} (${{b.weekday.slice(0,3)}})</div></div>
      <div><div class="meta-k">Added &rarr; Read</div><div class="meta-v numeric">${{b.date_added || "—"}} &middot; ${{wait}}</div></div>
      <div><div class="meta-k">Length</div><div class="meta-v numeric">${{fmt(b.pages)}} pages</div></div>
      <div><div class="meta-k">Published</div><div class="meta-v numeric">${{fmtYr(b.original_publish_year)}}</div></div>
      <div><div class="meta-k">Format &amp; Language</div><div class="meta-v">${{esc(b.format)}} &middot; ${{esc(b.language)}}</div></div>
      <div><div class="meta-k">Rating</div><div class="meta-v">${{stars}}</div></div>
      <div><div class="meta-k">Publisher</div><div class="meta-v">${{esc(b.publisher || "Not recorded")}}</div></div>
      <div><div class="meta-k">Translator${{b.translators.length > 1 ? "s" : ""}}</div><div class="meta-v">${{esc(b.translators.join(", ") || "—")}}</div></div>
    </div>
    <div class="tag-list">
      ${{b.shelves.length ? b.shelves.map(s => `<button class="tag-btn pressable" type="button" data-tag="${{esc(s)}}">${{esc(s)}}</button>`).join("") : `<span class="eyebrow">No shelves tagged</span>`}}
    </div>
    ${{bookHighlights.length ? `
      <div style="padding-top:16px;border-top:1px solid var(--hairline);">
        <div class="eyebrow" style="margin-bottom:10px;">Your highlights from this book (${{bookHighlights.length}})</div>
        ${{bookHighlights.slice(0, 3).map(h => `<p style="font-family:var(--literary);font-size:15.5px;line-height:1.5;color:var(--ink-secondary);margin:0 0 12px;">“${{esc(h.text)}}”</p>`).join("")}}
      </div>
    ` : ""}}
  `;
  dossier.querySelectorAll(".tag-btn").forEach(btn => {{
    btn.addEventListener("click", () => {{ dossier.close(); filterShelfByTag(btn.dataset.tag); }});
  }});
  dossier.showModal();
  dossier.scrollTop = 0;
}}
dossier.addEventListener("close", () => {{ originatingTrigger?.focus?.({{ preventScroll: true }}); }});
dossier.addEventListener("click", e => {{
  if (e.target !== dossier) return;
  const r = dossier.getBoundingClientRect();
  if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dossier.close();
}});

// Minimalist Period Recap Dialog
const recapDialog = document.getElementById("recapDialog");
let recapIdx = 0;
let recapSlides = [];
function buildRecapSlides(v) {{
  const dated = v.books.filter(b => b.original_publish_year != null);
  const oldest = dated.length ? dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b) : null;
  const newest = dated.length ? dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b) : null;
  const longest = v.books.reduce((a, b) => b.pages > a.pages ? b : a, v.books[0]);
  const topAuth = v.authors[0];
  const topCountry = v.countries[0];
  const virtPct = Math.round(100 * v.books.filter(b => b.format === "virtual").length / Math.max(1, v.books.length));
  const titleLabel = v.isAll ? `${{FIRST_YEAR}}–${{LATEST_YEAR}} Archive` : `${{v.yr}} in Books`;

  const slides = [
    {{ k: titleLabel, h: `${{fmt(v.books.length)}} books, ${{fmt(v.pages)}} pages.`, p: `Across ${{v.authors.length}} authors and ${{v.countries.length}} countries. Average length: ${{Math.round(v.pages / Math.max(1, v.books.length))}} pages per book.` }},
    {{ k: "Chronoscope", h: oldest && newest ? `${{fmtYr(oldest.original_publish_year)}} to ${{fmtYr(newest.original_publish_year)}}.` : `${{v.books.length}} finished volumes.`, p: oldest && newest ? `From ${{oldest.short_title}} to ${{newest.short_title}}—a ${{fmt(newest.original_publish_year - oldest.original_publish_year)}}-year span of human writing.` : "" }},
    {{ k: "Heaviest Volume", h: `${{longest.short_title}}.`, p: `${{fmt(longest.pages)}} pages by ${{longest.authors.join(", ")}}, finished ${{longest.date_read}}.` }},
    {{ k: "Geography & Format", h: topCountry ? `${{topCountry.country}} led with ${{topCountry.count}} books.` : `${{virtPct}}% virtual reading.`, p: `${{v.books.filter(b => b.format === "physical").length}} physical · ${{v.books.filter(b => b.format === "virtual").length}} virtual (${{virtPct}}%) · ${{v.books.filter(b => b.format === "audiobook").length}} audiobook.` }},
    {{ k: "Most Read Voice", h: topAuth ? `${{topAuth.name}}.` : "Diverse authorship.", p: topAuth ? `${{topAuth.count}} volume${{topAuth.count===1?"":"s"}} (${{fmt(topAuth.pages)}} pages) in this period.` : "" }},
  ];
  if (v.highlights.length) {{
    const h = v.highlights[0];
    slides.push({{ k: `Highlight · ${{h.book}}`, h: `“${{h.text.slice(0, 175)}}${{h.text.length > 175 ? "…" : ""}}”`, p: `— ${{h.author}} (${{h.date_read}})`, literary: true }});
  }}
  return slides;
}}
function renderRecap() {{
  const prog = document.getElementById("recapProgress");
  prog.style.gridTemplateColumns = `repeat(${{recapSlides.length}}, 1fr)`;
  prog.innerHTML = recapSlides.map((_, i) => `<div class="recap-seg ${{i < recapIdx ? "done" : (i === recapIdx ? "active" : "")}}" data-i="${{i}}"></div>`).join("");
  prog.querySelectorAll(".recap-seg").forEach(s => s.addEventListener("click", () => {{ recapIdx = Number(s.dataset.i); renderRecap(); }}));
  const sl = recapSlides[recapIdx];
  document.getElementById("recapStage").innerHTML = `
    <div class="eyebrow">${{esc(sl.k)}}</div>
    <h2 id="recapTitle" style="margin-top:12px;${{sl.literary ? "font-family:var(--literary);font-size:clamp(22px,2.8vw,30px);line-height:1.4;" : "font-size:clamp(30px,4vw,46px);"}}">${{esc(sl.h)}}</h2>
    <p class="lead">${{esc(sl.p)}}</p>
  `;
  document.getElementById("recapCount").textContent = `${{String(recapIdx + 1).padStart(2, "0")}} / ${{String(recapSlides.length).padStart(2, "0")}}`;
  document.getElementById("recapPrev").disabled = recapIdx === 0;
  document.getElementById("recapNext").textContent = recapIdx === recapSlides.length - 1 ? "Done" : "Next →";
}}
document.getElementById("openRecap").addEventListener("click", () => {{
  recapSlides = buildRecapSlides(getPeriodView());
  recapIdx = 0;
  renderRecap();
  recapDialog.showModal();
}});
document.getElementById("recapPrev").addEventListener("click", () => {{ if (recapIdx > 0) {{ recapIdx--; renderRecap(); }} }});
document.getElementById("recapNext").addEventListener("click", () => {{
  if (recapIdx < recapSlides.length - 1) {{ recapIdx++; renderRecap(); }}
  else recapDialog.close();
}});

// Theme-matched PNG Summary Card Export (CORS-safe pre-embedded thumbs)
const posterDialog = document.getElementById("posterDialog");
async function drawPoster(v) {{
  const tm = DATA.theme_meta[currentTheme];
  const canvas = document.getElementById("posterCanvas");
  const ctx = canvas.getContext("2d");
  const W = 1080, H = 1350;
  ctx.fillStyle = tm.bg;
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = tm.hairline;
  ctx.lineWidth = 2;
  ctx.strokeRect(48, 48, W - 96, H - 96);

  ctx.fillStyle = tm.inkMuted;
  ctx.font = "500 20px Consolas, monospace";
  ctx.fillText(`READING ARCHIVE · ${{v.isAll ? FIRST_YEAR + "–" + LATEST_YEAR : v.yr}} · ${{tm.label.toUpperCase()}}`, 88, 118);

  ctx.fillStyle = tm.ink;
  ctx.font = "400 78px Georgia, serif";
  ctx.fillText(v.isAll ? "A decade of reading." : "Your year in books.", 84, 214);

  // Draw up to 4 pre-embedded cover thumbnails for this period
  const covers = v.books.filter(b => DATA.poster_uris[b.id]).sort((a, b) => b.pages - a.pages).slice(0, 4);
  const imgs = await Promise.all(covers.map(b => new Promise(res => {{
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = () => res(null);
    img.src = DATA.poster_uris[b.id];
  }})));
  const cw = 204, ch = 306, gap = 28, sx = 88, sy = 278;
  imgs.forEach((img, i) => {{
    if (!img) return;
    const x = sx + i * (cw + gap);
    ctx.drawImage(img, x, sy, cw, ch);
    ctx.strokeStyle = tm.hairline;
    ctx.strokeRect(x, sy, cw, ch);
  }});

  // Hairline KPI band
  ctx.strokeStyle = tm.hairline;
  ctx.beginPath(); ctx.moveTo(88, 650); ctx.lineTo(W - 88, 650); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(88, 860); ctx.lineTo(W - 88, 860); ctx.stroke();

  const kpis = [
    [fmt(v.books.length), "BOOKS"],
    [fmt(v.pages), "PAGES"],
    [fmt(v.authors.length), "AUTHORS"],
    [fmt(v.countries.length), "COUNTRIES"],
  ];
  kpis.forEach(([val, lbl], i) => {{
    const x = 88 + i * 228;
    if (i > 0) {{ ctx.beginPath(); ctx.moveTo(x - 20, 650); ctx.lineTo(x - 20, 860); ctx.stroke(); }}
    ctx.fillStyle = tm.ink;
    ctx.font = "400 62px Georgia, serif";
    ctx.fillText(val, x, 752);
    ctx.fillStyle = tm.inkMuted;
    ctx.font = "500 18px Consolas, monospace";
    ctx.fillText(lbl, x, 804);
  }});

  const longest = v.books.reduce((a, b) => b.pages > a.pages ? b : a, v.books[0]);
  const dated = v.books.filter(b => b.original_publish_year != null);
  const oldest = dated.length ? dated.reduce((a, b) => b.original_publish_year < a.original_publish_year ? b : a) : null;
  const rows = [
    ["LONGEST VOLUME", `${{longest.short_title}} (${{fmt(longest.pages)}} pages)`],
    ["OLDEST WORK", oldest ? `${{oldest.short_title}} (${{fmtYr(oldest.original_publish_year)}})` : "—"],
    ["TOP ORIGIN", v.countries[0] ? `${{v.countries[0].country}} (${{v.countries[0].count}} books)` : "—"],
    ["MOST READ VOICE", v.authors[0] ? `${{v.authors[0].name}} (${{v.authors[0].count}} books)` : "—"],
    ["LANGUAGES", `English ${{v.books.filter(b=>b.language==="English").length}} · Spanish ${{v.books.filter(b=>b.language==="Spanish").length}}`],
  ];
  let ry = 944;
  rows.forEach(([k, val]) => {{
    ctx.fillStyle = tm.accent;
    ctx.font = "500 17px Consolas, monospace";
    ctx.fillText(k, 88, ry);
    ctx.fillStyle = tm.ink;
    ctx.font = "400 24px Segoe UI, sans-serif";
    ctx.fillText(val.slice(0, 48), 320, ry);
    ry += 58;
  }});

  ctx.fillStyle = tm.inkMuted;
  ctx.font = "400 17px Consolas, monospace";
  ctx.fillText(`SAPIENTIA LIBRARY · AS OF ${{DATA.meta.as_of}}`, 88, 1266);
}}
document.getElementById("openPoster").addEventListener("click", async () => {{
  await drawPoster(getPeriodView());
  posterDialog.showModal();
}});
document.getElementById("downloadPoster").addEventListener("click", () => {{
  const a = document.createElement("a");
  a.download = `reading-wrapped-${{currentPeriod}}-${{currentTheme}}.png`;
  a.href = document.getElementById("posterCanvas").toDataURL("image/png");
  a.click();
}});

function selectPeriod(val) {{
  const inp = document.querySelector(`#periodGroup input[value="${{val}}"]`);
  if (inp) {{
    inp.checked = true;
    inp.dispatchEvent(new Event("change", {{ bubbles: true }}));
  }}
}}

function renderAll() {{
  const v = getPeriodView();
  renderHeroAndKPIs(v);
  renderBreakdown(v);
  renderCadence(v);
  renderChronoscope(v);
  renderAtlas(v);
  renderTaxonomy(v);
  renderLandmarks(v);
  renderQuotes(v);
  renderShelf(v);
  renderNightstand(v);
  document.getElementById("footerLeft").textContent = v.isAll
    ? `All time (${{FIRST_YEAR}}–${{LATEST_YEAR}}) · ${{v.books.length}} books · ${{fmt(v.pages)}} pages`
    : `${{v.yr}} · ${{v.books.length}} books · ${{fmt(v.pages)}} pages`;
  document.getElementById("liveStatus").textContent = v.isAll
    ? `Showing all-time reading archive: ${{v.books.length}} books.`
    : `Showing ${{v.yr}}: ${{v.books.length}} books.`;
}}

["shelfSearch", "filterMedium", "filterLang", "filterFormat", "shelfSort"].forEach(id => {{
  document.getElementById(id).addEventListener(id === "shelfSearch" ? "input" : "change", () => renderShelf(getPeriodView()));
}});

buildPeriodRadios();
initSegmentedControls();
renderAll();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build standalone multi-year Reading Wrapped HTML.")
    parser.add_argument("--data", required=True, type=Path, help="Path to wrapped_all_time.json")
    parser.add_argument("--out", required=True, type=Path, help="Output directory (same root as assets/)")
    args = parser.parse_args()
    data = json.loads(args.data.read_text(encoding="utf-8"))
    html = render_standalone_html(data, args.out.resolve())
    out_file = args.out.resolve() / "index.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Wrote {out_file} ({out_file.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
