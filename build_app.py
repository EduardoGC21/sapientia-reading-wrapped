"""
Builds the standalone Sapientia Reading Archive (Babel edition):
  <out>/index.html

Features:
- Continuous fixed slow-parallax Piranesi Babel etchings softly blended into warm limestone
- Strict 4-step Swiss Helvetica typography + warm limestone / oxblood palette
- Floating frosted-limestone bottom timeline scrubber dock + odometer KPI counters
- Title-first Narrative Reading Waves across every year (2016–2026) & All-Time evolution
- Real Natural Earth 110m vector cartography with live [3D Globe | 2D Choropleth] toggle
  and zero inner scrollbars on the standardized tabular country ledger
- Daily Reading Beads, Monotone Spline Volume Curve, Books / Year, & Format Crossover
  framed by architectural Act / Era backdrop bays
- Cover-anchored Exhibition Chronoscope with strictly 90-degree vertical callout stems
- Luminous Babel astronomical star-chart Thematic Constellation (draggable stars, curved co-occurrence arcs)
- Full Author Portrait Gallery (Returning Pillars vs. Discoveries) + live Archive Q&A
- 1080x1350 12-author Share Poster ([Limestone | Copperplate]) + 8-slide Play Wrapped story deck
- Tactile physical book covers with spine-crease lighting, 3-deg magnetic tilt, & sliding toggles
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from themes import BABEL_THEME, BABEL_TOKENS_CSS, GOOGLE_FONTS_LINK
from waves import READING_WAVES

REPO_ROOT = Path(__file__).resolve().parent
WORLD_110M_PATH = REPO_ROOT / "static" / "world_110m.json"


def build_poster_data_uris(out_root: Path, books: list[dict]) -> dict[int, str]:
    """Pre-embed compact base64 thumbnails for up to 12 diverse-author landmark books per year so 6x2 PNG posters work offline."""
    def pick_diverse(bs: list[dict], limit: int) -> list[int]:
        ranked = sorted(bs, key=lambda x: (-(x["rating"] or 0), -x["pages"], x["id"]))
        picks: list[int] = []
        seen_a: set[str] = set()
        for b in ranked:
            a0 = (b.get("authors") or [""])[0]
            if a0 and a0 in seen_a:
                continue
            if a0:
                seen_a.add(a0)
            picks.append(b["id"])
            if len(picks) == limit:
                return picks
        for b in ranked:
            if b["id"] not in picks:
                picks.append(b["id"])
                if len(picks) == limit:
                    break
        return picks

    chosen_ids: set[int] = set()
    by_year: dict[int, list[dict]] = {}
    for b in books:
        by_year.setdefault(b["year"], []).append(b)
    for bs in by_year.values():
        chosen_ids.update(pick_diverse(bs, 12))
    chosen_ids.update(pick_diverse(books, 18))

    out: dict[int, str] = {}
    for b in books:
        if b["id"] in chosen_ids and b.get("thumb"):
            p = out_root / b["thumb"]
            if p.exists():
                mime = "image/webp" if p.suffix.lower() == ".webp" else "image/jpeg"
                out[b["id"]] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return out


def _resolve_babel_plates(data: dict, out_root: Path) -> dict[str, dict[str, str]]:
    existing = data.get("babel_plates") or {}
    if existing:
        return existing
    defaults = [
        ("chasm", "assets/plates/plate-1-chasm.webp", "assets/plates/inline/plate-1-chasm.jpg"),
        ("stair_mirror", "assets/plates/plate-2-stair-mirror.webp", "assets/plates/inline/plate-2-stair-mirror.jpg"),
        ("horizon", "assets/plates/plate-3-horizon.webp", "assets/plates/inline/plate-3-horizon.jpg"),
        ("observatory", "assets/plates/plate-4-observatory.webp", "assets/plates/inline/plate-4-observatory.jpg"),
        ("bridges", "assets/plates/plate-5-bridges.webp", "assets/plates/inline/plate-5-bridges.jpg"),
        ("atrium", "assets/plates/plate-6-atrium.webp", "assets/plates/inline/plate-6-atrium.jpg"),
    ]
    found: dict[str, dict[str, str]] = {}
    for key, full_rel, inline_rel in defaults:
        if (out_root / full_rel).exists():
            found[key] = {"full": full_rel, "inline": inline_rel}
    return found


def render_standalone_html(data: dict, out_root: Path) -> str:
    world_110m = json.loads(WORLD_110M_PATH.read_text(encoding="utf-8"))
    babel_plates = _resolve_babel_plates(data, out_root)

    # Emit lazy JS bundles into assets/ so initial index.html stays lightweight (~460 KB raw, ~115 KB gzipped)
    # and still works seamlessly both on GitHub Pages HTTPS and offline file://!
    assets_dir = out_root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    bios_map = {a["name"]: a.get("bio", "") for a in data["authors"] if a.get("bio")}
    (assets_dir / "author_bios.js").write_text(
        "window.__AUTHOR_BIOS__=" + json.dumps(bios_map, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8",
    )
    poster_uris = build_poster_data_uris(out_root, data["books"])
    (assets_dir / "poster_uris.js").write_text(
        "window.__POSTER_URIS__=" + json.dumps(poster_uris, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8",
    )

    # Trim dead/empty fields from inline HTML payload
    slim_books = [
        {
            "id": b["id"],
            "title": b["title"],
            "short_title": b["short_title"],
            "authors": b["authors"],
            **({"translators": b["translators"]} if b.get("translators") else {}),
            "rating": b["rating"],
            **({"read_count": b["read_count"]} if (b.get("read_count") or 1) > 1 else {}),
            **({"reread_dates": b["reread_dates"]} if b.get("reread_dates") else {}),
            **({"reread_spans": b["reread_spans"]} if b.get("reread_spans") else {}),
            "date_added": b["date_added"],
            "date_read": b["date_read"],
            "year": b["year"],
            "month": b["month"],
            "weekday": b["weekday"],
            "days_since_added": b["days_since_added"],
            "added_same_year": b["added_same_year"],
            "language": b["language"],
            "publisher": b["publisher"],
            "original_publish_year": b["original_publish_year"],
            "pages": b["pages"],
            "format": b["format"],
            "broad_medium": b["broad_medium"],
            "shelves": b["shelves"],
            "countries": b["countries"],
            "cover": b["cover"],
            "thumb": b["thumb"],
        }
        for b in data["books"]
    ]
    slim_authors = [
        {
            "name": a["name"],
            "country": a["country"],
            **({"birth_year": a["birth_year"]} if a.get("birth_year") is not None else {}),
            **({"death_year": a["death_year"]} if a.get("death_year") is not None else {}),
            "first_read_year": a["first_read_year"],
            "years_read": a.get("years_read") or [],
            "all_time_count": a["all_time_count"],
            **({"all_time_reads": a["all_time_reads"]} if (a.get("all_time_reads") or a["all_time_count"]) > a["all_time_count"] else {}),
            "all_time_pages": a["all_time_pages"],
            "portrait": a["portrait"],
            "portrait_thumb": a["portrait_thumb"],
            **({"bio_short": a["bio_short"]} if a.get("bio_short") else {}),
        }
        for a in data["authors"]
    ]

    payload = {
        "meta": data["meta"],
        "countries_geo": data["countries_geo"],
        "books": slim_books,
        "authors": slim_authors,
        "currently_reading": data["currently_reading"],
        "babel_plates": babel_plates,
        "world_110m": world_110m,
        "reading_waves": READING_WAVES,
        "theme": BABEL_THEME,
    }
    json_blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-input="keyboard">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="theme-color" content="#F5F1E8" />
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpolygon points='16,2 28,9 28,23 16,30 4,23 4,9' fill='%23F5F1E8' stroke='%2382382F' stroke-width='2.4'/%3E%3Ccircle cx='16' cy='16' r='3.5' fill='%2382382F'/%3E%3C/svg%3E" />
<title>Reading Archive — Babel</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="stylesheet" href="{GOOGLE_FONTS_LINK}" />
<style>
{BABEL_TOKENS_CSS}

:root {{
  --t-display: clamp(46px, 6.2vw, 76px);
  --t-heading: 24px;
  --t-body: 14px;
  --t-meta: 11px;
}}

*, *::before, *::after {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; background: var(--bg); }}
body {{
  margin: 0;
  position: relative;
  background: transparent;
  color: var(--ink);
  font-family: var(--font);
  font-size: var(--t-body);
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
  font-variant-numeric: tabular-nums;
  overflow-x: clip;
}}
img {{ display: block; max-width: 100%; }}
button, input {{ font-family: inherit; }}
::selection {{ background: var(--accent-soft); color: var(--accent); }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}

/* Strict 4-Step Swiss Typography */
.t-display, h1 {{
  margin: 0;
  font-size: var(--t-display);
  font-weight: 500;
  line-height: .98;
  letter-spacing: -.038em;
  color: var(--ink);
  font-variant-numeric: lining-nums tabular-nums;
}}
h2, .t-heading {{
  margin: 0;
  font-size: var(--t-heading);
  font-weight: 500;
  line-height: 1.18;
  letter-spacing: -.022em;
  color: var(--ink);
}}
h3 {{
  margin: 0;
  font-size: var(--t-body);
  font-weight: 600;
  line-height: 1.35;
  color: var(--ink);
}}
.eyebrow, .meta {{
  font-size: var(--t-meta);
  font-weight: 500;
  line-height: 1.35;
  color: var(--ink-muted);
  font-variant-numeric: tabular-nums;
}}
.eyebrow {{
  text-transform: uppercase;
  letter-spacing: .10em;
}}
.lead {{
  margin: 14px 0 0;
  max-width: 54ch;
  font-size: var(--t-body);
  color: var(--ink-secondary);
}}

/* Continuous Fixed Piranesi Backdrop — 1:1 native engraving crispness (ZERO over-zoom!) */
.piranesi-backdrop {{
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
  background: var(--bg);
  isolation: isolate;
  display: grid;
  place-items: center;
  transform: translateZ(0);
}}
.piranesi-layer {{
  grid-area: 1 / 1;
  width: min(100%, 1344px);
  max-height: min(100%, 756px);
  aspect-ratio: 16 / 9;
  opacity: 0;
  mix-blend-mode: multiply;
  transition: opacity 650ms cubic-bezier(.22, 1, .36, 1);
}}
.piranesi-layer img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: center;
  filter: contrast(1.12) brightness(1.02);
  -webkit-mask-image: radial-gradient(ellipse 48% 46% at 50% 50%, #000 32%, rgba(0,0,0,.55) 68%, transparent 100%);
  mask-image: radial-gradient(ellipse 48% 46% at 50% 50%, #000 32%, rgba(0,0,0,.55) 68%, transparent 100%);
}}
.piranesi-layer[data-plate="horizon"] img {{
  -webkit-mask-image: radial-gradient(ellipse 48% 46% at 52% 48%, #000 34%, rgba(0,0,0,.56) 68%, transparent 100%);
  mask-image: radial-gradient(ellipse 48% 46% at 52% 48%, #000 34%, rgba(0,0,0,.56) 68%, transparent 100%);
}}
.piranesi-layer[data-plate="stair_mirror"] {{
  width: min(54%, 647px);
  max-height: min(94%, 920px);
  aspect-ratio: 647 / 920;
  justify-self: end;
  margin-right: max(0px, calc(50% - 650px));
}}
.piranesi-layer[data-plate="stair_mirror"] img {{
  -webkit-mask-image: radial-gradient(ellipse 47% 47% at 50% 50%, #000 30%, rgba(0,0,0,.52) 66%, transparent 100%);
  mask-image: radial-gradient(ellipse 47% 47% at 50% 50%, #000 30%, rgba(0,0,0,.52) 66%, transparent 100%);
}}
.paper-grain {{
  position: fixed;
  inset: 0;
  z-index: 80;
  pointer-events: none;
  opacity: .03;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}}

/* Layout Shell (above Piranesi ambient canvas) */
.shell, main, footer {{
  position: relative;
  z-index: 1;
}}
.shell {{
  width: min(var(--page-width), calc(100% - 2 * var(--gutter)));
  margin-inline: auto;
}}

/* Masthead */
.masthead {{
  padding-block: 24px 16px;
  border-bottom: 1px solid var(--hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}}
.brand {{ display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }}
.brand-name {{
  font-size: var(--t-meta);
  font-weight: 600;
  letter-spacing: .14em;
  text-transform: uppercase;
  color: var(--ink);
}}
.masthead-actions {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}

/* Quiet Pressable Buttons & Links */
.btn-quiet {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--hairline-strong);
  background: rgb(252 250 245 / .55);
  color: var(--ink-secondary);
  border-radius: var(--radius-pill);
  padding: 6px 14px;
  font-size: var(--t-meta);
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: transform 100ms var(--ease-out), background-color 150ms var(--ease-out), color 150ms var(--ease-out), border-color 150ms var(--ease-out);
}}
.btn-quiet:hover {{ background: var(--surface); color: var(--ink); border-color: var(--ink-muted); }}
html[data-input="pointer"] .btn-quiet:active {{ transform: scale(.97); }}

.btn-primary {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--accent);
  background: var(--accent);
  color: var(--surface);
  border-radius: var(--radius-pill);
  padding: 6px 15px;
  font-size: var(--t-meta);
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: transform 100ms var(--ease-out), opacity 150ms var(--ease-out);
}}
.btn-primary:hover {{ opacity: .90; }}
html[data-input="pointer"] .btn-primary:active {{ transform: scale(.97); }}

/* Sliding Segmented Toggles */
.segments {{
  position: relative;
  isolation: isolate;
  display: inline-flex;
  width: max-content;
  padding: 3px;
  background: var(--surface-2);
  border-radius: var(--radius-pill);
}}
.segments label {{
  position: relative;
  display: grid;
  place-items: center;
  height: 28px;
  padding-inline: 12px;
  border-radius: var(--radius-pill);
  font-size: var(--t-meta);
  font-weight: 500;
  color: var(--ink-muted);
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
  transition: color 140ms var(--ease-out);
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
.segments label:has(:checked) {{ color: var(--ink); font-weight: 600; }}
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
  transition: transform 210ms var(--ease-out), width 210ms var(--ease-out);
}}

/* Inverted Copperplate Controls */
.plate-band .segments {{ background: rgb(242 236 224 / .09); }}
.plate-band .segments label {{ color: var(--plate-ink-muted); }}
.plate-band .segments label:hover {{ color: var(--plate-ink-secondary); }}
.plate-band .segments label:has(:checked) {{ color: var(--plate-ink); }}
.plate-band .indicator {{
  background: rgb(242 236 224 / .16);
  border-color: var(--plate-hairline-strong);
}}
.plate-band .btn-quiet {{
  border-color: var(--plate-hairline-strong);
  background: transparent;
  color: var(--plate-ink-secondary);
}}
.plate-band .btn-quiet:hover {{
  background: rgb(242 236 224 / .10);
  color: var(--plate-ink);
}}

/* Monumental Swiss Editorial Hero */
.hero {{
  padding-block: clamp(42px, 6vw, 80px) clamp(36px, 5vw, 58px);
  display: grid;
  grid-template-columns: minmax(0, 1.18fr) minmax(0, 0.82fr);
  gap: clamp(28px, 5vw, 64px);
  align-items: end;
}}
.hero-kicker {{
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}}
.hero-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--accent); }}
.hero-period-num {{ color: var(--accent); display: block; margin-bottom: 4px; }}

/* Tactile Physical Book Covers */
.hero-covers {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: clamp(16px, 2.2vw, 26px);
  align-items: end;
}}
.tactile-book {{
  padding: 0; border: 0; background: none; cursor: pointer;
  display: grid; gap: 10px; text-align: start; color: inherit;
}}
.tactile-book:hover {{ perspective: 680px; }}
.hero-covers .tactile-book:nth-child(1) {{ transform: translateY(10px); }}
.hero-covers .tactile-book:nth-child(2) {{ transform: translateY(-10px); }}
.hero-covers .tactile-book:nth-child(3) {{ transform: translateY(4px); }}
.book-object {{
  position: relative; width: 100%; aspect-ratio: 2 / 3;
  display: flex; align-items: flex-end; justify-content: center;
  transition: transform 240ms var(--ease-out);
}}
.tactile-book:hover .book-object {{ transform-style: preserve-3d; }}
.book-shell {{
  position: relative; display: inline-flex; max-width: 100%; max-height: 100%;
  border-radius: 2px 4px 4px 2px; overflow: hidden;
  box-shadow: -3px 4px 12px rgb(28 24 19 / .16), -1px 1px 2px rgb(28 24 19 / .10);
  transition: box-shadow 240ms var(--ease-out);
}}
.book-shell img {{ width: 100%; height: 100%; max-height: 100%; object-fit: contain; display: block; }}
.book-shell::after {{
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(90deg, rgb(0 0 0 / .24) 0%, rgb(255 255 255 / .22) 3.5%, rgb(0 0 0 / .10) 6.5%, rgb(255 255 255 / .05) 10%, transparent 18%, rgb(0 0 0 / .08) 100%);
}}
@media (hover: hover) and (pointer: fine) {{
  .tactile-book:hover .book-shell {{
    box-shadow: -6px 14px 26px rgb(28 24 19 / .22), -1px 2px 4px rgb(28 24 19 / .12);
  }}
}}
.hero-cover-cap {{
  font-size: var(--t-meta); color: var(--ink-muted);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}

/* Odometer Rolling KPI Strip (Pure Zero-Line Whitespace) */
.kpi-strip {{
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 24px clamp(28px, 4.5vw, 56px);
  flex-wrap: wrap;
  padding-block: 14px 6px;
}}
.kpi-cell {{ padding: 0; min-width: 112px; }}
.odo {{
  display: inline-flex; align-items: baseline;
  font-size: var(--t-display); font-weight: 500; line-height: 1.05; letter-spacing: -.035em;
  color: var(--ink); font-variant-numeric: lining-nums tabular-nums;
}}
.odo-col {{ display: inline-block; height: 1.06em; overflow: hidden; vertical-align: bottom; }}
.odo-reel {{ display: flex; flex-direction: column; line-height: 1.06em; transition: transform 340ms var(--ease-out); }}
.odo-sep {{ display: inline-block; }}
.kpi-label {{ margin-top: 8px; }}
.kpi-sub {{ margin-top: 3px; font-size: var(--t-meta); color: var(--ink-secondary); }}

/* Section Rhythm */
main section {{ margin-block-start: var(--section-gap); }}
.section-head {{
  display: flex; align-items: flex-end; justify-content: space-between; gap: 18px; flex-wrap: wrap; margin-bottom: 24px;
}}
.section-lead {{ margin: 8px 0 0; max-width: 60ch; font-size: var(--t-body); color: var(--ink-secondary); }}

/* ============================================================================
   01. TITLE-FIRST NARRATIVE READING WAVES (EVERY YEAR + ALL-TIME EVOLUTION)
   ============================================================================ */
.waves-grid {{
  display: grid;
  grid-template-columns: repeat(var(--wave-cols, 4), minmax(0, 1fr));
  gap: 28px clamp(24px, 3.2vw, 42px);
}}
.wave-card {{
  padding: 12px 14px;
  margin-inline: -14px;
  border-radius: var(--radius-sm);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 16px;
  border: 0;
  background: transparent;
  text-align: start;
  color: inherit;
  cursor: pointer;
  transition: background-color 180ms var(--ease-out);
}}
.wave-card:hover {{ background: rgb(252 250 245 / .58); }}
.wave-card[data-active="true"] {{ background: var(--accent-soft); }}
.wave-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.wave-title {{
  margin: 10px 0 0;
  font-size: var(--t-heading);
  font-weight: 500;
  line-height: 1.18;
  letter-spacing: -.022em;
  color: var(--ink);
  transition: color 150ms var(--ease-out);
}}
.wave-card:hover .wave-title,
.wave-card[data-active="true"] .wave-title {{ color: var(--accent); }}
.wave-covers {{
  display: flex;
  gap: 6px;
  align-items: flex-end;
}}
.wave-covers img {{
  width: 34px;
  height: 51px;
  object-fit: cover;
  border-radius: 2px;
  box-shadow: 0 2px 6px rgb(28 24 19 / .14);
  transition: transform 180ms var(--ease-out);
}}
.wave-card:hover .wave-covers img {{ transform: translateY(-2px); }}
.wave-foot {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: var(--t-meta);
  color: var(--ink-muted);
}}

/* ============================================================================
   02. REAL NATURAL EARTH CARTOGRAPHY — 3D GLOBE & 2D CHOROPLETH (NO SCROLLBAR)
   ============================================================================ */
.atlas-layout {{
  display: grid;
  grid-template-columns: minmax(0, 7.6fr) minmax(270px, 4.4fr);
  gap: clamp(24px, 3.5vw, 48px);
  align-items: start;
  padding-block: 8px 16px;
}}
.globe-stage {{ position: relative; display: flex; flex-direction: column; align-items: center; }}
#globeCanvas {{ width: 100%; max-width: 500px; aspect-ratio: 1 / 1; display: block; cursor: grab; touch-action: none; }}
#globeCanvas.dragging {{ cursor: grabbing; }}
.map-hint {{ margin-top: 8px; font-size: var(--t-meta); color: var(--ink-muted); display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }}
.choropleth-svg {{ display: block; width: 100%; height: auto; overflow: visible; }}
.ne-country {{ transition: fill 220ms var(--ease-out), stroke 180ms var(--ease-out); }}
.ne-country.has-books {{ cursor: pointer; }}
.ne-country.has-books:hover {{ fill: var(--accent); }}

.list-head {{
  display: grid; grid-template-columns: minmax(0, 1fr) 52px 74px; gap: 10px;
  padding: 0 10px 8px; border-bottom: 1px solid var(--hairline-strong);
}}
.list-head span:nth-child(2), .list-head span:nth-child(3) {{ text-align: right; }}
.country-ledger {{ display: flex; flex-direction: column; }}
.country-row {{
  display: grid; grid-template-columns: minmax(0, 1fr) 52px 74px; align-items: center; gap: 10px;
  padding: 9px 10px; border: 0; border-bottom: 1px solid var(--hairline); background: transparent;
  color: var(--ink-secondary); text-align: start; cursor: pointer; font-size: var(--t-body);
  transition: background-color 140ms var(--ease-out), color 140ms var(--ease-out);
}}
.country-row:hover {{ background: rgb(236 231 221 / .7); color: var(--ink); }}
.country-row[data-active="true"] {{ background: var(--accent-soft); color: var(--accent); font-weight: 500; }}
.col-num {{ text-align: right; font-size: var(--t-meta); font-variant-numeric: tabular-nums; color: var(--ink-muted); }}
.country-row[data-active="true"] .col-num {{ color: var(--accent); }}
.ledger-expand {{ margin-top: 12px; display: flex; justify-content: flex-end; }}
.ledger-expanded-grid {{
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 28px;
  margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--hairline);
}}
.country-selected-strip {{
  margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--hairline);
  display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
}}
.country-thumbs {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: end; }}
.country-thumbs button {{ padding: 0; border: 0; background: none; cursor: pointer; width: 40px; aspect-ratio: 2 / 3; display: flex; align-items: flex-end; }}
.country-thumbs img {{ width: 100%; height: 100%; object-fit: contain; object-position: bottom; border-radius: var(--radius-sm); box-shadow: var(--cover-shadow); transition: transform 160ms var(--ease-out); }}
.country-thumbs button:hover img {{ transform: translateY(-3px); }}

/* ============================================================================
   03. CADENCE (READING BEADS + SMOOTH SPLINE CURVES + CROSSOVER) & 04. CHRONOSCOPE
   ============================================================================ */
.chart-legend {{ display: flex; align-items: center; gap: 18px; flex-wrap: wrap; margin-bottom: 12px; font-size: var(--t-meta); color: var(--ink-muted); }}
.leg-item {{ display: inline-flex; align-items: center; gap: 6px; }}
.sw {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
.sw-ring {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; background: var(--bg); border: 2px solid var(--accent); }}
.sw-line {{ width: 14px; height: 2px; display: inline-block; }}
.chart-wrap {{ width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
.chart-swipe-hint {{ display: none; font-size: var(--t-meta); color: var(--ink-muted); margin-bottom: 6px; }}
.chart {{ display: block; width: 100%; overflow: visible; }}
.chart .grid {{ stroke: var(--hairline); stroke-width: 1; stroke-dasharray: 3 4; vector-effect: non-scaling-stroke; }}
.chart .baseline {{ stroke: var(--hairline-strong); stroke-width: 1; vector-effect: non-scaling-stroke; }}
.chart .act-band {{ cursor: pointer; }}
.chart .act-band rect {{ transition: fill-opacity 150ms var(--ease-out), stroke 150ms var(--ease-out); }}
.chart .act-band:hover rect {{ stroke: var(--accent); }}
.chart .act-lbl {{ fill: var(--ink-muted); font: 500 9.5px var(--font); letter-spacing: .14em; text-transform: uppercase; }}
.chart .act-band:hover .act-lbl {{ fill: var(--accent); }}
.chart text {{ fill: var(--ink-muted); font: 400 11px var(--font); font-variant-numeric: tabular-nums; }}
.chart .val-label {{ fill: var(--ink-secondary); font: 500 11px var(--font); paint-order: stroke; stroke: rgba(245, 241, 232, 0.92); stroke-width: 3.5px; stroke-linejoin: round; }}
.chart-note {{ margin: 12px 0 0; font-size: var(--t-meta); color: var(--ink-muted); }}
.bead-hit {{ cursor: pointer; }}
.bead-hit:hover circle {{ stroke-width: 2.5; }}

/* ============================================================================
   05. THEMATIC CONSTELLATION & COMPOSITION (LUMINOUS BABEL STAR-CHART PLATE)
   ============================================================================ */
.constellation-split {{
  display: grid;
  grid-template-columns: minmax(0, 7.6fr) minmax(280px, 4.4fr);
  gap: clamp(28px, 4vw, 56px);
  align-items: start;
  padding-block: 8px 16px;
}}
.graph-canvas-box {{
  position: relative;
  border: 1px solid var(--hairline);
  border-radius: var(--radius);
  background: rgb(252 250 245 / .56);
  overflow: hidden;
}}
.graph-svg {{ display: block; width: 100%; height: 440px; user-select: none; touch-action: none; }}
.g-edge {{ fill: none; stroke: #B5AA9A; transition: stroke 160ms var(--ease-out), stroke-opacity 160ms var(--ease-out); }}
.g-edge.lit {{ stroke: var(--accent); stroke-opacity: .88 !important; }}
.g-edge.dim {{ stroke-opacity: .07 !important; }}
.g-node {{ cursor: grab; transition: opacity 160ms var(--ease-out); }}
.g-node.dragging {{ cursor: grabbing; }}
.g-node.dim {{ opacity: .16; }}
.g-node circle.core {{ transition: fill 160ms var(--ease-out), stroke 160ms var(--ease-out); }}
.g-node:hover circle.core, .g-node.lit circle.core {{ fill: var(--accent); stroke: var(--accent); }}

.rank-row {{
  display: grid; grid-template-columns: minmax(105px, 145px) minmax(0, 1fr) 44px;
  align-items: center; gap: 12px; width: 100%;
  background: none; border: 0; padding: 5px 0; text-align: start; color: var(--ink-secondary); cursor: pointer;
}}
.rank-row:hover {{ color: var(--accent); }}
.rank-track {{ display: block; height: 6px; background: var(--surface-2); border-radius: 2px; overflow: hidden; }}
.rank-fill {{ display: block; height: 100%; background: var(--chart-2); border-radius: 2px; transition: width 300ms var(--ease-out), background-color 140ms var(--ease-out); }}
.rank-row:hover .rank-fill {{ background: var(--accent); }}

.dist-group {{ margin-top: 22px; padding-top: 18px; border-top: 1px solid var(--hairline); }}
.dist-group:first-child {{ margin-top: 0; padding-top: 0; border-top: 0; }}
.dist-bar {{ display: flex; height: 6px; gap: 2px; margin: 8px 0 6px; }}
.dist-bar span {{ height: 100%; border-radius: 1px; transition: width 300ms var(--ease-out); }}
.dist-meta {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; font-size: var(--t-meta); color: var(--ink-muted); }}
.trans-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 18px; margin-top: 12px; }}
.trans-row {{
  padding: 7px 0; border: 0; border-bottom: 1px solid var(--hairline);
  background: none; text-align: start; cursor: pointer; color: var(--ink);
}}
.trans-row:hover .trans-name {{ color: var(--accent); }}
.trans-name {{ font-size: var(--t-body); font-weight: 500; }}
.trans-sub {{ font-size: var(--t-meta); color: var(--ink-muted); margin-top: 2px; }}

/* ============================================================================
   06. VOICES — FULL AUTHOR PORTRAIT GALLERY (RETURNING PILLARS & DISCOVERIES)
   ============================================================================ */
.voices-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
  gap: 14px;
}}
.voice-card {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 8px;
  padding: 18px 12px 16px;
  border: 1px solid var(--hairline);
  border-radius: var(--radius);
  background: rgb(252 250 245 / .68);
  color: inherit;
  cursor: pointer;
  transition: transform 160ms var(--ease-out), border-color 160ms var(--ease-out), background-color 160ms var(--ease-out);
}}
.voice-card:hover {{
  transform: translateY(-2px);
  border-color: var(--hairline-strong);
  background: var(--surface);
}}
.voice-card[data-pillar="true"] {{
  border-color: rgb(130 56 47 / .34);
}}
.voice-badge {{
  font-size: 10px;
  font-weight: 600;
  letter-spacing: .06em;
  text-transform: uppercase;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--hairline);
  color: var(--ink-muted);
  background: var(--bg);
}}
.voice-card[data-pillar="true"] .voice-badge {{
  border-color: rgb(130 56 47 / .35);
  background: var(--accent-soft);
  color: var(--accent);
}}
.voice-avatar {{
  width: 66px;
  height: 66px;
  border-radius: 50%;
  object-fit: cover;
  border: 1.5px solid var(--hairline-strong);
}}
.voice-card[data-pillar="true"] .voice-avatar {{
  border: 2px solid var(--accent);
  padding: 2px;
  background: var(--surface);
}}
.voice-mono {{
  width: 66px;
  height: 66px;
  border-radius: 50%;
  background: var(--surface-2);
  border: 1.5px solid var(--hairline-strong);
  display: grid;
  place-items: center;
  font-size: var(--t-body);
  font-weight: 600;
  color: var(--ink-muted);
}}
.voice-name {{
  font-size: var(--t-body);
  font-weight: 600;
  line-height: 1.25;
  color: var(--ink);
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}}
.voice-meta {{
  font-size: var(--t-meta);
  color: var(--ink-muted);
  line-height: 1.35;
}}

/* ============================================================================
   06. ARCHIVE Q&A & DATA CURIOSITIES (COMPUTED STATS FAQ)
   ============================================================================ */
.faq-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 42px;
  border-top: 1px solid var(--hairline-strong);
}}
.faq-item {{
  border-bottom: 1px solid var(--hairline);
}}
.faq-item summary {{
  list-style: none;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: baseline;
  padding: 18px 0;
  cursor: pointer;
}}
.faq-item summary::-webkit-details-marker {{ display: none; }}
.faq-q {{ font-size: var(--t-meta); font-weight: 500; text-transform: uppercase; letter-spacing: .08em; color: var(--ink-muted); }}
.faq-headline {{ font-size: var(--t-heading); font-weight: 500; letter-spacing: -.02em; color: var(--ink); margin-top: 4px; }}
.faq-plus {{ font-size: var(--t-heading); color: var(--ink-muted); font-weight: 400; transition: transform 180ms var(--ease-out), color 150ms var(--ease-out); }}
.faq-item[open] .faq-plus {{ transform: rotate(45deg); color: var(--accent); }}
.faq-body {{
  padding: 0 0 18px;
  font-size: var(--t-body);
  color: var(--ink-secondary);
}}
.wd-strip {{
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 6px;
  margin-top: 12px;
  align-items: end;
  height: 54px;
}}
.wd-col {{ display: flex; flex-direction: column; align-items: center; gap: 4px; height: 100%; justify-content: flex-end; }}
.wd-bar {{ width: 100%; max-width: 24px; background: var(--chart-2); border-radius: 1px 1px 0 0; }}
.wd-bar.peak {{ background: var(--accent); }}
.faq-chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }}
.faq-chip {{
  border: 1px solid var(--hairline-strong); background: rgb(252 250 245 / .65);
  border-radius: var(--radius-pill); padding: 3px 10px; font-size: var(--t-meta); color: var(--ink-secondary);
  cursor: pointer;
}}
.faq-chip:hover {{ border-color: var(--accent); color: var(--accent); }}

/* ============================================================================
   07. TACTILE COVERS CATALOGUE & 08. NIGHTSTAND
   ============================================================================ */
.shelf-controls {{
  display: flex; flex-direction: column; gap: 12px;
  padding-bottom: 18px; margin-bottom: 24px; border-bottom: 1px solid var(--hairline-strong);
}}
.shelf-row {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
.shelf-toggles {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
.text-input {{
  background: rgb(252 250 245 / .6); border: 1px solid var(--hairline-strong); border-radius: var(--radius-pill);
  padding: 6px 14px; font-size: var(--t-body); color: var(--ink); min-width: 240px; outline: none;
  transition: border-color 140ms var(--ease-out);
}}
.text-input:focus {{ border-color: var(--accent); background: var(--surface); }}
.text-input::placeholder {{ color: var(--ink-muted); }}
.shelf {{
  display: grid; grid-template-columns: repeat(auto-fill, minmax(128px, 1fr));
  gap: 30px clamp(14px, 2vw, 22px);
}}
.shelf .tactile-book {{
  content-visibility: auto;
  contain-intrinsic-size: 140px 268px;
}}
.book-title {{
  font-size: var(--t-body); font-weight: 500; line-height: 1.3; color: var(--ink);
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}
.book-author, .book-date {{
  font-size: var(--t-meta); color: var(--ink-muted);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.shelf-more {{ margin-top: 26px; text-align: center; }}

.nightstand {{
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px clamp(24px, 3.5vw, 42px);
}}
.night-item {{ padding: 6px 0; display: flex; gap: 14px; align-items: end; }}
.night-item img {{
  width: 54px; height: 81px; object-fit: contain; object-position: bottom;
  border-radius: var(--radius-sm); box-shadow: var(--cover-shadow); flex-shrink: 0;
}}

/* ============================================================================
   FLOATING BOTTOM FROSTED-LIMESTONE TIMELINE SCRUBBER DOCK
   ============================================================================ */
.floating-dock {{
  position: fixed; bottom: max(14px, env(safe-area-inset-bottom)); left: 50%; transform: translateX(-50%); z-index: 45;
  width: min(860px, calc(100% - 28px)); padding: 10px 20px 8px;
  background: rgb(252 250 245 / .88); -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px);
  border: 1px solid var(--hairline-strong); border-radius: 22px;
  box-shadow: 0 12px 32px rgb(28 24 19 / .12), 0 2px 6px rgb(28 24 19 / .06);
  display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: 18px;
}}
.dock-readout {{ min-width: 112px; line-height: 1.2; }}
.dock-year {{ font-size: var(--t-body); font-weight: 600; color: var(--ink); letter-spacing: -.01em; }}
.dock-stat {{ font-size: var(--t-meta); color: var(--ink-muted); }}
.scrubber {{ position: relative; user-select: none; outline: none; }}
.scrubber-inner {{ position: relative; margin-inline: 14px; }}
.scrubber-rail {{ position: relative; height: 22px; display: flex; align-items: center; cursor: grab; touch-action: none; }}
.scrubber.dragging .scrubber-rail {{ cursor: grabbing; }}
.scrubber-track {{ position: absolute; left: 0; right: 0; height: 2px; background: var(--hairline-strong); border-radius: 999px; }}
.scrubber-fill {{ position: absolute; left: 0; height: 2px; background: var(--accent); border-radius: 999px; pointer-events: none; }}
.scrubber-tick {{ position: absolute; top: 50%; width: 1px; height: 7px; background: var(--hairline-strong); transform: translate(-50%, -50%); pointer-events: none; }}
.scrubber-tick[data-passed="true"] {{ background: var(--accent); }}
.scrubber-thumb {{
  position: absolute; top: 50%; width: 15px; height: 15px; border-radius: 50%;
  background: var(--surface); border: 2px solid var(--accent); box-shadow: 0 1px 4px rgb(28 24 19 / .20);
  transform: translate(-50%, -50%); pointer-events: none;
  transition: transform 140ms var(--ease-out), box-shadow 140ms var(--ease-out);
}}
.scrubber-rail:hover .scrubber-thumb, .scrubber.dragging .scrubber-thumb {{ transform: translate(-50%, -50%) scale(1.16); box-shadow: 0 2px 8px rgb(130 56 47 / .30); }}
.scrubber[data-motion] .scrubber-thumb {{ transition: left 200ms var(--ease-out), transform 140ms var(--ease-out), box-shadow 140ms var(--ease-out); }}
.scrubber[data-motion] .scrubber-fill {{ transition: width 200ms var(--ease-out); }}
.scrubber-labels {{ position: relative; height: 16px; margin-top: 1px; }}
.scrubber-lbl {{
  position: absolute; top: 0; transform: translateX(-50%); border: 0; background: transparent; padding: 0 3px;
  font-size: var(--t-meta); font-weight: 500; color: var(--ink-muted); cursor: pointer; white-space: nowrap;
}}
.scrubber-lbl[aria-current="true"] {{ color: var(--ink); font-weight: 600; }}
.scrubber-lbl .yr-short {{ display: none; }}
.dock-actions {{ display: flex; gap: 6px; }}

/* Rich Cover Tooltip */
.tooltip {{
  position: fixed; z-index: 70; padding: 10px 12px;
  border: 1px solid var(--hairline-strong); border-radius: var(--radius);
  background: rgb(252 250 245 / .97); color: var(--ink);
  box-shadow: 0 10px 26px rgb(28 24 19 / .16);
  font-size: var(--t-meta); line-height: 1.4; pointer-events: none;
  opacity: 0; visibility: hidden; transform: translateY(4px); max-width: 280px;
  transition: opacity 94ms var(--ease-out), transform 94ms var(--ease-out), visibility 0s linear 94ms;
}}
.tooltip[data-open] {{ opacity: 1; visibility: visible; transform: translateY(0); transition-duration: 125ms, 125ms, 0s; transition-delay: 0s; }}
.tip-book {{ display: flex; gap: 10px; align-items: start; }}
.tip-book img {{ width: 38px; height: 57px; object-fit: contain; border-radius: 2px; flex-shrink: 0; }}

/* Native Dialog & Side Dossier Drawer (zero vh/dvh) */
dialog {{
  --enter: 220ms; --exit: 165ms; --curve: var(--ease-out); --closed: scale(.96);
  padding: clamp(22px, 3vw, 34px); border: 1px solid var(--hairline); border-radius: var(--radius);
  background: var(--surface); color: var(--ink); max-width: min(620px, 92vw); width: 100%;
  opacity: 0; transform: var(--closed);
  transition: opacity var(--exit) var(--curve), transform var(--exit) var(--curve), display var(--exit) allow-discrete, overlay var(--exit) allow-discrete;
}}
dialog[open] {{ opacity: 1; transform: none; transition-duration: var(--enter); }}
dialog::backdrop {{ background: var(--scrim); opacity: 0; transition: opacity var(--exit) var(--ease-out), display var(--exit) allow-discrete, overlay var(--exit) allow-discrete; }}
dialog[open]::backdrop {{ opacity: 1; transition-duration: var(--enter); }}
dialog.drawer {{
  --enter: 280ms; --exit: 210ms; --curve: var(--ease-drawer); --closed: translateX(100%);
  position: fixed; inset: 0 0 0 auto; width: min(480px, 94vw); max-width: none; height: auto; max-height: none;
  margin: 0; padding: clamp(22px, 3.5vw, 36px); border: 0; border-inline-start: 1px solid var(--hairline); border-radius: 0;
  overscroll-behavior: contain; overflow-y: auto;
}}
html:has(dialog[open]) {{ overflow: hidden; }}
@starting-style {{ dialog[open] {{ opacity: 0; transform: var(--closed); }} dialog[open]::backdrop {{ opacity: 0; }} }}
.drawer-top {{ position: sticky; top: 0; z-index: 2; background: var(--surface); padding-bottom: 12px; margin-bottom: 18px; border-bottom: 1px solid var(--hairline); display: flex; justify-content: space-between; align-items: center; gap: 10px; }}
.dossier-head {{ display: grid; grid-template-columns: 118px minmax(0, 1fr); gap: 18px; align-items: start; padding-bottom: 18px; border-bottom: 1px solid var(--hairline); }}
.dossier-head img {{ width: 100%; aspect-ratio: 2 / 3; object-fit: contain; object-position: top; border-radius: var(--radius-sm); box-shadow: var(--cover-shadow); }}
.author-head {{ display: grid; grid-template-columns: 78px minmax(0, 1fr); gap: 16px; align-items: center; padding-bottom: 18px; border-bottom: 1px solid var(--hairline); }}
.author-head img {{ width: 78px; height: 78px; border-radius: 50%; object-fit: cover; border: 2px solid var(--accent); padding: 2px; background: var(--surface); }}
.author-head .author-mono {{ width: 78px; height: 78px; border-radius: 50%; background: var(--surface-2); border: 1.5px solid var(--hairline-strong); display: grid; place-items: center; font-size: 20px; font-weight: 600; color: var(--ink-muted); }}
.author-stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; padding-block: 14px; border-bottom: 1px solid var(--hairline); }}
.author-stat-v {{ font-size: 17px; font-weight: 600; color: var(--ink); letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}
.author-link {{ border: 0; background: none; padding: 0; color: var(--accent); font: inherit; font-weight: 500; cursor: pointer; text-decoration: underline; text-decoration-color: rgb(130 56 47 / .35); text-underline-offset: 3px; }}
.author-link:hover {{ text-decoration-color: var(--accent); }}
.author-books-grp {{ margin-top: 16px; }}
.author-books-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 8px; }}
.ab-row {{
  width: 100%; display: grid; grid-template-columns: 36px minmax(0, 1fr) auto; gap: 12px; align-items: center;
  padding: 8px 10px; border: 1px solid var(--hairline); border-radius: var(--radius-sm);
  background: var(--bg); color: inherit; text-align: start; cursor: pointer;
  transition: border-color 140ms var(--ease-out), background-color 140ms var(--ease-out);
}}
.ab-row:hover {{ border-color: var(--accent); background: var(--surface); }}
.ab-row.in-year {{ border-color: rgb(130 56 47 / .35); border-inline-start: 3px solid var(--accent); background: var(--accent-soft); }}
.ab-row img {{ width: 36px; height: 54px; object-fit: cover; border-radius: 2px; box-shadow: 0 2px 6px rgb(28 24 19 / .14); }}
.ab-title {{ font-size: var(--t-body); font-weight: 500; color: var(--ink); line-height: 1.3; }}
.ab-sub {{ font-size: var(--t-meta); color: var(--ink-muted); margin-top: 2px; }}
.ab-pill {{ font-size: 10px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; padding: 2px 7px; border-radius: var(--radius-pill); border: 1px solid var(--hairline-strong); color: var(--ink-secondary); white-space: nowrap; }}
.ab-row.in-year .ab-pill {{ border-color: rgb(130 56 47 / .4); background: var(--surface); color: var(--accent); }}
.reread-badge {{ display: inline-block; font-size: 10px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; padding: 1px 6px; border-radius: var(--radius-pill); background: var(--accent-soft); color: var(--accent); border: 1px solid rgb(130 56 47 / .32); margin-inline-start: 4px; vertical-align: middle; }}
.author-bio {{ margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--hairline); }}
.author-bio p {{ margin: 0 0 10px; font-size: var(--t-body); line-height: 1.62; color: var(--ink-secondary); }}
.author-bio p:last-child {{ margin-bottom: 0; }}
.meta-table {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 18px; padding-block: 18px; border-bottom: 1px solid var(--hairline); }}
.meta-v {{ font-size: var(--t-body); color: var(--ink); margin-top: 2px; }}
.tag-list {{ display: flex; flex-wrap: wrap; gap: 6px; padding-block: 16px; }}
.tag-btn {{ border: 1px solid var(--hairline); background: transparent; color: var(--ink-secondary); border-radius: var(--radius-pill); padding: 4px 10px; font-size: var(--t-meta); cursor: pointer; }}
.tag-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
.recap-progress {{ display: grid; gap: 5px; margin-bottom: 22px; }}
.recap-seg {{ height: 2px; background: var(--hairline); cursor: pointer; }}
.recap-seg.done {{ background: var(--ink-muted); }}
.recap-seg.active {{ background: var(--accent); }}
.recap-stage {{ min-height: 290px; display: flex; flex-direction: column; justify-content: center; gap: 14px; }}
.recap-covers {{ display: flex; gap: 10px; align-items: flex-end; flex-wrap: wrap; margin-top: 4px; }}
.recap-covers img {{ width: 58px; height: 87px; object-fit: cover; border-radius: 2px; box-shadow: var(--cover-shadow); }}
.recap-pillars {{ display: flex; gap: 14px; flex-wrap: wrap; margin-top: 6px; }}
.recap-pillar {{ display: flex; align-items: center; gap: 8px; padding: 6px 12px 6px 6px; border: 1px solid var(--hairline); border-radius: var(--radius-pill); background: var(--bg); }}
.recap-pillar img {{ width: 32px; height: 32px; border-radius: 50%; object-fit: cover; border: 1.5px solid var(--accent); }}
.recap-waves {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 18px; margin-top: 6px; }}
.recap-wave {{ padding: 10px 12px; border: 1px solid var(--hairline); border-radius: var(--radius-sm); background: var(--bg); }}
.recap-foot {{ margin-top: 22px; padding-top: 14px; border-top: 1px solid var(--hairline); display: flex; justify-content: space-between; align-items: center; }}

footer {{
  margin-block: var(--section-gap) 0; padding: 18px 0 112px;
  border-top: 1px solid var(--hairline-strong);
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;
  font-size: var(--t-meta); color: var(--ink-muted);
}}
.sr-only {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}

@media (max-width: 1020px) {{
  .waves-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
}}
@media (max-width: 960px) {{
  .hero, .atlas-layout, .constellation-split, .faq-grid {{ grid-template-columns: 1fr; }}
  .hero-covers {{ max-width: 440px; }}
  .kpi-strip {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }}
  .ledger-expanded-grid {{ grid-template-columns: 1fr; }}
}}
@media (max-width: 720px) {{
  .waves-grid, .nightstand {{ grid-template-columns: 1fr; }}
  .wave-card {{ margin-inline: 0; padding-inline: 0; }}
  .plate-trans-grid {{ grid-template-columns: 1fr; }}
  .floating-dock {{
    bottom: max(10px, env(safe-area-inset-bottom));
    width: calc(100% - 20px);
    grid-template-columns: minmax(0, 1fr);
    gap: 5px;
    padding: 9px 14px 8px;
    border-radius: 18px;
  }}
  .dock-actions {{ display: none; }}
  .dock-readout {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .scrubber-rail {{ height: 30px; }}
  .scrubber-thumb {{ width: 18px; height: 18px; }}
  footer {{ padding-bottom: calc(122px + env(safe-area-inset-bottom)); }}
}}
@media (max-width: 640px) {{
  :root {{
    --t-display: clamp(38px, 10.5vw, 52px);
    --t-heading: 21px;
    --section-gap: 56px;
  }}
  .masthead {{ padding-block: 16px 12px; gap: 10px; }}
  .brand {{ flex-direction: column; gap: 2px; }}
  .masthead-actions {{ width: 100%; justify-content: flex-start; }}
  .hero {{ padding-block: 24px 28px; gap: 28px; }}
  .hero-covers {{ gap: 12px; }}
  .hero-covers .tactile-book:nth-child(n) {{ transform: none; }}
  .kpi-strip {{ gap: 18px 20px; }}
  #globeCanvas {{ max-width: 296px; }}
  .chart-swipe-hint {{ display: block; }}
  .chart-wrap .chart {{ min-width: 620px; }}
  .graph-canvas-box {{ overflow: hidden; }}
  .graph-svg {{ width: 100%; height: auto; }}
  .voices-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
  .voice-card {{ padding: 12px 8px; gap: 6px; }}
  .voice-avatar, .voice-mono {{ width: 52px; height: 52px; }}
  .shelf-row {{ flex-direction: column; align-items: stretch; }}
  .text-input {{ width: 100%; min-width: 0; font-size: 16px; padding: 9px 14px; }}
  .shelf-toggles {{ flex-wrap: wrap; gap: 8px; }}
  .segments {{ flex-shrink: 0; }}
  .shelf {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px 14px; }}
  .author-stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
  .recap-waves {{ grid-template-columns: 1fr; }}
  .recap-stage {{ min-height: 220px; }}
  .btn-quiet, .btn-primary {{ padding: 8px 14px; }}
  dialog {{ padding: 20px 18px; max-width: calc(100vw - 20px); }}
  dialog.drawer {{ width: 100vw; padding: 18px 18px calc(26px + env(safe-area-inset-bottom)); }}
  .dossier-head {{ grid-template-columns: 88px minmax(0, 1fr); gap: 14px; }}
  .author-head {{ grid-template-columns: 62px minmax(0, 1fr); gap: 12px; }}
  .author-head img, .author-head .author-mono {{ width: 62px; height: 62px; }}
  .piranesi-layer {{ width: 100%; max-height: 60%; }}
  .piranesi-layer[data-plate="stair_mirror"] {{ width: 82%; margin-right: 0; }}
}}
@media (max-width: 520px) {{
  .scrubber-lbl .yr-full {{ display: none; }}
  .scrubber-lbl .yr-short {{ display: inline; }}
  .scrubber-inner {{ margin-inline: 10px; }}
}}

html[data-input="keyboard"] *, html[data-input="keyboard"] *::before, html[data-input="keyboard"] *::after, html[data-input="keyboard"] dialog::backdrop {{
  transition-duration: 0s !important; animation-duration: 0s !important; transition-delay: 0s !important;
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after, dialog::backdrop {{ transition-duration: 0s !important; animation-duration: 0s !important; transition-delay: 0s !important; scroll-behavior: auto !important; }}
}}
</style>
</head>
<body>

<div class="piranesi-backdrop" id="piranesiBackdrop" aria-hidden="true"></div>
<div class="paper-grain" aria-hidden="true"></div>

<div class="shell">
  <header class="masthead">
    <div class="brand">
      <span class="brand-name">Reading Archive &middot; Babel</span>
      <span class="meta" id="brandMeta"></span>
    </div>
    <div class="masthead-actions">
      <button class="btn-quiet" id="openPoster" type="button">Share Poster</button>
      <button class="btn-primary" id="openRecap" type="button">&#9654; Play Wrapped</button>
    </div>
  </header>

  <section class="hero" style="margin-block-start:0;">
    <div>
      <div class="hero-kicker">
        <span class="hero-dot" aria-hidden="true"></span>
        <span class="eyebrow" id="heroEyebrow"></span>
      </div>
      <h1>
        <span class="hero-period-num" id="heroYearNum"></span>
        <span id="heroTitle"></span>
      </h1>
      <p class="lead" id="heroLead"></p>
    </div>
    <div class="hero-covers" id="heroCovers" aria-label="Selected volumes"></div>
  </section>

  <div class="kpi-strip">
    <div class="kpi-cell"><div class="odo" id="kBooks"></div><div class="eyebrow kpi-label">Books</div><div class="kpi-sub" id="kBooksSub"></div></div>
    <div class="kpi-cell"><div class="odo" id="kPages"></div><div class="eyebrow kpi-label">Pages</div><div class="kpi-sub" id="kPagesSub"></div></div>
    <div class="kpi-cell"><div class="odo" id="kAuthors"></div><div class="eyebrow kpi-label">Authors</div><div class="kpi-sub" id="kAuthorsSub"></div></div>
    <div class="kpi-cell"><div class="odo" id="kCountries"></div><div class="eyebrow kpi-label">Countries</div><div class="kpi-sub" id="kCountriesSub"></div></div>
  </div>
</div>

<main>
  <!-- 01. TITLE-FIRST NARRATIVE READING WAVES -->
  <section class="shell" id="sec-waves">
    <div class="section-head">
      <div>
        <div class="eyebrow">01 / Thematic Waves</div>
        <h2 id="wavesHeading">Reading waves</h2>
      </div>
      <span class="meta" id="wavesHint">Click any wave to filter the catalogue below</span>
    </div>
    <div class="waves-grid" id="wavesGrid"></div>
  </section>

  <!-- 02. REAL NATURAL EARTH 110m CARTOGRAPHY — 3D GLOBE & 2D CHOROPLETH -->
  <section class="shell" id="sec-atlas">
    <div class="section-head">
      <div>
        <div class="eyebrow">02 / Cartography</div>
        <h2 id="atlasHeading">Origins of authorship</h2>
        <p class="section-lead" id="atlasLead"></p>
      </div>
      <div class="segments" id="mapModeGroup" role="radiogroup" aria-label="Map projection">
        <span class="indicator" aria-hidden="true"></span>
        <label><input type="radio" name="mapMode" value="globe" checked /><span>3D Globe</span></label>
        <label><input type="radio" name="mapMode" value="atlas" /><span>2D Choropleth</span></label>
      </div>
    </div>

    <div class="atlas-layout">
      <div>
        <div id="mapViewport"></div>
        <div class="country-selected-strip" id="countryDetail"></div>
      </div>
      <div>
        <div class="list-head eyebrow"><span>Country</span><span>Books</span><span>Pages</span></div>
        <div class="country-ledger" id="countryLedger"></div>
        <div class="ledger-expand" id="countryExpand"></div>
      </div>
    </div>
    <div id="countryOverflowWrap"></div>
  </section>

  <!-- 03. CADENCE — READING BEADS, SMOOTH SPLINE CURVE & FORMAT CROSSOVER -->
  <section class="shell" id="sec-cadence">
    <div class="section-head">
      <div>
        <div class="eyebrow">03 / Cadence</div>
        <h2 id="cadenceHeading">Reading rhythm</h2>
        <p class="section-lead" id="cadenceLead"></p>
      </div>
      <div class="segments" id="cadenceGroup" role="radiogroup" aria-label="Cadence view">
        <span class="indicator" aria-hidden="true"></span>
        <label><input type="radio" name="cadence" value="beads" checked /><span id="cadenceFirstLbl">Reading Beads</span></label>
        <label><input type="radio" name="cadence" value="curve" /><span id="cadenceSecondLbl">Volume Curve</span></label>
        <label><input type="radio" name="cadence" value="formats" /><span>Format Crossover</span></label>
      </div>
    </div>
    <div class="chart-legend" id="cadenceLegend"></div>
    <div class="chart-swipe-hint">Swipe chart horizontally &rarr;</div>
    <div class="chart-wrap" id="cadenceChart"></div>
    <p class="chart-note" id="cadenceNote"></p>
  </section>

  <!-- 04. COVER-ANCHORED EXHIBITION CHRONOSCOPE (STRICTLY 90-DEG VERTICAL STEMS) -->
  <section class="shell" id="sec-chronoscope">
    <div class="section-head">
      <div>
        <div class="eyebrow">04 / Chronoscope</div>
        <h2 id="chronoHeading">Publication era and length</h2>
        <p class="section-lead" id="chronoLead"></p>
      </div>
    </div>
    <div class="chart-legend" id="chronoLegend"></div>
    <div class="chart-swipe-hint">Swipe timeline horizontally &rarr;</div>
    <div class="chart-wrap" id="chronoChart"></div>
    <p class="chart-note" id="chronoNote"></p>
  </section>

  <!-- 05. THEMATIC CONSTELLATION & COMPOSITION (BABEL ASTRONOMICAL PLATE) -->
  <section class="shell" id="sec-constellation">
    <div class="section-head">
      <div>
        <div class="eyebrow">05 / Taxonomy &amp; Links</div>
        <h2 id="constHeading">Thematic constellation</h2>
        <p class="section-lead">Star size tracks books per shelf; curved arcs trace co-occurring themes across your library. Drag nodes to explore, hover to isolate links, or click to filter the catalogue.</p>
      </div>
      <div class="segments" id="constModeGroup" role="radiogroup" aria-label="Shelf visualization">
        <span class="indicator" aria-hidden="true"></span>
        <label><input type="radio" name="constMode" value="graph" checked /><span>Constellation</span></label>
        <label><input type="radio" name="constMode" value="bars" /><span>Shelf Bars</span></label>
      </div>
    </div>

    <div class="constellation-split">
      <div id="constStage"></div>
      <div>
        <div class="dist-group" id="langFormatBlock"></div>
        <div class="dist-group" id="translatorBlock"></div>
      </div>
    </div>
  </section>

  <!-- 06. VOICES — FULL AUTHOR PORTRAIT GALLERY (RETURNING PILLARS & DISCOVERIES) -->
  <section class="shell" id="sec-voices">
    <div class="section-head">
      <div>
        <div class="eyebrow">06 / Voices</div>
        <h2 id="voicesHeading">Authors read</h2>
        <p class="section-lead" id="voicesLead"></p>
      </div>
      <div class="segments" id="voicesGroup" role="radiogroup" aria-label="Filter authors">
        <span class="indicator" aria-hidden="true"></span>
        <label><input type="radio" name="voicesFilter" value="all" checked /><span id="vfAll">All</span></label>
        <label><input type="radio" name="voicesFilter" value="returning" /><span id="vfRet">Returning</span></label>
        <label><input type="radio" name="voicesFilter" value="new" /><span id="vfNew">Discoveries</span></label>
      </div>
    </div>
    <div class="voices-grid" id="voicesGrid"></div>
    <div id="voicesMore" style="margin-top:20px;text-align:center;"></div>
  </section>

  <!-- 07. ARCHIVE Q&A & DATA CURIOSITIES (REAL COMPUTED STATS FAQ) -->
  <section class="shell" id="sec-faq">
    <div class="section-head">
      <div>
        <div class="eyebrow">07 / Archive Q&amp;A &amp; Curiosities</div>
        <h2 id="faqHeading">What the data reveals</h2>
        <p class="section-lead">Every answer computed live from your reading archive for the active period. Click any row to expand supporting records.</p>
      </div>
    </div>
    <div class="faq-grid" id="faqGrid"></div>
  </section>

  <!-- 08. TACTILE COVERS CATALOGUE (READABLE HORIZONTAL SWISS SHELF) -->
  <section class="shell" id="sec-shelf">
    <div class="section-head">
      <div>
        <div class="eyebrow">08 / Catalogue</div>
        <h2 id="shelfHeading">The shelf</h2>
      </div>
      <div class="eyebrow" id="shelfCount"></div>
    </div>
    <div class="shelf-controls">
      <div class="shelf-row">
        <input class="text-input" id="shelfSearch" type="search" placeholder="Search title, author, shelf..." aria-label="Search shelf" />
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
          <span class="eyebrow">Sort</span>
          <div class="segments" id="sortGroup" role="radiogroup" aria-label="Sort shelf">
            <span class="indicator" aria-hidden="true"></span>
            <label><input type="radio" name="sort" value="date-desc" checked /><span>Recent</span></label>
            <label><input type="radio" name="sort" value="date-asc" /><span>Chrono</span></label>
            <label><input type="radio" name="sort" value="pages-desc" /><span>Longest</span></label>
            <label><input type="radio" name="sort" value="year-asc" /><span>Oldest</span></label>
          </div>
        </div>
      </div>
      <div class="shelf-toggles">
        <div class="segments" id="medGroup" role="radiogroup" aria-label="Filter by medium">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="medium" value="all" checked /><span>All media</span></label>
          <label><input type="radio" name="medium" value="prose" /><span>Prose</span></label>
          <label><input type="radio" name="medium" value="visual" /><span>Visual</span></label>
        </div>
        <div class="segments" id="langGroup" role="radiogroup" aria-label="Filter by language">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="lang" value="all" checked /><span>EN + ES</span></label>
          <label><input type="radio" name="lang" value="English" /><span>English</span></label>
          <label><input type="radio" name="lang" value="Spanish" /><span>Spanish</span></label>
        </div>
        <div class="segments" id="fmtGroup" role="radiogroup" aria-label="Filter by format">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="format" value="all" checked /><span>All formats</span></label>
          <label><input type="radio" name="format" value="physical" /><span>Physical</span></label>
          <label><input type="radio" name="format" value="virtual" /><span>Virtual</span></label>
          <label><input type="radio" name="format" value="audiobook" /><span>Audio</span></label>
        </div>
        <span id="activeFilterWrap"></span>
      </div>
    </div>
    <div class="shelf" id="shelfGrid"></div>
    <div class="shelf-more" id="shelfMore"></div>
  </section>

  <!-- 09. NIGHTSTAND -->
  <section class="shell" id="sec-nightstand">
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
  <span>Sapientia Library Archive &middot; <a href="index.html" style="color:var(--ink-secondary);">Switch to Classic</a></span>
</footer>

<!-- Floating Bottom Frosted-Limestone Timeline Scrubber Dock -->
<nav class="floating-dock" aria-label="Reading period timeline">
  <div class="dock-readout">
    <div class="dock-year" id="dockYear">2026</div>
    <div class="dock-stat" id="dockStat">43b &middot; 13,555p</div>
  </div>
  <div class="scrubber" id="periodSlider" role="slider" tabindex="0" aria-label="Drag or click to scrub reading period"></div>
  <div class="dock-actions">
    <button class="btn-quiet" id="dockTop" type="button" title="Scroll to top" style="padding:5px 10px;">&uarr;</button>
  </div>
</nav>

<div class="sr-only" id="liveStatus" aria-live="polite"></div>
<div class="tooltip" id="tooltip" role="tooltip"></div>

<dialog id="dossier" class="drawer" aria-labelledby="dossierTitle">
  <div class="drawer-top">
    <span class="eyebrow" id="dossierKicker">Bibliographic dossier</span>
    <form method="dialog"><button class="btn-quiet" aria-label="Close dossier">Close</button></form>
  </div>
  <div id="dossierContent"></div>
</dialog>

<dialog id="recapDialog" aria-labelledby="recapTitle">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
    <span class="eyebrow" id="recapEyebrow">Period recap</span>
    <form method="dialog"><button class="btn-quiet" aria-label="Close recap">Close</button></form>
  </div>
  <div class="recap-progress" id="recapProgress"></div>
  <div class="recap-stage" id="recapStage"></div>
  <div class="recap-foot">
    <button class="btn-quiet" id="recapPrev" type="button">&larr; Previous</button>
    <span class="meta" id="recapCount"></span>
    <button class="btn-quiet" id="recapNext" type="button">Next &rarr;</button>
  </div>
</dialog>

<dialog id="posterDialog" aria-labelledby="posterTitle" style="max-width:480px;">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap;">
    <span class="eyebrow" id="posterTitle">1080 &times; 1350 Share Poster</span>
    <div style="display:flex;align-items:center;gap:8px;">
      <div class="segments" id="posterThemeGroup" role="radiogroup" aria-label="Poster finish">
        <span class="indicator" aria-hidden="true"></span>
        <label><input type="radio" name="posterTheme" value="light" checked /><span>Limestone</span></label>
        <label><input type="radio" name="posterTheme" value="dark" /><span>Copperplate</span></label>
      </div>
      <form method="dialog"><button class="btn-quiet" aria-label="Close export">Close</button></form>
    </div>
  </div>
  <canvas id="posterCanvas" width="1080" height="1350" style="width:100%;max-width:360px;margin:0 auto 16px;display:block;border:1px solid var(--hairline);border-radius:var(--radius-sm);box-shadow:0 12px 30px rgb(28 24 19 / .12);"></canvas>
  <div style="display:flex;justify-content:center;gap:10px;">
    <button class="btn-primary" id="downloadPoster" type="button">&darr; Download PNG</button>
  </div>
</dialog>

<script>
const DATA = {json_blob};
const ALL_BOOKS = DATA.books;
const BOOK_BY_ID = Object.fromEntries(ALL_BOOKS.map(b => [b.id, b]));
const AUTHOR_BY_NAME = Object.fromEntries(DATA.authors.map(a => [a.name, a]));
const YEARS_ASC = [...DATA.meta.years].sort((a, b) => a - b);
const PERIODS = ["all", ...YEARS_ASC.map(String)];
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
let mapMode = "globe";
let cadenceMode = "beads";
let constMode = "graph";
let voicesFilter = "all";
let posterFinish = "light";
let voicesLimit = 36;
let selectedCountry = null;
let countriesExpanded = false;
let shelfTag = "";
let activeWave = null; // {{ title, start, end }}
let shelfLimit = 48;
let filterMedium = "all";
let filterLang = "all";
let filterFormat = "all";
let sortBy = "date-desc";

try {{
  const savedPeriod = localStorage.getItem("reading-period-studio");
  if (savedPeriod && PERIODS.includes(savedPeriod)) currentPeriod = savedPeriod;
}} catch {{}}

// Lazy external script loader (works identically on GitHub Pages HTTPS and offline file://)
const _lazyLoads = new Map();
function loadLazyScript(src) {{
  if (_lazyLoads.has(src)) return _lazyLoads.get(src);
  const p = new Promise(res => {{
    const s = document.createElement("script");
    s.src = src;
    s.async = true;
    s.onload = () => res(true);
    s.onerror = () => res(false);
    document.head.appendChild(s);
  }});
  _lazyLoads.set(src, p);
  return p;
}}

// ============================================================================
// 6-PLATE SECTION-ANCHORED PIRANESI BACKDROP (LAZY PER CHAPTER, ZERO JITTER)
// ============================================================================
function initPiranesiBackdrop() {{
  const p = DATA.babel_plates || {{}};
  const bd = document.getElementById("piranesiBackdrop");
  const chapterSpecs = [
    {{ key: "horizon",      startId: null,                peak: 0.20 }},
    {{ key: "observatory",  startId: "sec-atlas",         peak: 0.16 }},
    {{ key: "chasm",        startId: "sec-cadence",       peak: 0.13 }},
    {{ key: "bridges",      startId: "sec-constellation", peak: 0.15 }},
    {{ key: "stair_mirror", startId: "sec-voices",        peak: 0.18 }},
    {{ key: "atrium",       startId: "sec-shelf",         peak: 0.16 }},
  ];
  const layers = [];
  chapterSpecs.forEach((spec, idx) => {{
    const obj = p[spec.key];
    if (!obj || !obj.full) return;
    const div = document.createElement("div");
    div.className = "piranesi-layer";
    div.dataset.plate = spec.key;
    const img = document.createElement("img");
    img.alt = "";
    img.decoding = "async";
    if (idx === 0) img.src = obj.full;
    else img.dataset.src = obj.full;
    div.appendChild(img);
    bd.appendChild(div);
    layers.push({{ ...spec, el: div, img }});
  }});

  let activeIdx = -1;
  let ticking = false;

  function hydrate(i) {{
    const l = layers[i];
    if (l && l.img.dataset.src) {{
      l.img.src = l.img.dataset.src;
      delete l.img.dataset.src;
    }}
  }}

  function pickActiveChapter() {{
    ticking = false;
    const triggerY = window.innerHeight * 0.45;
    let nextIdx = 0;
    for (let i = 1; i < layers.length; i++) {{
      const el = layers[i].startId ? document.getElementById(layers[i].startId) : null;
      if (el && el.getBoundingClientRect().top <= triggerY) nextIdx = i;
    }}
    if (nextIdx === activeIdx) return;
    activeIdx = nextIdx;
    hydrate(activeIdx);
    hydrate(activeIdx + 1);
    hydrate(activeIdx - 1);
    layers.forEach((l, i) => {{
      l.el.style.opacity = i === activeIdx ? String(l.peak) : "0";
    }});
  }}

  window.addEventListener("scroll", () => {{
    if (!ticking) {{ ticking = true; requestAnimationFrame(pickActiveChapter); }}
  }}, {{ passive: true }});
  window.addEventListener("resize", pickActiveChapter, {{ passive: true }});
  window._refreshPiranesi = () => {{ activeIdx = -1; pickActiveChapter(); }};
  pickActiveChapter();
}}

// ============================================================================
// MASKED ODOMETER ROLLING COUNTERS
// ============================================================================
function renderOdometer(el, val) {{
  const str = fmt(val);
  if (el.dataset.val === str) return;
  el.dataset.val = str;
  const anim = canAnimate();
  const chars = [...str];
  const existingCols = [...el.children];
  const sameShape = existingCols.length === chars.length && chars.every((ch, i) => (
    /\\d/.test(ch) ? existingCols[i].classList.contains("odo-col") : existingCols[i].textContent === ch
  ));
  if (!sameShape) {{
    el.innerHTML = chars.map(ch => /\\d/.test(ch)
      ? `<span class="odo-col"><span class="odo-reel" style="transform:translateY(${{-Number(ch) * 10}}%)"><span>0</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span></span></span>`
      : `<span class="odo-sep">${{ch}}</span>`).join("");
    if (anim) el.animate([{{ opacity: .45, transform: "translateY(4px)" }}, {{ opacity: 1, transform: "translateY(0)" }}], {{ duration: 220, easing: "cubic-bezier(.23, 1, .32, 1)" }});
    return;
  }}
  chars.forEach((ch, i) => {{
    if (/\\d/.test(ch)) {{
      const reel = existingCols[i].querySelector(".odo-reel");
      if (reel) {{ reel.style.transitionDelay = anim ? `${{i * 22}}ms` : "0ms"; reel.style.transform = `translateY(${{-Number(ch) * 10}}%)`; }}
    }}
  }});
}}

// Tooltip & Tactile 3D Book Tilt (suppress floating hover tooltips on touch-only devices)
const tipEl = document.getElementById("tooltip");
const hasFineHover = matchMedia("(hover: hover) and (pointer: fine)");
function showTip(evt, html) {{ if (!hasFineHover.matches) return; tipEl.innerHTML = html; tipEl.setAttribute("data-open", ""); moveTip(evt); }}
function moveTip(evt) {{
  const pad = 14;
  let x = evt.clientX + pad, y = evt.clientY + pad;
  const r = tipEl.getBoundingClientRect();
  if (x + r.width > window.innerWidth - 10) x = evt.clientX - r.width - pad;
  if (y + r.height > window.innerHeight - 10) y = evt.clientY - r.height - pad;
  tipEl.style.left = Math.max(8, x) + "px"; tipEl.style.top = Math.max(8, y) + "px";
}}
function hideTip() {{ tipEl.removeAttribute("data-open"); }}

function bindBookTilt(container) {{
  if (reducedMotion.matches || !matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  container.querySelectorAll(".tactile-book").forEach(card => {{
    const obj = card.querySelector(".book-object");
    if (!obj) return;
    card.addEventListener("pointermove", e => {{
      const r = card.getBoundingClientRect();
      const nx = ((e.clientX - r.left) / Math.max(1, r.width)) - 0.5;
      const ny = ((e.clientY - r.top) / Math.max(1, r.height)) - 0.5;
      obj.style.transform = `translateY(-4px) rotateY(${{(nx * 10).toFixed(2)}}deg) rotateX(${{(-ny * 7).toFixed(2)}}deg)`;
    }});
    card.addEventListener("pointerleave", () => {{ obj.style.transform = ""; }});
  }});
}}

// ============================================================================
// FLOATING BOTTOM TIMELINE SCRUBBER SLIDER
// ============================================================================
let snapSliderThumb = () => {{}};
function initPeriodSlider() {{
  const scrubber = document.getElementById("periodSlider");
  const maxIdx = Math.max(1, PERIODS.length - 1);
  const pctOf = idx => (idx / maxIdx) * 100;
  scrubber.innerHTML = `
    <div class="scrubber-inner">
      <div class="scrubber-rail">
        <div class="scrubber-track"></div><div class="scrubber-fill"></div>
        ${{PERIODS.map((val, i) => `<span class="scrubber-tick" data-idx="${{i}}" style="left:${{pctOf(i).toFixed(4)}}%"></span>`).join("")}}
        <div class="scrubber-thumb"></div>
      </div>
      <div class="scrubber-labels">
        ${{PERIODS.map((val, i) => `<button class="scrubber-lbl" type="button" data-val="${{val}}" data-idx="${{i}}" style="left:${{pctOf(i).toFixed(4)}}%" aria-current="${{val === currentPeriod}}"><span class="yr-full">${{val === "all" ? "All" : val}}</span><span class="yr-short">${{val === "all" ? "All" : "'" + val.slice(2)}}</span></button>`).join("")}}
      </div>
    </div>
  `;
  const rail = scrubber.querySelector(".scrubber-rail"), fill = scrubber.querySelector(".scrubber-fill"), thumb = scrubber.querySelector(".scrubber-thumb");
  const ticks = [...scrubber.querySelectorAll(".scrubber-tick")], labels = [...scrubber.querySelectorAll(".scrubber-lbl")];
  scrubber.setAttribute("aria-valuemin", "0"); scrubber.setAttribute("aria-valuemax", String(maxIdx));

  function paintThumb(pct, activeIdx, animate = false) {{
    scrubber.toggleAttribute("data-motion", animate && canAnimate());
    const p = `${{pct.toFixed(4)}}%`;
    thumb.style.left = p; fill.style.width = p;
    ticks.forEach((t, i) => t.setAttribute("data-passed", String(i <= activeIdx)));
    labels.forEach((l, i) => l.setAttribute("aria-current", String(i === activeIdx)));
    scrubber.setAttribute("aria-valuenow", String(activeIdx));
    scrubber.setAttribute("aria-valuetext", PERIODS[activeIdx] === "all" ? "All time" : PERIODS[activeIdx]);
  }}
  const positionThumbToStop = (val, anim = false) => {{ const idx = Math.max(0, PERIODS.indexOf(val)); paintThumb(pctOf(idx), idx, anim); }};
  snapSliderThumb = positionThumbToStop;

  let pendingRaf = null;
  function resetPeriodState(val) {{
    currentPeriod = val; selectedCountry = null; countriesExpanded = false; shelfTag = ""; activeWave = null; shelfLimit = 48; voicesLimit = 36;
    try {{ localStorage.setItem("reading-period-studio", val); }} catch {{}}
  }}
  function commitPeriod(val) {{
    if (val === currentPeriod) return;
    resetPeriodState(val);
    if (pendingRaf) cancelAnimationFrame(pendingRaf);
    pendingRaf = requestAnimationFrame(() => {{ pendingRaf = null; renderAll(); }});
  }}
  function setPeriod(val, animate = true) {{
    positionThumbToStop(val, animate);
    if (val !== currentPeriod) {{ resetPeriodState(val); renderAll(); }}
  }}
  const fracFromX = x => {{ const r = rail.getBoundingClientRect(); return Math.max(0, Math.min(1, (x - r.left) / Math.max(1, r.width))); }};

  let dragging = false;
  rail.addEventListener("pointerdown", e => {{
    if (e.button !== 0) return;
    dragging = true; scrubber.classList.add("dragging"); rail.setPointerCapture(e.pointerId);
    const f = fracFromX(e.clientX), i = Math.round(f * maxIdx); paintThumb(f * 100, i, false); commitPeriod(PERIODS[i]);
  }});
  rail.addEventListener("pointermove", e => {{
    if (!dragging) return;
    const f = fracFromX(e.clientX), i = Math.round(f * maxIdx); paintThumb(f * 100, i, false); commitPeriod(PERIODS[i]);
  }});
  function endDrag(e) {{
    if (!dragging) return;
    dragging = false; scrubber.classList.remove("dragging");
    if (rail.hasPointerCapture(e.pointerId)) rail.releasePointerCapture(e.pointerId);
    positionThumbToStop(currentPeriod, true);
  }}
  rail.addEventListener("pointerup", endDrag); rail.addEventListener("pointercancel", endDrag);
  labels.forEach(btn => btn.addEventListener("click", () => setPeriod(btn.dataset.val, true)));
  scrubber.addEventListener("keydown", e => {{
    const idx = PERIODS.indexOf(currentPeriod);
    if (e.key === "ArrowRight" || e.key === "ArrowUp") {{ e.preventDefault(); setPeriod(PERIODS[Math.min(maxIdx, idx + 1)], false); }}
    else if (e.key === "ArrowLeft" || e.key === "ArrowDown") {{ e.preventDefault(); setPeriod(PERIODS[Math.max(0, idx - 1)], false); }}
    else if (e.key === "Home") {{ e.preventDefault(); setPeriod(PERIODS[0], false); }}
    else if (e.key === "End") {{ e.preventDefault(); setPeriod(PERIODS[maxIdx], false); }}
  }});
  document.getElementById("dockTop").addEventListener("click", () => window.scrollTo({{ top: 0, behavior: canAnimate() ? "smooth" : "instant" }}));
  positionThumbToStop(currentPeriod, false);
  window.selectPeriod = val => setPeriod(val, true);
}}

// Sliding Segmented Toggles
const segUpdaters = [];
function initSegmentedToggles() {{
  document.querySelectorAll(".segments").forEach(group => {{
    const ind = group.querySelector(".indicator");
    function pos(anim = false) {{
      const sel = group.querySelector(":checked")?.closest("label");
      if (!sel || !ind || sel.offsetWidth === 0) return;
      group.toggleAttribute("data-motion", anim && canAnimate());
      ind.style.width = `${{sel.offsetWidth}}px`;
      ind.style.transform = `translateX(${{sel.offsetLeft}}px)`;
    }}
    segUpdaters.push(pos);
    group.addEventListener("change", ({{ target }}) => {{
      const {{ name, value }} = target;
      if (name === "mapMode") {{ mapMode = value; renderAtlas(getPeriodView()); }}
      else if (name === "cadence") {{ cadenceMode = value; renderCadence(getPeriodView()); }}
      else if (name === "constMode") {{ constMode = value; renderConstellation(getPeriodView()); }}
      else if (name === "voicesFilter") {{ voicesFilter = value; voicesLimit = 36; renderVoices(getPeriodView()); }}
      else if (name === "posterTheme") {{ posterFinish = value; drawPoster(getPeriodView()); }}
      else if (name === "medium") {{ filterMedium = value; shelfLimit = 48; renderShelf(getPeriodView()); }}
      else if (name === "lang") {{ filterLang = value; shelfLimit = 48; renderShelf(getPeriodView()); }}
      else if (name === "format") {{ filterFormat = value; shelfLimit = 48; renderShelf(getPeriodView()); }}
      else if (name === "sort") {{ sortBy = value; renderShelf(getPeriodView()); }}
      pos(true);
    }});
    const ro = new ResizeObserver(() => pos(false));
    group.querySelectorAll("label").forEach(l => ro.observe(l));
    pos(false);
  }});
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => segUpdaters.forEach(fn => fn(false)));
}}

const WEEKDAYS_JS = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
function booksForYear(yr) {{
  const out = [];
  ALL_BOOKS.forEach(b => {{
    if (b.year === yr) out.push(b);
    (b.reread_dates || []).forEach((rd, idx) => {{
      if (Number(rd.slice(0, 4)) === yr) {{
        const d = new Date(rd + "T00:00:00");
        out.push({{
          ...b,
          date_read: rd,
          year: yr,
          month: Number(rd.slice(5, 7)),
          weekday: WEEKDAYS_JS[d.getDay()],
          is_reread: true,
          first_read_date: b.date_read,
          reread_span: (b.reread_spans || [])[idx] || rd,
        }});
      }}
    }});
  }});
  return out.sort((a, b) => a.date_read.localeCompare(b.date_read) || a.id - b.id);
}}

// Period View Model (includes dated re-reads in their re-read year!)
function getPeriodView() {{
  const isAll = currentPeriod === "all", yr = isAll ? null : Number(currentPeriod);
  const books = isAll ? ALL_BOOKS : booksForYear(yr);
  const rereadCount = isAll
    ? ALL_BOOKS.reduce((a, b) => a + Math.max(0, (b.read_count || 1) - 1), 0)
    : books.filter(b => b.is_reread).length;
  const prevBooks = (!isAll && YEARS_ASC.includes(yr - 1)) ? booksForYear(yr - 1) : null;
  const pages = books.reduce((a, b) => a + b.pages, 0);
  const prevPages = prevBooks ? prevBooks.reduce((a, b) => a + b.pages, 0) : null;

  const authorMap = new Map();
  books.forEach(b => b.authors.forEach(an => {{
    if (!authorMap.has(an)) authorMap.set(an, {{ name: an, books: [], pages: 0 }});
    const e = authorMap.get(an); e.books.push(b); e.pages += b.pages;
  }}));
  const authors = [...authorMap.values()].map(a => {{
    const meta = AUTHOR_BY_NAME[a.name] || {{}};
    return {{ ...a, meta, isNew: !isAll && meta.first_read_year === yr, count: a.books.length }};
  }}).sort((a, b) => b.count - a.count || b.pages - a.pages || a.name.localeCompare(b.name));

  const countryMap = new Map();
  books.forEach(b => b.countries.forEach(c => {{
    if (!DATA.countries_geo[c]) return;
    if (!countryMap.has(c)) countryMap.set(c, {{ country: c, geo: DATA.countries_geo[c], books: [], authors: new Set(), pages: 0 }});
    const e = countryMap.get(c); e.books.push(b); e.pages += b.pages;
    b.authors.forEach(an => {{ if (AUTHOR_BY_NAME[an]?.country === c) e.authors.add(an); }});
  }}));
  const countries = [...countryMap.values()].map(c => ({{ ...c, count: c.books.length, authorList: [...c.authors] }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages || a.country.localeCompare(b.country));

  const shelfMap = new Map();
  books.forEach(b => new Set(b.shelves).forEach(s => {{
    if (!shelfMap.has(s)) shelfMap.set(s, {{ shelf: s, count: 0, pages: 0 }});
    const e = shelfMap.get(s); e.count += 1; e.pages += b.pages;
  }}));
  const shelves = [...shelfMap.values()].sort((a, b) => b.count - a.count || b.pages - a.pages);

    const transMap = new Map();
  books.forEach(b => (b.translators || []).forEach(t => {{
    if (!transMap.has(t)) transMap.set(t, {{ name: t, books: [], pages: 0 }});
    const e = transMap.get(t); e.books.push(b); e.pages += b.pages;
  }}));
  const translators = [...transMap.values()].sort((a, b) => b.books.length - a.books.length || b.pages - a.pages);

  const rated = books.filter(b => b.rating != null);
  const avgRating = rated.length ? (rated.reduce((a, b) => a + b.rating, 0) / rated.length).toFixed(2) : null;
  return {{ isAll, yr, books, rereadCount, prevBooks, pages, prevPages, authors, countries, shelves, translators, rated, avgRating }};
}}

// HERO & KPIs
function renderHeroAndKPIs(v) {{
  document.getElementById("brandMeta").textContent = `${{DATA.meta.read_books_count}} volumes · ${{FIRST_YEAR}}–${{LATEST_YEAR}}`;
  document.getElementById("dockYear").textContent = v.isAll ? "All time" : String(v.yr);
  document.getElementById("dockStat").textContent = `${{fmt(v.books.length)}}b · ${{fmt(v.pages)}}p`;
  document.getElementById("heroEyebrow").textContent = v.isAll ? `SAPIENTIA LIBRARY · ${{YEARS_ASC.length}} TRACKED YEARS` : `SAPIENTIA LIBRARY · ANNUAL MONOGRAPH`;
  document.getElementById("heroYearNum").textContent = v.isAll ? `${{FIRST_YEAR}}–${{String(LATEST_YEAR).slice(2)}}` : String(v.yr);
  document.getElementById("heroTitle").textContent = v.isAll ? "A decade in books." : "Your year in books.";

  const datedPub = v.books.filter(b => b.original_publish_year != null);
  const oldest = datedPub.length ? datedPub.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b) : null;
  const newest = datedPub.length ? datedPub.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b) : null;
  const spanStr = oldest && newest ? `spanning ${{fmtYr(oldest.original_publish_year)}} to ${{fmtYr(newest.original_publish_year)}}` : "";
  const proseN = v.books.filter(b => b.broad_medium === "prose").length, visN = v.books.length - proseN;
  const virtPct = v.books.length ? Math.round(100 * v.books.filter(b => b.format === "virtual").length / v.books.length) : 0;
  document.getElementById("heroLead").textContent = v.isAll
    ? `${{fmt(v.books.length)}} finished volumes across ${{YEARS_ASC.length}} years—${{fmt(v.pages)}} pages, ${{v.authors.length}} authors, and ${{v.countries.length}} countries, ${{spanStr}}.`
    : `${{fmt(v.books.length)}} volumes (${{proseN}} prose, ${{visN}} visual) and ${{fmt(v.pages)}} pages${{spanStr ? ", " + spanStr : ""}}. Virtual format accounted for ${{virtPct}}% of your reading.`;

  const picks = [], usedAuth = new Set();
  for (const b of [...v.books].sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages)) {{
    const k = b.authors[0] || b.id;
    if (!usedAuth.has(k) && b.cover) {{ picks.push(b); usedAuth.add(k); }}
    if (picks.length === 3) break;
  }}
  const hc = document.getElementById("heroCovers");
  hc.innerHTML = picks.map(b => `
    <button class="tactile-book" type="button" data-book-id="${{b.id}}">
      <span class="book-object"><span class="book-shell"><img src="${{b.cover}}" alt="${{esc(b.short_title)}}" /></span></span>
      <span class="hero-cover-cap">${{esc(b.short_title)}}</span>
    </button>
  `).join("");
  hc.querySelectorAll(".tactile-book").forEach(btn => btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn)));
  bindBookTilt(hc);

  renderOdometer(document.getElementById("kBooks"), v.books.length);
  renderOdometer(document.getElementById("kPages"), v.pages);
  renderOdometer(document.getElementById("kAuthors"), v.authors.length);
  renderOdometer(document.getElementById("kCountries"), v.countries.length);
  if (!v.isAll && v.prevBooks && v.prevBooks.length > 0) {{
    const dB = Math.round(100 * (v.books.length - v.prevBooks.length) / v.prevBooks.length);
    const dP = Math.round(100 * (v.pages - v.prevPages) / v.prevPages);
    const rrNote = v.rereadCount ? ` · ${{v.rereadCount}} re-read` : "";
    document.getElementById("kBooksSub").textContent = `${{dB >= 0 ? "+" : ""}}${{dB}}% vs ${{v.yr - 1}} (${{v.prevBooks.length}})${{rrNote}}`;
    document.getElementById("kPagesSub").textContent = `${{dP >= 0 ? "+" : ""}}${{dP}}% · avg ${{Math.round(v.pages / Math.max(1, v.books.length))}}p/book`;
  }} else {{
    const allRr = v.isAll && v.rereadCount ? ` · ${{fmt(v.books.length + v.rereadCount)}} total reads` : "";
    document.getElementById("kBooksSub").textContent = v.isAll ? `${{YEARS_ASC.length}} active years${{allRr}}` : (v.avgRating ? `${{v.avgRating}} avg rating` : "—");
    document.getElementById("kPagesSub").textContent = `avg ${{fmt(Math.round(v.pages / Math.max(1, v.books.length)))}} pages / book`;
  }}
  const newAuth = v.authors.filter(a => a.isNew).length;
  document.getElementById("kAuthorsSub").textContent = v.isAll ? `${{v.avgRating ? v.avgRating + " all-time avg" : ""}}` : `${{newAuth}} first-time (${{v.authors.length ? Math.round(100 * newAuth / v.authors.length) : 0}}%)`;
  const continents = new Set(v.countries.map(c => c.geo.continent)).size;
  document.getElementById("kCountriesSub").textContent = `${{continents}} continent${{continents === 1 ? "" : "s"}}`;
}}

// ============================================================================
// 01. TITLE-FIRST NARRATIVE READING WAVES
// ============================================================================
function renderWaves(v) {{
  const waves = DATA.reading_waves[currentPeriod] || [];
  const grid = document.getElementById("wavesGrid");
  document.getElementById("wavesHeading").textContent = v.isAll ? "How your reading evolved (2016–2026)" : `The waves of ${{v.yr}}`;
  grid.style.setProperty("--wave-cols", String(Math.min(5, Math.max(1, waves.length))));

  grid.innerHTML = waves.map((w, idx) => {{
    const bs = v.books.filter(b => b.date_read >= w.start && b.date_read <= w.end);
    const pg = bs.reduce((a, b) => a + b.pages, 0);
    const covs = [], seenA = new Set();
    for (const b of [...bs].sort((a, b) => b.pages - a.pages)) {{
      const k = b.authors[0] || b.id;
      if (!seenA.has(k) && b.thumb) {{ covs.push(b); seenA.add(k); }}
      if (covs.length === 5) break;
    }}
    while (covs.length < 5 && covs.length < bs.length) {{
      const nxt = bs.find(b => !covs.includes(b) && b.thumb);
      if (!nxt) break;
      covs.push(nxt);
    }}
    const isAct = activeWave && activeWave.title === w.title;
    return `
      <button class="wave-card" type="button" data-wi="${{idx}}" data-active="${{isAct}}">
        <div>
          <div class="wave-top">
            <span class="eyebrow">ACT ${{w.num}}</span>
            <span class="meta">${{esc(w.range)}}</span>
          </div>
          <div class="wave-title">${{esc(w.title)}}</div>
        </div>
        <div>
          <div class="wave-covers">
            ${{covs.map(b => `<img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" title="${{esc(b.short_title)}}" />`).join("")}}
          </div>
          <div class="wave-foot" style="margin-top:14px;">
            <span>${{bs.length}} book${{bs.length === 1 ? "" : "s"}} &middot; ${{fmt(pg)}}p</span>
            <span style="color:var(--accent);font-weight:500;">${{isAct ? "Clear &times;" : "Filter &rarr;"}}</span>
          </div>
        </div>
      </button>
    `;
  }}).join("");

  grid.querySelectorAll(".wave-card").forEach(btn => {{
    const w = waves[Number(btn.dataset.wi)];
    btn.addEventListener("click", () => {{
      if (activeWave && activeWave.title === w.title) {{
        activeWave = null;
        renderWaves(v);
        renderShelf(v);
      }} else {{
        activeWave = w;
        shelfLimit = 48;
        renderWaves(v);
        renderShelf(v);
        document.getElementById("sec-shelf").scrollIntoView({{ behavior: canAnimate() ? "smooth" : "instant" }});
      }}
    }});
  }});
}}

// ============================================================================
// 02. REAL NATURAL EARTH 110m CARTOGRAPHY — 3D GLOBE & 2D CHOROPLETH
// ============================================================================
const DEG = Math.PI / 180;
const GLOBE_STATE = {{ lon: 115, lat: 30, targetLon: 115, targetLat: 30, dragging: false, animId: null, canvas: null, countryCounts: new Map(), maxC: 1, v: null }};

const WORLD_SUBDIV = DATA.world_110m.map(feat => ({{
  n: feat.n,
  p: feat.p.map(ring => {{
    const out = [];
    for (let i = 0; i < ring.length; i++) {{
      const [lon0, lat0] = ring[i], [lon1, lat1] = ring[(i + 1) % ring.length];
      out.push([lon0 * DEG, lat0 * DEG]);
      const dLon = lon1 - lon0, dLat = lat1 - lat0;
      const steps = Math.max(1, Math.ceil(Math.max(Math.abs(dLon), Math.abs(dLat)) / 6));
      if (steps > 1 && Math.abs(dLon) < 180) {{
        for (let s = 1; s < steps; s++) out.push([(lon0 + dLon * s / steps) * DEG, (lat0 + dLat * s / steps) * DEG]);
      }}
    }}
    return out;
  }}),
}}));

function rotPoint(lon, lat, lon0, lat0) {{
  const dLon = lon - lon0, cLat = Math.cos(lat), sLat = Math.sin(lat), cL0 = Math.cos(lat0), sL0 = Math.sin(lat0), cD = Math.cos(dLon);
  return [cLat * Math.sin(dLon), cL0 * sLat - sL0 * cLat * cD, sL0 * sLat + cL0 * cLat * cD];
}}

function clipRingHemisphere(pts) {{
  let anyPos = false, allPos = true;
  for (let i = 0; i < pts.length; i++) {{ if (pts[i][2] > 0) anyPos = true; else allPos = false; }}
  if (!anyPos) return null;
  if (allPos) return pts;
  const out = [];
  for (let i = 0; i < pts.length; i++) {{
    const a = pts[i], b = pts[(i + 1) % pts.length], inA = a[2] >= 0, inB = b[2] >= 0;
    if (inA && inB) out.push(b);
    else if (inA && !inB) {{
      const t = a[2] / (a[2] - b[2]); let xi = a[0] + t * (b[0] - a[0]), yi = a[1] + t * (b[1] - a[1]); const h = Math.hypot(xi, yi) || 1;
      out.push([xi / h, yi / h, 0, true]);
    }} else if (!inA && inB) {{
      const t = a[2] / (a[2] - b[2]); let xi = a[0] + t * (b[0] - a[0]), yi = a[1] + t * (b[1] - a[1]); const h = Math.hypot(xi, yi) || 1;
      const enter = [xi / h, yi / h, 0, true], prev = out[out.length - 1];
      if (prev && prev[3]) {{
        const a0 = Math.atan2(prev[1], prev[0]), a1 = Math.atan2(enter[1], enter[0]);
        let dA = ((a1 - a0 + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
        const steps = Math.max(1, Math.ceil(Math.abs(dA) / 0.14));
        for (let s = 1; s < steps; s++) {{ const ang = a0 + dA * (s / steps); out.push([Math.cos(ang), Math.sin(ang), 0]); }}
      }}
      out.push(enter, b);
    }}
  }}
  return out.length >= 3 ? out : null;
}}

function toneHex(count, maxC, isSel) {{
  if (isSel) return "#82382F";
  const r = count / Math.max(1, maxC);
  return r >= 0.66 ? "#3F2524" : (r >= 0.35 ? "#704039" : (r >= 0.16 ? "#945B4D" : "#AC7B6B"));
}}

function drawGlobe() {{
  const canvas = GLOBE_STATE.canvas; if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  const size = Math.max(260, Math.round(rect.width || 480));
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  if (canvas.width !== size * dpr || canvas.height !== size * dpr) {{ canvas.width = size * dpr; canvas.height = size * dpr; }}
  const ctx = canvas.getContext("2d");
  ctx.save(); ctx.scale(dpr, dpr); ctx.clearRect(0, 0, size, size);
  const cx = size / 2, cy = size / 2, R = size * 0.445;
  const lon0 = GLOBE_STATE.lon * DEG, lat0 = GLOBE_STATE.lat * DEG;

  const grad = ctx.createRadialGradient(cx - R * 0.28, cy - R * 0.28, R * 0.12, cx, cy, R * 1.05);
  grad.addColorStop(0, "#FBF8F1"); grad.addColorStop(0.75, "#EFEAE0"); grad.addColorStop(1, "#E2DACB");
  ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fillStyle = grad; ctx.fill();
  ctx.strokeStyle = "#B9B0A1"; ctx.lineWidth = 1.1; ctx.stroke();

  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2); ctx.clip();
  ctx.strokeStyle = "rgba(185, 176, 161, 0.38)"; ctx.lineWidth = 0.7;
  for (let latD = -60; latD <= 60; latD += 30) {{
    ctx.beginPath(); let pen = false;
    for (let lonD = -180; lonD <= 180; lonD += 5) {{
      const [x, y, z] = rotPoint(lonD * DEG, latD * DEG, lon0, lat0);
      if (z >= 0) {{ const px = cx + x * R, py = cy - y * R; if (!pen) {{ ctx.moveTo(px, py); pen = true; }} else ctx.lineTo(px, py); }} else pen = false;
    }}
    ctx.stroke();
  }}
  for (let lonD = -150; lonD <= 180; lonD += 30) {{
    ctx.beginPath(); let pen = false;
    for (let latD = -85; latD <= 85; latD += 5) {{
      const [x, y, z] = rotPoint(lonD * DEG, latD * DEG, lon0, lat0);
      if (z >= 0) {{ const px = cx + x * R, py = cy - y * R; if (!pen) {{ ctx.moveTo(px, py); pen = true; }} else ctx.lineTo(px, py); }} else pen = false;
    }}
    ctx.stroke();
  }}
  const counts = GLOBE_STATE.countryCounts, maxC = GLOBE_STATE.maxC;
  for (let f = 0; f < WORLD_SUBDIV.length; f++) {{
    const feat = WORLD_SUBDIV[f], cnt = counts.get(feat.n) || 0, isSel = feat.n === selectedCountry;
    ctx.fillStyle = cnt ? toneHex(cnt, maxC, isSel) : "#E5DFD3";
    ctx.strokeStyle = isSel ? "#1C1B19" : (cnt ? "#F5F1E8" : "#CFC7B9");
    ctx.lineWidth = isSel ? 1.15 : 0.65;
    for (let r = 0; r < feat.p.length; r++) {{
      const ring = feat.p[r], rot = ring.map(([lo, la]) => rotPoint(lo, la, lon0, lat0)), clipped = clipRingHemisphere(rot);
      if (!clipped) continue;
      ctx.beginPath();
      for (let i = 0; i < clipped.length; i++) {{ const px = cx + clipped[i][0] * R, py = cy - clipped[i][1] * R; if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py); }}
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }}
  }}
  if (selectedCountry && DATA.countries_geo[selectedCountry]) {{
    const g = DATA.countries_geo[selectedCountry], [x, y, z] = rotPoint(g.lon * DEG, g.lat * DEG, lon0, lat0);
    if (z > 0.05) {{
      const px = cx + x * R, py = cy - y * R;
      ctx.beginPath(); ctx.arc(px, py, 9, 0, Math.PI * 2); ctx.strokeStyle = "#82382F"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.beginPath(); ctx.arc(px, py, 3.2, 0, Math.PI * 2); ctx.fillStyle = "#FCFAF5"; ctx.fill(); ctx.stroke();
    }}
  }}
  ctx.restore(); ctx.restore();
}}

function animateGlobeTo(lon, lat) {{
  GLOBE_STATE.targetLon = lon; GLOBE_STATE.targetLat = Math.max(-62, Math.min(62, lat));
  if (!canAnimate()) {{ GLOBE_STATE.lon = GLOBE_STATE.targetLon; GLOBE_STATE.lat = GLOBE_STATE.targetLat; drawGlobe(); return; }}
  if (GLOBE_STATE.animId) cancelAnimationFrame(GLOBE_STATE.animId);
  function step() {{
    let dLon = ((GLOBE_STATE.targetLon - GLOBE_STATE.lon + 540) % 360) - 180, dLat = GLOBE_STATE.targetLat - GLOBE_STATE.lat;
    GLOBE_STATE.lon += dLon * 0.14; GLOBE_STATE.lat += dLat * 0.14; drawGlobe();
    if (Math.abs(dLon) > 0.18 || Math.abs(dLat) > 0.18) GLOBE_STATE.animId = requestAnimationFrame(step);
    else {{ GLOBE_STATE.lon = GLOBE_STATE.targetLon; GLOBE_STATE.lat = GLOBE_STATE.targetLat; GLOBE_STATE.animId = null; drawGlobe(); }}
  }}
  GLOBE_STATE.animId = requestAnimationFrame(step);
}}

function pickGlobeCountryAt(clientX, clientY) {{
  const canvas = GLOBE_STATE.canvas, v = GLOBE_STATE.v; if (!canvas || !v) return null;
  const rect = canvas.getBoundingClientRect(), size = rect.width, cx = size / 2, cy = size / 2, R = size * 0.445;
  const lx = (clientX - rect.left - cx) / R, ly = -(clientY - rect.top - cy) / R;
  if (lx * lx + ly * ly > 1) return null;
  const lon0 = GLOBE_STATE.lon * DEG, lat0 = GLOBE_STATE.lat * DEG;
  let best = null, bestD = 0.22;
  v.countries.forEach(c => {{
    const [x, y, z] = rotPoint(c.geo.lon * DEG, c.geo.lat * DEG, lon0, lat0);
    if (z <= 0) return;
    const d = Math.hypot(x - lx, y - ly);
    if (d < bestD) {{ bestD = d; best = c; }}
  }});
  return best;
}}

function projectNaturalEarth(lonDeg, latDeg, W, H) {{
  const lon = lonDeg * DEG, lat = latDeg * DEG, p2 = lat * lat, p4 = p2 * p2;
  const nx = lon * (0.8707 - 0.131979 * p2 - 0.013791 * p4 + 0.003971 * p4 * p2 - 0.001529 * p4 * p4);
  const ny = lat * (1.007226 + 0.015085 * p2 - 0.044475 * p4 + 0.028874 * p4 * p2 - 0.005916 * p4 * p4);
  return [(nx / 2.74 + 1) * 0.5 * W, (1.39 - ny) / 2.40 * H];
}}

function renderAtlas(v) {{
  if (!v.countries.length) {{
    document.getElementById("mapViewport").innerHTML = `<p class="chart-note">No author countries recorded for this period.</p>`;
    document.getElementById("countryLedger").innerHTML = ""; document.getElementById("countryExpand").innerHTML = "";
    document.getElementById("countryOverflowWrap").innerHTML = ""; document.getElementById("countryDetail").innerHTML = "";
    return;
  }}
  if (!selectedCountry || !v.countries.some(c => c.country === selectedCountry)) selectedCountry = v.countries[0].country;
  const continents = new Set(v.countries.map(c => c.geo.continent)).size;
  document.getElementById("atlasHeading").textContent = `${{v.countries.length}} countries across ${{continents}} continent${{continents === 1 ? "" : "s"}}`;
  const unattributed = v.books.filter(b => !b.countries.length).length;
  document.getElementById("atlasLead").textContent = unattributed
    ? `Natural Earth 110m vector borders shaded by author nationality. ${{unattributed}} volume${{unattributed === 1 ? "" : "s"}} lack country metadata in the vault.`
    : "Natural Earth 110m vector borders shaded by author nationality. Drag the 3D globe or toggle to 2D Choropleth.";

  const countMap = new Map(v.countries.map(c => [c.country, c.count])), maxC = v.countries[0].count;
  const cur = v.countries.find(c => c.country === selectedCountry) || v.countries[0];
  const vp = document.getElementById("mapViewport");

  if (mapMode === "globe") {{
    if (!document.getElementById("globeCanvas")) {{
      vp.innerHTML = `<div class="globe-stage"><canvas id="globeCanvas" aria-label="Interactive 3D reading globe"></canvas><div class="map-hint"><span>Drag to rotate globe</span><span>&middot;</span><span>Click any country to focus</span></div></div>`;
      const canvas = document.getElementById("globeCanvas"); GLOBE_STATE.canvas = canvas;
      let startX = 0, startY = 0, startLon = 0, startLat = 0, moved = false;
      canvas.addEventListener("pointerdown", e => {{
        if (e.button !== 0) return;
        if (GLOBE_STATE.animId) {{ cancelAnimationFrame(GLOBE_STATE.animId); GLOBE_STATE.animId = null; }}
        GLOBE_STATE.dragging = true; moved = false; startX = e.clientX; startY = e.clientY; startLon = GLOBE_STATE.lon; startLat = GLOBE_STATE.lat;
        canvas.classList.add("dragging"); canvas.setPointerCapture(e.pointerId);
      }});
      canvas.addEventListener("pointermove", e => {{
        if (GLOBE_STATE.dragging) {{
          const dx = e.clientX - startX, dy = e.clientY - startY;
          if (Math.hypot(dx, dy) > 3) moved = true;
          GLOBE_STATE.lon = startLon - dx * 0.42; GLOBE_STATE.lat = Math.max(-68, Math.min(68, startLat + dy * 0.36));
          drawGlobe(); hideTip(); return;
        }}
        const hit = pickGlobeCountryAt(e.clientX, e.clientY);
        if (hit) {{ canvas.style.cursor = "pointer"; showTip(e, `<strong>${{esc(hit.country)}}</strong><br>${{hit.count}} book${{hit.count===1?"":"s"}} &middot; ${{fmt(hit.pages)}}p`); }}
        else {{ canvas.style.cursor = "grab"; hideTip(); }}
      }});
      const stopDrag = e => {{
        if (!GLOBE_STATE.dragging) return;
        GLOBE_STATE.dragging = false; canvas.classList.remove("dragging");
        if (canvas.hasPointerCapture(e.pointerId)) canvas.releasePointerCapture(e.pointerId);
        if (!moved) {{ const hit = pickGlobeCountryAt(e.clientX, e.clientY); if (hit) {{ selectedCountry = hit.country; renderAtlas(getPeriodView()); }} }}
      }};
      canvas.addEventListener("pointerup", stopDrag); canvas.addEventListener("pointercancel", stopDrag); canvas.addEventListener("mouseleave", hideTip);
      window.addEventListener("resize", () => {{ if (mapMode === "globe") drawGlobe(); }});
    }}
    GLOBE_STATE.countryCounts = countMap; GLOBE_STATE.maxC = maxC; GLOBE_STATE.v = v;
    animateGlobeTo(cur.geo.lon, cur.geo.lat);
  }} else {{
    GLOBE_STATE.canvas = null;
    const W = 760, H = 376;
    let svg = `<svg class="choropleth-svg" viewBox="0 0 ${{W}} ${{H}}">`;
    [-30, 0, 30, 60].forEach(lat => {{
      const pts = []; for (let lon = -180; lon <= 180; lon += 10) pts.push(projectNaturalEarth(lon, lat, W, H).map(n => n.toFixed(1)).join(","));
      svg += `<polyline points="${{pts.join(" ")}}" fill="none" stroke="var(--hairline)" stroke-width="0.6" stroke-dasharray="2,3" />`;
    }});
    DATA.world_110m.forEach(feat => {{
      const cnt = countMap.get(feat.n) || 0, isSel = feat.n === selectedCountry;
      const d = feat.p.map(ring => "M" + ring.map(([lo, la]) => projectNaturalEarth(lo, la, W, H).map(n => n.toFixed(1)).join(",")).join("L") + "Z").join(" ");
      svg += `<path class="ne-country ${{cnt ? "has-books" : ""}}" data-country="${{esc(feat.n)}}" d="${{d}}" fill="${{cnt ? toneHex(cnt, maxC, isSel) : "#EAE4D8"}}" stroke="${{isSel ? "#1C1B19" : (cnt ? "#F5F1E8" : "#D3CBBF")}}" stroke-width="${{isSel ? 1.1 : 0.55}}" />`;
    }});
    svg += `</svg>`;
    vp.innerHTML = svg;
    vp.querySelectorAll(".ne-country.has-books").forEach(el => {{
      const cn = el.dataset.country, cObj = v.countries.find(x => x.country === cn);
      el.addEventListener("mouseenter", e => showTip(e, `<strong>${{esc(cObj.country)}}</strong><br>${{cObj.count}} book${{cObj.count===1?"":"s"}} &middot; ${{cObj.authorList.length}} author${{cObj.authorList.length===1?"":"s"}} &middot; ${{fmt(cObj.pages)}}p`));
      el.addEventListener("mousemove", moveTip); el.addEventListener("mouseleave", hideTip);
      el.addEventListener("click", () => {{ selectedCountry = cn; renderAtlas(v); }});
    }});
  }}

  const topList = v.countries.slice(0, 8), restList = v.countries.slice(8);
  const rowHtml = c => `
    <button class="country-row" type="button" data-country="${{esc(c.country)}}" data-active="${{c.country === selectedCountry}}">
      <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(c.country)}}</span>
      <span class="col-num">${{c.count}}</span>
      <span class="col-num">${{fmt(c.pages)}}</span>
    </button>
  `;
  document.getElementById("countryLedger").innerHTML = topList.map(rowHtml).join("");
  const expBtnWrap = document.getElementById("countryExpand"), overflowWrap = document.getElementById("countryOverflowWrap");
  if (restList.length) {{
    expBtnWrap.innerHTML = `<button class="btn-quiet" type="button" id="toggleCountriesBtn">${{countriesExpanded ? "Collapse full ledger" : `Show all ${{v.countries.length}} countries (+${{restList.length}})`}}</button>`;
    expBtnWrap.querySelector("#toggleCountriesBtn").addEventListener("click", () => {{ countriesExpanded = !countriesExpanded; renderAtlas(v); }});
    if (countriesExpanded) {{
      const mid = Math.ceil(restList.length / 2);
      overflowWrap.innerHTML = `<div class="ledger-expanded-grid"><div><div class="list-head eyebrow"><span>Country</span><span>Books</span><span>Pages</span></div>${{restList.slice(0, mid).map(rowHtml).join("")}}</div><div><div class="list-head eyebrow"><span>Country</span><span>Books</span><span>Pages</span></div>${{restList.slice(mid).map(rowHtml).join("")}}</div></div>`;
    }} else overflowWrap.innerHTML = "";
  }} else {{ expBtnWrap.innerHTML = ""; overflowWrap.innerHTML = ""; }}

  document.querySelectorAll(".country-row").forEach(el => el.addEventListener("click", () => {{ selectedCountry = el.dataset.country; renderAtlas(v); }}));
  document.getElementById("countryDetail").innerHTML = `
    <div>
      <div class="eyebrow">${{esc(cur.geo.continent)}} &middot; Selected origin</div>
      <h3 style="margin-top:4px;">${{esc(cur.country)}} &mdash; ${{cur.count}} book${{cur.count === 1 ? "" : "s"}}, ${{fmt(cur.pages)}} pages</h3>
      <div class="meta" style="margin-top:3px;">${{esc(cur.authorList.slice(0, 8).join(", "))}}${{cur.authorList.length > 8 ? ` + ${{cur.authorList.length - 8}} more` : ""}}</div>
    </div>
    <div class="country-thumbs">${{cur.books.slice(0, 7).map(b => `<button type="button" data-book-id="${{b.id}}" title="${{esc(b.short_title)}}"><img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" /></button>`).join("")}}</div>
  `;
  document.querySelectorAll("#countryDetail button[data-book-id]").forEach(btn => btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn)));
}}

// ============================================================================
// 03. CADENCE — READING BEADS, SMOOTH SPLINE VOLUME CURVE & FORMAT CROSSOVER
// ============================================================================
function smoothPath(pts, minY, maxY) {{
  const n = pts.length;
  if (n < 2) return "";
  const clampY = y => Math.max(minY, Math.min(maxY, y));
  const dx = [], dy = [], m = [];
  for (let i = 0; i < n - 1; i++) {{
    dx.push(pts[i + 1][0] - pts[i][0]);
    dy.push(pts[i + 1][1] - pts[i][1]);
    m.push(dy[i] / (dx[i] || 1));
  }}
  const t = [m[0]];
  for (let i = 1; i < n - 1; i++) t.push(m[i - 1] * m[i] <= 0 ? 0 : (m[i - 1] + m[i]) / 2);
  t.push(m[n - 2]);
  for (let i = 0; i < n - 1; i++) {{
    if (m[i] === 0) {{ t[i] = 0; t[i + 1] = 0; }}
    else {{
      const a = t[i] / m[i], b = t[i + 1] / m[i], h = Math.hypot(a, b);
      if (h > 3) {{ const tau = 3 / h; t[i] *= tau; t[i + 1] *= tau; }}
    }}
  }}
  let d = `M ${{pts[0][0].toFixed(1)}} ${{pts[0][1].toFixed(1)}}`;
  for (let i = 0; i < n - 1; i++) {{
    const s = dx[i] / 3;
    const c1x = pts[i][0] + s, c1y = clampY(pts[i][1] + t[i] * s);
    const c2x = pts[i + 1][0] - s, c2y = clampY(pts[i + 1][1] - t[i + 1] * s);
    d += ` C ${{c1x.toFixed(1)}} ${{c1y.toFixed(1)}}, ${{c2x.toFixed(1)}} ${{c2y.toFixed(1)}}, ${{pts[i + 1][0].toFixed(1)}} ${{pts[i + 1][1].toFixed(1)}}`;
  }}
  return d;
}}

function renderCadence(v) {{
  document.getElementById("cadenceFirstLbl").textContent = v.isAll ? "Decade Pages" : "Reading Beads";
  document.getElementById("cadenceSecondLbl").textContent = v.isAll ? "Books / Year" : "Volume Curve";
  segUpdaters.forEach(fn => fn(false));
  const leg = document.getElementById("cadenceLegend"), stage = document.getElementById("cadenceChart"), note = document.getElementById("cadenceNote");

  const W = 960, H = 286, padL = 52, padR = 24, padT = 48, padB = 34;
  const pW = W - padL - padR, pH = H - padT - padB, baseY = padT + pH;
  const waves = DATA.reading_waves[currentPeriod] || [];

  function actBandsSvg(mode) {{
    if (!waves.length) return "";
    const bandTop = 6, bandH = baseY - bandTop, prefix = v.isAll ? "ERA" : "ACT";
    const t0 = !v.isAll ? new Date(`${{v.yr}}-01-01T00:00:00`).getTime() : 0;
    const t1 = !v.isAll ? new Date(`${{v.yr + 1}}-01-01T00:00:00`).getTime() : 1;
    const bPadL = 26, bPadR = 26, bW = W - bPadL - bPadR;
    const slotW = pW / Math.max(1, rows.length);
    return waves.map((w, wi) => {{
      let bx, bw;
      if (mode === "beads") {{
        const sMs = new Date(w.start + "T00:00:00").getTime();
        const eMs = new Date(w.end + "T00:00:00").getTime() + 86400000;
        const x0 = bPadL + Math.max(0, Math.min(1, (sMs - t0) / (t1 - t0))) * bW;
        const x1 = bPadL + Math.max(0, Math.min(1, (eMs - t0) / (t1 - t0))) * bW;
        bx = x0 + 2; bw = Math.max(8, x1 - x0 - 4);
      }} else if (v.isAll) {{
        const y0 = w.start.slice(0, 4), y1 = w.end.slice(0, 4);
        const idxs = YEARS_ASC.map((y, i) => (String(y) >= y0 && String(y) <= y1 ? i : -1)).filter(i => i >= 0);
        if (!idxs.length) return "";
        bx = padL + idxs[0] * slotW + 2;
        bw = (idxs[idxs.length - 1] - idxs[0] + 1) * slotW - 4;
      }} else {{
        const m0 = Number(w.start.slice(5, 7)) - 1, d0 = Number(w.start.slice(8, 10));
        const m1 = Number(w.end.slice(5, 7)) - 1, d1 = Number(w.end.slice(8, 10));
        const f0 = m0 + (d0 > 10 ? 0.5 : 0), f1 = m1 + (d1 < 20 ? 0.5 : 1);
        bx = padL + f0 * slotW + 2; bw = Math.max(10, (f1 - f0) * slotW - 4);
      }}
      const fill = wi % 2 === 0 ? "rgba(28, 27, 25, 0.032)" : "rgba(130, 56, 47, 0.048)";
      const stroke = wi % 2 === 0 ? "rgba(28, 27, 25, 0.068)" : "rgba(130, 56, 47, 0.11)";
      const lbl = bw >= 56 ? `${{prefix}} ${{w.num}}` : w.num;
      return `<g class="act-band" data-wi="${{wi}}"><rect x="${{bx.toFixed(1)}}" y="${{bandTop}}" width="${{bw.toFixed(1)}}" height="${{bandH.toFixed(1)}}" rx="4" fill="${{fill}}" stroke="${{stroke}}" stroke-width="0.8" /><text class="act-lbl" x="${{(bx + bw / 2).toFixed(1)}}" y="${{bandTop + 15}}" text-anchor="middle">${{lbl}}</text></g>`;
    }}).join("");
  }}
  function wireActBands() {{
    stage.querySelectorAll(".act-band").forEach(g => {{
      const w = waves[Number(g.dataset.wi)];
      if (!w) return;
      const wBooks = v.books.filter(b => b.date_read >= w.start && b.date_read <= w.end);
      const wPages = wBooks.reduce((a, b) => a + b.pages, 0);
      const pref = v.isAll ? "ERA" : "ACT";
      g.addEventListener("mouseenter", e => showTip(e, `<strong>${{pref}} ${{w.num}} &middot; ${{esc(w.title)}}</strong><br><span style="color:var(--ink-secondary);">${{esc(w.range)}}</span><br><span style="color:var(--ink-muted);">${{wBooks.length}} books &middot; ${{fmt(wPages)}}p &middot; Click to filter shelf</span>`));
      g.addEventListener("mousemove", moveTip); g.addEventListener("mouseleave", hideTip);
      g.addEventListener("click", () => {{
        hideTip();
        activeWave = (activeWave && activeWave.title === w.title) ? null : w;
        shelfLimit = 48; renderWaves(v); renderShelf(v);
        document.getElementById("sec-shelf").scrollIntoView({{ behavior: canAnimate() ? "smooth" : "instant" }});
      }});
    }});
  }}

  const mNames = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const rows = v.isAll
    ? YEARS_ASC.map(y => {{
        const bs = booksForYear(y);
        const tot = Math.max(1, bs.length);
        return {{
          label: String(y), year: y, books: bs, count: bs.length,
          pages: bs.reduce((a, b) => a + b.pages, 0),
          proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0),
          visP: bs.filter(b => b.broad_medium === "visual").reduce((a, b) => a + b.pages, 0),
          phys: bs.filter(b => b.format === "physical").length,
          virt: bs.filter(b => b.format === "virtual").length,
          aud: bs.filter(b => b.format === "audiobook").length,
          physPct: Math.round(100 * bs.filter(b => b.format === "physical").length / tot),
          virtPct: Math.round(100 * bs.filter(b => b.format === "virtual").length / tot),
        }};
      }})
    : mNames.map((label, idx) => {{
        const bs = v.books.filter(b => b.month === idx + 1);
        const tot = Math.max(1, bs.length);
        return {{
          label, month: idx + 1, books: bs, count: bs.length,
          pages: bs.reduce((a, b) => a + b.pages, 0),
          proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0),
          visP: bs.filter(b => b.broad_medium === "visual").reduce((a, b) => a + b.pages, 0),
          phys: bs.filter(b => b.format === "physical").length,
          virt: bs.filter(b => b.format === "virtual").length,
          aud: bs.filter(b => b.format === "audiobook").length,
          physPct: bs.length ? Math.round(100 * bs.filter(b => b.format === "physical").length / tot) : 0,
          virtPct: bs.length ? Math.round(100 * bs.filter(b => b.format === "virtual").length / tot) : 0,
        }};
      }});

  // Single-year Mode 1: Daily Reading Beads (solid ink / hollow oxblood ring / solid oxblood — ZERO stripes)
  if (!v.isAll && cadenceMode === "beads") {{
    const activeMo = rows.filter(m => m.count > 0).length;
    const peakM = rows.reduce((a, b) => b.pages > a.pages ? b : a, rows[0]);
    document.getElementById("cadenceHeading").textContent = `Daily reading beads in ${{v.yr}}`;
    document.getElementById("cadenceLead").textContent = `Active in ${{activeMo}} of 12 months. Peak month: ${{peakM.label}} (${{peakM.count}} book${{peakM.count===1?"":"s"}}, ${{fmt(peakM.pages)}} pages).`;
    leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-1)"></span>Prose volume (size = pages)</span><span class="leg-item"><span class="sw-ring"></span>Visual volume</span><span class="leg-item"><span class="sw" style="background:var(--accent)"></span>Multi-year TBR finish</span>`;

    const bPadL = 26, bPadR = 26, bW = W - bPadL - bPadR;
    const t0 = new Date(`${{v.yr}}-01-01T00:00:00`).getTime(), t1 = new Date(`${{v.yr + 1}}-01-01T00:00:00`).getTime();
    const xOf = iso => bPadL + Math.max(0, Math.min(1, (new Date(iso + "T00:00:00").getTime() - t0) / (t1 - t0))) * bW;
    const placed = [];
    [...v.books].sort((a, b) => a.date_read.localeCompare(b.date_read) || b.pages - a.pages).forEach(b => {{
      const x = xOf(b.date_read), r = Math.min(12, Math.max(4.5, 3.2 + Math.sqrt(Math.max(40, b.pages)) * 0.25));
      let y = baseY - 22 - Math.min(124, (b.pages / 1000) * 108);
      for (let tries = 0; tries < 28; tries++) {{
        let hit = false;
        for (const p of placed) if (Math.hypot(x - p.x, y - p.y) < r + p.r + 3.2) {{ hit = true; y = p.y - (r + p.r + 3.4); break; }}
        if (!hit) break;
      }}
      placed.push({{ b, x, y: Math.max(padT + r, y), r }});
    }});
    let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
    svg += actBandsSvg("beads");
    mNames.forEach((ml, i) => {{
      const x = xOf(`${{v.yr}}-${{String(i + 1).padStart(2, "0")}}-01`);
      const nextX = i < 11 ? xOf(`${{v.yr}}-${{String(i + 2).padStart(2, "0")}}-01`) : (W - bPadR);
      svg += `<line class="grid" x1="${{x.toFixed(1)}}" y1="${{padT - 8}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" />`;
      svg += `<text x="${{((x + nextX) / 2).toFixed(1)}}" y="${{H - 10}}" text-anchor="middle">${{ml}}</text>`;
    }});
    svg += `<line class="baseline" x1="${{bPadL}}" y1="${{baseY}}" x2="${{W - bPadR}}" y2="${{baseY}}" />`;
    placed.forEach(({{ b, x, y, r }}) => {{
      const isTbr = !b.added_same_year && b.days_since_added != null && b.days_since_added > 90;
      const isVis = b.broad_medium === "visual";
      const fill = isTbr ? "var(--accent)" : (isVis ? "var(--surface)" : "var(--chart-1)");
      const stroke = isVis && !isTbr ? "var(--accent)" : "var(--bg)";
      const sw = isVis && !isTbr ? 2 : 1.3;
      svg += `<g class="bead-hit" data-id="${{b.id}}"><line x1="${{x.toFixed(1)}}" y1="${{(y + r).toFixed(1)}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline-strong)" stroke-width="1" /><circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{r.toFixed(1)}}" fill="${{fill}}" stroke="${{stroke}}" stroke-width="${{sw}}" /></g>`;
    }});
    svg += `</svg>`;
    stage.innerHTML = svg;
    note.textContent = "Every finished volume plotted on its exact completion day across your narrative acts. Click an act band to filter, or a bead for its dossier.";
    wireActBands();
    stage.querySelectorAll(".bead-hit").forEach(g => {{
      const b = BOOK_BY_ID[Number(g.dataset.id)];
      g.addEventListener("mouseenter", e => showTip(e, `<div class="tip-book">${{b.thumb ? `<img src="${{b.thumb}}" alt="" />` : ""}}<div><strong>${{esc(b.short_title)}}</strong><br><span style="color:var(--ink-secondary);">${{esc(b.authors.join(", "))}}</span><br><span style="color:var(--ink-muted);">${{b.date_read}} &middot; ${{fmt(b.pages)}}p &middot; ${{b.format}}</span></div></div>`));
      g.addEventListener("mousemove", moveTip); g.addEventListener("mouseleave", hideTip);
      g.addEventListener("click", () => {{ hideTip(); openDossier(b.id, g); }});
    }});
    return;
  }}

  const slotW = pW / Math.max(1, rows.length);
  const xAt = i => padL + (i + 0.5) * slotW;

  // Mode 3: Format Crossover (Physical vs Virtual smooth dual trajectory!)
  if (cadenceMode === "formats") {{
    document.getElementById("cadenceHeading").textContent = v.isAll ? "Physical vs. Virtual trajectory (2016–2026)" : `Format split across ${{v.yr}}`;
    const allVirt = v.books.filter(b => b.format === "virtual").length, allPhys = v.books.filter(b => b.format === "physical").length, allTot = Math.max(1, v.books.length);
    const peakV = rows.reduce((a, b) => b.virtPct > a.virtPct ? b : a, rows[0]);
    const peakP = rows.reduce((a, b) => b.physPct > a.physPct ? b : a, rows[0]);
    document.getElementById("cadenceLead").textContent = v.isAll
      ? `Across the decade: ${{Math.round(100 * allVirt / allTot)}}% virtual (${{allVirt}}) vs. ${{Math.round(100 * allPhys / allTot)}}% physical (${{allPhys}}). Peak virtual share in ${{peakV.label}} (${{peakV.virtPct}}%); peak physical share in ${{peakP.label}} (${{peakP.physPct}}%).`
      : `Monthly count of physical, virtual, and audiobook finishes in ${{v.yr}}.`;
    leg.innerHTML = `<span class="leg-item"><span class="sw-line" style="background:var(--chart-1)"></span>Physical ${{v.isAll ? "(% share)" : "(books)"}}</span><span class="leg-item"><span class="sw-line" style="background:var(--accent)"></span>Virtual ${{v.isAll ? "(% share)" : "(books)"}}</span>`;

    const yMax = v.isAll ? 100 : Math.max(4, Math.ceil(Math.max(...rows.map(r => Math.max(r.phys, r.virt))) / 2) * 2);
    const yOf = val => baseY - (val / yMax) * pH;
    const ptsP = rows.map((r, i) => [xAt(i), yOf(v.isAll ? r.physPct : r.phys), r]);
    const ptsV = rows.map((r, i) => [xAt(i), yOf(v.isAll ? r.virtPct : r.virt), r]);
    const dP = smoothPath(ptsP, padT, baseY), dV = smoothPath(ptsV, padT, baseY);
    const areaV = `${{dV}} L ${{ptsV[ptsV.length - 1][0].toFixed(1)}} ${{baseY}} L ${{ptsV[0][0].toFixed(1)}} ${{baseY}} Z`;

    let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
    svg += actBandsSvg("slots");
    for (let i = 0; i <= 4; i++) {{
      const val = Math.round(yMax * i / 4), y = yOf(val);
      svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" /><text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{v.isAll ? val + "%" : val}}</text>`;
    }}
    svg += `<path d="${{areaV}}" fill="var(--accent)" fill-opacity="0.09" />`;
    svg += `<path d="${{dP}}" fill="none" stroke="var(--chart-1)" stroke-width="2" />`;
    svg += `<path d="${{dV}}" fill="none" stroke="var(--accent)" stroke-width="2.2" />`;
    rows.forEach((r, i) => {{
      const x = xAt(i), yp = ptsP[i][1], yv = ptsV[i][1];
      svg += `<g class="bead-hit" data-ri="${{i}}">`;
      svg += `<line x1="${{x.toFixed(1)}}" y1="${{padT}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline)" stroke-dasharray="2,4" />`;
      svg += `<circle cx="${{x.toFixed(1)}}" cy="${{yp.toFixed(1)}}" r="4" fill="var(--chart-1)" stroke="var(--bg)" stroke-width="1.4" />`;
      svg += `<circle cx="${{x.toFixed(1)}}" cy="${{yv.toFixed(1)}}" r="4.4" fill="var(--accent)" stroke="var(--bg)" stroke-width="1.4" />`;
      svg += `<text x="${{x.toFixed(1)}}" y="${{H - 10}}" text-anchor="middle">${{r.label}}</text></g>`;
    }});
    svg += `</svg>`;
    stage.innerHTML = svg;
    note.textContent = v.isAll ? "Hover any era or year to compare physical vs. virtual trajectories; click a year to inspect it." : "Hover any act or month for exact format counts.";
    wireActBands();
    stage.querySelectorAll(".bead-hit").forEach(g => {{
      const r = rows[Number(g.dataset.ri)];
      g.addEventListener("mouseenter", e => showTip(e, `<strong>${{r.label}}</strong><br>Physical: ${{r.phys}} (${{r.physPct}}%)<br>Virtual: ${{r.virt}} (${{r.virtPct}}%)${{r.aud ? `<br>Audio: ${{r.aud}}` : ""}}`));
      g.addEventListener("mousemove", moveTip); g.addEventListener("mouseleave", hideTip);
      if (v.isAll) g.addEventListener("click", () => window.selectPeriod(String(r.year)));
    }});
    return;
  }}

  // Mode 2 (and All-Time Mode 1/2): Monotone Dual-Layer Spline Area Curve framed by Narrative Act / Era Bays
  const isBooksMode = v.isAll && cadenceMode === "curve";
  document.getElementById("cadenceHeading").textContent = isBooksMode
    ? "Books finished per year (2016–2026)"
    : (v.isAll ? "Ten years of reading volume" : `Monthly volume curve in ${{v.yr}}`);
  const peakR = rows.reduce((a, b) => (isBooksMode ? (b.count > a.count) : (b.pages > a.pages)) ? b : a, rows[0]);
  document.getElementById("cadenceLead").textContent = isBooksMode
    ? `Peak count in ${{peakR.label}} (${{peakR.count}} volumes, ${{fmt(peakR.pages)}} pages). Dashed line isolates prose titles.`
    : (v.isAll
      ? `Peak volume in ${{peakR.label}} (${{peakR.count}} books, ${{fmt(peakR.pages)}} pages). 2017 had no recorded finish dates and is omitted rather than interpolated.`
      : `Smooth volume trajectory framed by the reading waves of ${{v.yr}}. Peak month: ${{peakR.label}} (${{fmt(peakR.pages)}} pages across ${{peakR.count}} books).`);
  leg.innerHTML = isBooksMode
    ? `<span class="leg-item"><span class="sw-line" style="background:var(--accent)"></span>Total books finished</span><span class="leg-item"><span class="sw-line" style="background:var(--chart-1)"></span>Prose books only</span>`
    : `<span class="leg-item"><span class="sw-line" style="background:var(--accent)"></span>Total pages (prose + visual)</span><span class="leg-item"><span class="sw-line" style="background:var(--chart-1)"></span>Prose pages only</span>`;

  const valTot = r => isBooksMode ? r.count : r.pages;
  const valProse = r => isBooksMode ? r.books.filter(b => b.broad_medium === "prose").length : r.proseP;
  const maxRaw = Math.max(1, ...rows.map(valTot));
  const stepUnit = isBooksMode ? 20 : (v.isAll ? 10000 : 500);
  const yMax = Math.ceil(maxRaw / stepUnit) * stepUnit;
  const yOf = val => baseY - (val / yMax) * pH;
  const ptsTot = rows.map((r, i) => [xAt(i), yOf(valTot(r)), r]);
  const ptsProse = rows.map((r, i) => [xAt(i), yOf(valProse(r)), r]);
  const dTot = smoothPath(ptsTot, padT, baseY), dProse = smoothPath(ptsProse, padT, baseY);
  const areaTot = `${{dTot}} L ${{ptsTot[ptsTot.length - 1][0].toFixed(1)}} ${{baseY}} L ${{ptsTot[0][0].toFixed(1)}} ${{baseY}} Z`;
  const areaProse = `${{dProse}} L ${{ptsProse[ptsProse.length - 1][0].toFixed(1)}} ${{baseY}} L ${{ptsProse[0][0].toFixed(1)}} ${{baseY}} Z`;

  let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
  svg += actBandsSvg("slots");
  for (let i = 0; i <= 4; i++) {{
    const val = Math.round(yMax * i / 4), y = yOf(val);
    svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" /><text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end">${{!isBooksMode && val >= 1000 ? (val / 1000) + "k" : val}}</text>`;
  }}
  svg += `<path d="${{areaTot}}" fill="var(--accent)" fill-opacity="0.11" />`;
  svg += `<path d="${{areaProse}}" fill="var(--chart-1)" fill-opacity="0.10" />`;
  svg += `<path d="${{dProse}}" fill="none" stroke="var(--chart-1)" stroke-width="1.6" stroke-dasharray="4,3" />`;
  svg += `<path d="${{dTot}}" fill="none" stroke="var(--accent)" stroke-width="2.2" />`;
  ptsTot.forEach(([x, y, r], i) => {{
    const rad = Math.min(9.5, 3.8 + Math.sqrt(r.count) * (v.isAll ? 0.65 : 1.15));
    const lbl = isBooksMode ? String(r.count) : (r.pages >= 1000 ? (r.pages / 1000).toFixed(1) + "k" : (r.pages ? String(r.pages) : ""));
    svg += `<g class="bead-hit" data-ri="${{i}}">`;
    svg += `<line x1="${{x.toFixed(1)}}" y1="${{y.toFixed(1)}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline-strong)" stroke-width="1" />`;
    svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{rad.toFixed(1)}}" fill="var(--surface)" stroke="var(--accent)" stroke-width="2" />`;
    if (lbl) svg += `<text class="val-label" x="${{x.toFixed(1)}}" y="${{(y - rad - 7).toFixed(1)}}" text-anchor="middle">${{lbl}}</text>`;
    svg += `<text x="${{x.toFixed(1)}}" y="${{H - 10}}" text-anchor="middle">${{r.label}}</text></g>`;
  }});
  svg += `</svg>`;
  stage.innerHTML = svg;
  note.textContent = v.isAll
    ? "Background bays mark your five all-time eras. The gap between solid total and dashed prose isolates visual surges in 2021, 2024, and 2026."
    : "Background bays align each reading act with its monthly volume. Hover any act or node; click an act bay to filter the catalogue.";
  wireActBands();
  stage.querySelectorAll(".bead-hit").forEach(g => {{
    const r = rows[Number(g.dataset.ri)];
    g.addEventListener("mouseenter", e => showTip(e, `<strong>${{r.label}}</strong><br>${{r.count}} books · ${{fmt(r.pages)}}p<br>Prose ${{fmt(r.proseP)}}p · Visual ${{fmt(r.visP)}}p`));
    g.addEventListener("mousemove", moveTip); g.addEventListener("mouseleave", hideTip);
    if (v.isAll) g.addEventListener("click", () => window.selectPeriod(String(r.year)));
    else if (r.books.length) g.addEventListener("click", () => openDossier(r.books[0].id, g));
  }});
}}

// ============================================================================
// 04. COVER-ANCHORED EXHIBITION CHRONOSCOPE — STRICTLY 90-DEG VERTICAL STEMS
// ============================================================================
function renderChronoscope(v) {{
  const dated = v.books.filter(b => b.original_publish_year != null);
  const undatedN = v.books.length - dated.length;
  const stage = document.getElementById("chronoChart"), leg = document.getElementById("chronoLegend"), note = document.getElementById("chronoNote");
  leg.innerHTML = `<span class="leg-item"><span class="sw" style="background:var(--chart-1)"></span>Prose &amp; text</span><span class="leg-item"><span class="sw-ring"></span>Visual</span><span class="leg-item"><span class="sw" style="background:var(--accent)"></span>Anchored landmark edition</span>`;
  if (!dated.length) {{ stage.innerHTML = `<p class="chart-note">No publication years recorded for this period.</p>`; note.textContent = ""; return; }}

  const oldest = dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b);
  const newest = dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b);
  const longest = dated.reduce((a, b) => a.pages > b.pages ? a : b);
  document.getElementById("chronoHeading").textContent = `${{fmt(newest.original_publish_year - oldest.original_publish_year)}} years of publication`;
  document.getElementById("chronoLead").textContent = `From ${{oldest.short_title}} (${{fmtYr(oldest.original_publish_year)}}) to ${{newest.short_title}} (${{fmtYr(newest.original_publish_year)}}), plotted against page length.`;

  // Generous side padding so leftmost & rightmost covers sit 100% centered straight above their exact X!
  const W = 960, H = 344, padL = 72, padR = 44, padT = 86, padB = 34;
  const pW = W - padL - padR, pH = H - padT - padB, minY = oldest.original_publish_year;
  const knots = minY < -600
    ? [[-2100,0],[-500,0.14],[500,0.24],[1500,0.36],[1800,0.50],[1900,0.65],[2000,0.85],[2026,1]]
    : (minY < 1400 ? [[-500,0],[1400,0.14],[1600,0.26],[1800,0.40],[1900,0.58],[2000,0.80],[2026,1]] : [[Math.min(1800,minY-20),0],[1900,0.28],[1960,0.52],[2000,0.78],[2026,1]]);
  const xY = yr => {{
    for (let i = 0; i < knots.length - 1; i++) {{
      const [y0,p0] = knots[i], [y1,p1] = knots[i+1];
      if (yr <= y1) return padL + (p0 + Math.max(0,Math.min(1,(yr-y0)/(y1-y0)))*(p1-p0))*pW;
    }}
    return padL + pW;
  }};
  const maxPages = Math.max(600, Math.ceil(Math.max(...dated.map(b => b.pages)) / 250) * 250);
  const yP = p => padT + pH - (p / maxPages) * pH;

  const candidates = [oldest, longest, newest, ...[...dated].sort((a, b) => b.pages - a.pages)];
  const anchors = [];
  for (const b of candidates) {{
    if (!b.thumb || anchors.some(a => a.b.id === b.id)) continue;
    const bx = xY(b.original_publish_year);
    if (anchors.every(a => Math.abs(a.x - bx) >= 120)) anchors.push({{ b, x: bx, y: yP(b.pages) }});
    if (anchors.length === 5) break;
  }}
  anchors.sort((a, b) => a.x - b.x);
  const anchorIds = new Set(anchors.map(a => a.b.id));

  let svg = `<svg class="chart" viewBox="0 0 ${{W}} ${{H}}">`;
  const ticks = minY < -600 ? [[-2000,"2000 BCE"],[-400,"400 BCE"],[1500,"1500"],[1800,"1800"],[1900,"1900"],[2000,"2000"],[2025,"2025"]]
    : (minY < 1400 ? [[-423,"423 BCE"],[1485,"1485"],[1700,"1700"],[1850,"1850"],[1950,"1950"],[2000,"2000"],[2025,"2025"]] : [[1850,"1850"],[1900,"1900"],[1960,"1960"],[2000,"2000"],[2025,"2025"]]);
  ticks.forEach(([yr, lbl]) => {{
    const tx = xY(yr);
    svg += `<line x1="${{tx.toFixed(1)}}" y1="${{padT}}" x2="${{tx.toFixed(1)}}" y2="${{padT + pH}}" stroke="var(--hairline)" stroke-dasharray="2,4" />`;
    svg += `<text x="${{tx.toFixed(1)}}" y="${{H - 10}}" text-anchor="middle">${{lbl}}</text>`;
  }});
  for (let i = 0; i <= 4; i++) {{
    const val = Math.round(maxPages * i / 4), y = yP(val);
    svg += `<line class="${{i === 0 ? "baseline" : "grid"}}" x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" /><text x="${{padL - 10}}" y="${{y + 4}}" text-anchor="end">${{fmt(val)}}p</text>`;
  }}

  // Strictly 90-degree vertical callout stems (x1 === x2, zero slant!)
  const covW = 36, covH = 54, covY = 8;
  anchors.forEach(({{ b, x, y }}) => {{
    const xs = x.toFixed(1);
    svg += `<g class="c-dot" data-id="${{b.id}}" style="cursor:pointer;">`;
    svg += `<line x1="${{xs}}" y1="${{(y - 7).toFixed(1)}}" x2="${{xs}}" y2="${{covY + covH + 18}}" stroke="var(--hairline-strong)" stroke-width="1" />`;
    svg += `<rect x="${{(x - covW/2 - 1).toFixed(1)}}" y="${{covY - 1}}" width="${{covW + 2}}" height="${{covH + 2}}" rx="2" fill="var(--surface)" stroke="var(--hairline-strong)" stroke-width="1" />`;
    svg += `<image href="${{b.thumb}}" x="${{(x - covW/2).toFixed(1)}}" y="${{covY}}" width="${{covW}}" height="${{covH}}" preserveAspectRatio="xMidYMid slice" />`;
    svg += `<text class="val-label" x="${{xs}}" y="${{covY + covH + 14}}" text-anchor="middle" style="font-size:10px;">${{fmtYr(b.original_publish_year)}}</text>`;
    svg += `</g>`;
  }});

  const r = v.isAll ? 4.0 : 5.2;
  dated.forEach(b => {{
    const cx = xY(b.original_publish_year), cy = yP(b.pages);
    const isKey = anchorIds.has(b.id), isVis = b.broad_medium === "visual";
    const fill = isKey ? "var(--accent)" : (isVis ? "var(--surface)" : "var(--chart-1)");
    const stroke = isVis && !isKey ? "var(--accent)" : "var(--bg)";
    svg += `<circle class="c-dot" data-id="${{b.id}}" cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="${{isKey ? r + 1.4 : r}}" fill="${{fill}}" fill-opacity="${{v.isAll ? 0.8 : 0.94}}" stroke="${{stroke}}" stroke-width="${{isVis && !isKey ? 1.8 : 1.2}}" style="cursor:pointer;" />`;
  }});
  svg += `</svg>`;
  stage.innerHTML = svg;
  note.textContent = undatedN ? `Plotted: ${{dated.length}} volumes. Omitted (${{undatedN}} without publication year in archive metadata).` : `All ${{dated.length}} volumes plotted.`;
  stage.querySelectorAll(".c-dot").forEach(el => {{
    const b = BOOK_BY_ID[Number(el.dataset.id)];
    el.addEventListener("mouseenter", e => showTip(e, `<div class="tip-book">${{b.thumb ? `<img src="${{b.thumb}}" alt="" />` : ""}}<div><strong>${{esc(b.short_title)}}</strong><br><span style="color:var(--ink-secondary);">${{esc(b.authors.join(", "))}}</span><br><span style="color:var(--ink-muted);">${{fmtYr(b.original_publish_year)}} &middot; ${{fmt(b.pages)}}p &middot; ${{b.date_read}}</span></div></div>`));
    el.addEventListener("mousemove", moveTip); el.addEventListener("mouseleave", hideTip);
    el.addEventListener("click", () => {{ hideTip(); openDossier(b.id, el); }});
  }});
}}

// ============================================================================
// 05. THEMATIC CONSTELLATION — LUMINOUS BABEL ASTRONOMICAL STAR-CHART PLATE
// ============================================================================
function renderConstellation(v) {{
  const stage = document.getElementById("constStage");
  const topShelves = v.shelves.slice(0, 14);
  document.getElementById("constHeading").textContent = v.isAll
    ? `Thematic constellation (${{v.shelves.length}} shelves)`
    : `${{v.yr}} thematic constellation`;

  if (constMode === "bars") {{
    const maxS = topShelves.length ? topShelves[0].count : 1;
    stage.innerHTML = `<div style="display:flex;flex-direction:column;gap:8px;">${{topShelves.map(s => `
      <button class="rank-row" type="button" data-shelf="${{esc(s.shelf)}}">
        <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(s.shelf)}}</span>
        <span class="rank-track"><span class="rank-fill" style="width:${{(100 * s.count / maxS).toFixed(1)}}%"></span></span>
        <span class="col-num">${{s.count}}</span>
      </button>
    `).join("")}}</div>`;
    stage.querySelectorAll(".rank-row").forEach(btn => btn.addEventListener("click", () => filterShelfByTag(btn.dataset.shelf)));
  }} else if (!topShelves.length) {{
    stage.innerHTML = `<p class="section-lead">No bookshelf tags recorded in this period.</p>`;
  }} else {{
    const isPhone = window.innerWidth <= 640;
    const W = isPhone ? 460 : 720, H = isPhone ? 380 : 440, cx = W / 2, cy = H / 2;
    const rx1 = isPhone ? W * 0.19 : W * 0.21, ry1 = isPhone ? H * 0.21 : H * 0.24;
    const rx2 = isPhone ? W * 0.35 : W * 0.39, ry2 = isPhone ? H * 0.38 : H * 0.40;
    const nodeNames = new Set(topShelves.map(s => s.shelf));
    const maxCnt = topShelves[0].count;
    const edgeMap = new Map();
    v.books.forEach(b => {{
      const tags = [...new Set(b.shelves)].filter(t => nodeNames.has(t)).sort();
      for (let i = 0; i < tags.length; i++) {{
        for (let j = i + 1; j < tags.length; j++) {{
          const k = `${{tags[i]}}|||${{tags[j]}}`;
          edgeMap.set(k, (edgeMap.get(k) || 0) + 1);
        }}
      }}
    }});
    const edges = [...edgeMap.entries()].map(([k, w]) => {{ const [s, t] = k.split("|||"); return {{ s, t, w }}; }});
    const maxW = Math.max(1, ...edges.map(e => e.w));

    // Clean astronomical ring placement: hub at center, 5 inner satellites, remaining on outer orbit
    const nodes = topShelves.map((s, idx) => {{
      const r = Math.round((isPhone ? 5 : 5.5) + Math.sqrt(s.count / maxCnt) * (isPhone ? 6.5 : 7.5));
      const ring = idx === 0 ? 0 : (idx <= 5 ? 1 : 2);
      const ringIdx = ring === 1 ? idx - 1 : idx - 6;
      const ringTot = ring === 1 ? Math.min(5, topShelves.length - 1) : Math.max(1, topShelves.length - 6);
      const ang = ring === 0 ? 0 : (ringIdx / ringTot) * Math.PI * 2 - Math.PI / 2 + (ring === 2 ? 0.34 : 0);
      const radX = ring === 0 ? 0 : (ring === 1 ? rx1 : rx2);
      const radY = ring === 0 ? 0 : (ring === 1 ? ry1 : ry2);
      return {{ id: s.shelf, count: s.count, r, x: cx + Math.cos(ang) * radX, y: cy + Math.sin(ang) * radY }};
    }});
    const byId = Object.fromEntries(nodes.map(n => [n.id, n]));

    stage.innerHTML = `<div class="graph-canvas-box" id="graphBox"><svg class="graph-svg" id="obsGraphSvg" viewBox="0 0 ${{W}} ${{H}}"></svg></div>`;
    const svgEl = document.getElementById("obsGraphSvg");
    const lblFontSize = isPhone ? 12.5 : 11.5;
    const drawGraph = (hoverId = null) => {{
      const nbrs = new Set();
      if (hoverId) {{
        nbrs.add(hoverId);
        edges.forEach(e => {{ if (e.s === hoverId) nbrs.add(e.t); if (e.t === hoverId) nbrs.add(e.s); }});
      }}
      // Delicate celestial astrolabe guide rings
      let s = `<g opacity="0.55" pointer-events="none">
        <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{rx1.toFixed(1)}}" ry="${{ry1.toFixed(1)}}" fill="none" stroke="var(--hairline)" stroke-dasharray="2,4" />
        <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{rx2.toFixed(1)}}" ry="${{ry2.toFixed(1)}}" fill="none" stroke="var(--hairline)" stroke-dasharray="2,4" />
        <line x1="24" y1="${{cy}}" x2="${{W - 24}}" y2="${{cy}}" stroke="var(--hairline)" stroke-opacity="0.5" />
        <line x1="${{cx}}" y1="20" x2="${{cx}}" y2="${{H - 20}}" stroke="var(--hairline)" stroke-opacity="0.5" />
      </g>`;
      // Graceful curved Bezier co-occurrence arcs pulled subtly toward center
      edges.forEach(e => {{
        const a = byId[e.s], b = byId[e.t];
        const isLit = hoverId && (e.s === hoverId || e.t === hoverId), isDim = hoverId && !isLit;
        const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        const qx = mx + (cx - mx) * 0.24, qy = my + (cy - my) * 0.24;
        const sw = (0.8 + (e.w / maxW) * 2.4).toFixed(1);
        const op = (0.18 + (e.w / maxW) * 0.44).toFixed(2);
        s += `<path class="g-edge ${{isLit ? "lit" : (isDim ? "dim" : "")}}" d="M ${{a.x.toFixed(1)}} ${{a.y.toFixed(1)}} Q ${{qx.toFixed(1)}} ${{qy.toFixed(1)}} ${{b.x.toFixed(1)}} ${{b.y.toFixed(1)}}" stroke-width="${{sw}}" stroke-opacity="${{op}}" />`;
      }});
      nodes.forEach((n, idx) => {{
        const isLit = hoverId && nbrs.has(n.id), isDim = hoverId && !isLit;
        const isHub = idx === 0;
        const fill = isHub ? "var(--accent)" : (idx <= 5 ? "var(--chart-1)" : "var(--surface)");
        const stroke = isHub ? "var(--accent)" : "var(--chart-1)";
        // Place label cleanly outside orbit so ZERO labels collide with center web
        const lblY = n.y < cy ? -(n.r + 8) : (n.r + 15);
        s += `<g class="g-node ${{isLit ? "lit" : (isDim ? "dim" : "")}}" data-id="${{esc(n.id)}}" transform="translate(${{n.x.toFixed(1)}},${{n.y.toFixed(1)}})">
          ${{isHub ? `<circle r="${{n.r + 5}}" fill="none" stroke="var(--accent)" stroke-width="1" stroke-opacity="0.45" />` : ""}}
          <circle class="core" r="${{n.r}}" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6" />
          <text y="${{lblY}}" text-anchor="middle" fill="var(--ink)" stroke="#F9F6EF" stroke-width="4" paint-order="stroke" stroke-linejoin="round" font-family="var(--font)" font-size="${{lblFontSize}}" font-weight="${{isHub ? 600 : 500}}">${{esc(n.id)}} <tspan fill="var(--ink-muted)" font-weight="400">${{n.count}}</tspan></text>
        </g>`;
      }});
      svgEl.innerHTML = s;
      wireGraphNodes();
    }};

    let dragNode = null, dragMoved = false, dragStart = [0, 0];
    function wireGraphNodes() {{
      svgEl.querySelectorAll(".g-node").forEach(g => {{
        const nid = g.dataset.id, n = byId[nid];
        g.addEventListener("pointerenter", e => {{
          if (dragNode) return;
          const links = edges.filter(ed => ed.s === nid || ed.t === nid).sort((a, b) => b.w - a.w);
          const nbrText = links.slice(0, 4).map(ed => `${{ed.s === nid ? ed.t : ed.s}} (${{ed.w}})`).join(", ");
          showTip(e, `<strong>${{esc(nid)}}</strong> &middot; ${{n.count}} books<br><span style="color:var(--ink-muted);">${{nbrText ? "Shared shelves: " + esc(nbrText) : "Standalone shelf"}}</span>`);
          const nbrs = new Set([nid, ...links.map(ed => ed.s === nid ? ed.t : ed.s)]);
          svgEl.querySelectorAll(".g-node").forEach(el => {{ el.classList.toggle("lit", nbrs.has(el.dataset.id)); el.classList.toggle("dim", !nbrs.has(el.dataset.id)); }});
          svgEl.querySelectorAll(".g-edge").forEach((el, idx) => {{ const ed = edges[idx]; const lit = ed.s === nid || ed.t === nid; el.classList.toggle("lit", lit); el.classList.toggle("dim", !lit); }});
        }});
        g.addEventListener("pointermove", e => {{ if (!dragNode) moveTip(e); }});
        g.addEventListener("pointerleave", () => {{ if (dragNode) return; hideTip(); svgEl.querySelectorAll(".g-node, .g-edge").forEach(el => {{ el.classList.remove("lit", "dim"); }}); }});
        g.addEventListener("pointerdown", e => {{ if (e.button !== 0) return; e.stopPropagation(); dragNode = n; dragMoved = false; dragStart = [e.clientX, e.clientY]; g.classList.add("dragging"); svgEl.setPointerCapture(e.pointerId); hideTip(); }});
      }});
    }}
    svgEl.onpointermove = e => {{
      if (!dragNode) return;
      if (Math.hypot(e.clientX - dragStart[0], e.clientY - dragStart[1]) > 4) dragMoved = true;
      const r = svgEl.getBoundingClientRect();
      dragNode.x = Math.max(54, Math.min(W - 54, (e.clientX - r.left) / r.width * W));
      dragNode.y = Math.max(30, Math.min(H - 30, (e.clientY - r.top) / r.height * H));
      drawGraph(dragNode.id);
    }};
    svgEl.onpointerup = e => {{
      if (!dragNode) return;
      const clickedId = dragNode.id, wasDrag = dragMoved;
      dragNode = null;
      if (svgEl.hasPointerCapture(e.pointerId)) svgEl.releasePointerCapture(e.pointerId);
      drawGraph(null);
      if (!wasDrag) filterShelfByTag(clickedId);
    }};
    drawGraph(null);
  }}

  const n = Math.max(1, v.books.length);
  const en = v.books.filter(b => b.language === "English").length, es = v.books.filter(b => b.language === "Spanish").length, otherL = v.books.length - en - es;
  const phys = v.books.filter(b => b.format === "physical").length, virt = v.books.filter(b => b.format === "virtual").length, aud = v.books.filter(b => b.format === "audiobook").length;
  const prose = v.books.filter(b => b.broad_medium === "prose").length, vis = v.books.length - prose;
  document.getElementById("langFormatBlock").innerHTML = `
    <div class="eyebrow">Languages</div>
    <div class="dist-bar"><span style="width:${{(100*en/n).toFixed(1)}}%;background:var(--chart-1);"></span><span style="width:${{(100*es/n).toFixed(1)}}%;background:var(--chart-3);"></span>${{otherL ? `<span style="width:${{(100*otherL/n).toFixed(1)}}%;background:var(--chart-4);"></span>` : ""}}</div>
    <div class="dist-meta"><span>English ${{en}} (${{Math.round(100*en/n)}}%)</span><span>Spanish ${{es}} (${{Math.round(100*es/n)}}%)${{otherL ? ` · Other ${{otherL}}` : ""}}</span></div>
    <div class="eyebrow" style="margin-top:16px;">Formats</div>
    <div class="dist-bar"><span style="width:${{(100*phys/n).toFixed(1)}}%;background:var(--chart-2);"></span><span style="width:${{(100*virt/n).toFixed(1)}}%;background:var(--accent);"></span>${{aud ? `<span style="width:${{(100*aud/n).toFixed(1)}}%;background:var(--chart-4);"></span>` : ""}}</div>
    <div class="dist-meta"><span>Physical ${{phys}} (${{Math.round(100*phys/n)}}%)</span><span>Virtual ${{virt}} (${{Math.round(100*virt/n)}}%)${{aud ? ` · Audio ${{aud}}` : ""}}</span></div>
    <div class="eyebrow" style="margin-top:16px;">Medium</div>
    <div class="dist-bar"><span style="width:${{(100*prose/n).toFixed(1)}}%;background:var(--chart-1);"></span><span style="width:${{(100*vis/n).toFixed(1)}}%;background:var(--chart-4);"></span></div>
    <div class="dist-meta"><span>Prose &amp; text ${{prose}} (${{Math.round(100*prose/n)}}%)</span><span>Visual ${{vis}} (${{Math.round(100*vis/n)}}%)</span></div>
  `;

  const transBlock = document.getElementById("translatorBlock");
  if (v.translators.length) {{
    transBlock.innerHTML = `<div class="eyebrow">Translators (${{v.translators.length}} recorded)</div><div class="trans-grid">${{v.translators.slice(0, 6).map(t => `<button class="trans-row" type="button" data-book-id="${{t.books[0].id}}"><div class="trans-name">${{esc(t.name)}}</div><div class="trans-sub">${{esc(t.books[0].short_title)}}${{t.books.length > 1 ? ` +${{t.books.length - 1}}` : ""}} · ${{fmt(t.pages)}}p</div></button>`).join("")}}</div>`;
    transBlock.querySelectorAll(".trans-row").forEach(btn => btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn)));
  }} else transBlock.innerHTML = `<div class="eyebrow">Translators</div><div class="meta" style="margin-top:6px;">No translator credits recorded in this period.</div>`;
}}

// ============================================================================
// 06. VOICES — FULL AUTHOR PORTRAIT GALLERY (RETURNING PILLARS & DISCOVERIES)
// ============================================================================
const AUTHOR_YEARS_MAP = (() => {{
  const m = new Map();
  ALL_BOOKS.forEach(b => b.authors.forEach(a => {{
    if (!m.has(a)) m.set(a, new Set());
    m.get(a).add(b.year);
    (b.reread_dates || []).forEach(rd => m.get(a).add(Number(rd.slice(0, 4))));
  }}));
  return m;
}})();

function renderVoices(v) {{
  const enriched = v.authors.map(a => {{
    const yrs = AUTHOR_YEARS_MAP.get(a.name)?.size || 1;
    const isPillar = v.isAll ? (yrs >= 3 || a.count >= 4) : !a.isNew;
    return {{ ...a, yrs, isPillar }};
  }});
  const pillars = enriched.filter(a => a.isPillar);
  const discoveries = enriched.filter(a => !a.isPillar);

  if (v.isAll) {{
    document.getElementById("voicesHeading").textContent = `${{enriched.length}} Voices Across the Decade`;
    document.getElementById("voicesLead").textContent = `${{pillars.length}} multi-year pillars (read in 3+ separate years or 4+ volumes) anchoring ${{enriched.length}} total authors in Sapientia.`;
    document.getElementById("vfAll").textContent = `All (${{enriched.length}})`;
    document.getElementById("vfRet").textContent = `Pillars (${{pillars.length}})`;
    document.getElementById("vfNew").textContent = `Others (${{discoveries.length}})`;
  }} else {{
    const discPct = enriched.length ? Math.round(100 * discoveries.length / enriched.length) : 0;
    const topRet = pillars.slice(0, 6).map(a => `${{a.name.split(" ").slice(-1)[0]}} (#${{a.meta.all_time_count}})`).join(", ");
    document.getElementById("voicesHeading").textContent = `${{enriched.length}} Voices: ${{discoveries.length}} Discoveries & ${{pillars.length}} Returning`;
    document.getElementById("voicesLead").textContent = pillars.length
      ? `${{discPct}}% first-time author discovery rate—anchored by returning library pillars: ${{topRet}}.`
      : `${{enriched.length}} distinct authors read in ${{v.yr}}.`;
    document.getElementById("vfAll").textContent = `All (${{enriched.length}})`;
    document.getElementById("vfRet").textContent = `Returning (${{pillars.length}})`;
    document.getElementById("vfNew").textContent = `Discoveries (${{discoveries.length}})`;
  }}
  segUpdaters.forEach(fn => fn(false));

  const list = voicesFilter === "returning" ? pillars : (voicesFilter === "new" ? discoveries : enriched);
  const visible = list.slice(0, voicesLimit);
  const grid = document.getElementById("voicesGrid");
  grid.innerHTML = visible.map(a => {{
    const badge = v.isAll
      ? (a.isPillar ? `${{a.yrs}} yrs · ${{a.count}}b` : `${{a.meta.first_read_year || ""}}`)
      : (a.isPillar ? `Returning · #${{a.meta.all_time_count}}` : "New");
    const av = a.meta.portrait_thumb
      ? `<img class="voice-avatar" src="${{a.meta.portrait_thumb}}" alt="${{esc(a.name)}}" loading="lazy" />`
      : `<span class="voice-mono">${{initials(a.name)}}</span>`;
    return `
      <button class="voice-card" type="button" data-author="${{esc(a.name)}}" data-pillar="${{a.isPillar}}">
        <span class="voice-badge">${{esc(badge)}}</span>
        ${{av}}
        <span class="voice-name">${{esc(a.name)}}</span>
        <span class="voice-meta">${{esc(a.meta.country || "Origin unrecorded")}}<br>${{a.count}} book${{a.count === 1 ? "" : "s"}} &middot; ${{fmt(a.pages)}}p</span>
      </button>
    `;
  }}).join("");

  grid.querySelectorAll(".voice-card").forEach(btn => btn.addEventListener("click", () => {{
    openAuthorDossier(btn.dataset.author, btn);
  }}));

  const moreEl = document.getElementById("voicesMore");
  if (list.length > visible.length) {{
    moreEl.innerHTML = `<button class="btn-quiet" type="button" id="moreVoicesBtn">Show remaining ${{list.length - visible.length}} authors</button>`;
    moreEl.querySelector("#moreVoicesBtn").addEventListener("click", () => {{ voicesLimit = list.length; renderVoices(v); }});
  }} else moreEl.innerHTML = "";
}}

// ============================================================================
// 06. ARCHIVE Q&A & DATA CURIOSITIES (COMPUTED LIVE PER PERIOD)
// ============================================================================
function renderFAQ(v) {{
  const bs = v.books; if (!bs.length) return;
  document.getElementById("faqHeading").textContent = v.isAll ? "Archive curiosities (2016–2026)" : `Curious stats of ${{v.yr}}`;

  // 1. Fastest 7-day reading sprint
  const pts = [...bs].sort((a, b) => a.date_read.localeCompare(b.date_read)).map(b => ({{ t: new Date(b.date_read + "T00:00:00").getTime(), b }}));
  let bestSprint = {{ n: 0, p: 0, start: "", end: "", books: [] }};
  for (let i = 0; i < pts.length; i++) {{
    let j = i, pSum = 0, sub = [];
    while (j < pts.length && (pts[j].t - pts[i].t) <= 6 * 86400000) {{ pSum += pts[j].b.pages; sub.push(pts[j].b); j++; }}
    if (sub.length > bestSprint.n || (sub.length === bestSprint.n && pSum > bestSprint.p)) {{
      bestSprint = {{ n: sub.length, p: pSum, start: sub[0].date_read, end: sub[sub.length - 1].date_read, books: sub }};
    }}
  }}

  // 2. Weekday rhythm
  const wdOrder = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
  const wdCounts = wdOrder.map(d => ({{ d, short: d.slice(0, 3), n: bs.filter(b => b.weekday === d).length }}));
  const peakWd = wdCounts.reduce((a, b) => b.n > a.n ? b : a, wdCounts[0]);
  const slowWd = wdCounts.reduce((a, b) => b.n < a.n ? b : a, wdCounts[0]);
  const maxWd = Math.max(1, peakWd.n);

  // 3. TBR patience
  const posWait = bs.filter(b => b.days_since_added != null && b.days_since_added > 0).sort((a, b) => a.days_since_added - b.days_since_added);
  const sameDay = bs.filter(b => b.days_since_added === 0).length;
  const medWait = posWait.length ? posWait[Math.floor(posWait.length / 2)].days_since_added : 0;
  const longWait = posWait.length ? posWait[posWait.length - 1] : null;

  // 4. Time-travel depth
  const dated = bs.filter(b => b.original_publish_year != null).sort((a, b) => a.original_publish_year - b.original_publish_year);
  const medPub = dated.length ? dated[Math.floor(dated.length / 2)].original_publish_year : null;
  const pre1900 = dated.filter(b => b.original_publish_year < 1900).length;
  const antiquity = dated.filter(b => b.original_publish_year < 500).length;

  // 5. Physical stack equivalent
  const meters = (v.pages / 30000); // ~15 double-sided leaves/mm -> 30 pages/mm -> 30,000 pages/m
  const stackStr = meters >= 1 ? `${{meters.toFixed(2)}} meters tall` : `${{Math.round(meters * 100)}} cm tall`;
  const warPeaceEq = (v.pages / 1680).toFixed(1);

  // 6. Recurring authors across years (All Time) OR Biggest single-year author binge (Single year)
  let anchorQ, anchorH, anchorBody;
  if (v.isAll) {{
    const ay = new Map();
    ALL_BOOKS.forEach(b => b.authors.forEach(a => {{ if (!ay.has(a)) ay.set(a, new Set()); ay.get(a).add(b.year); }}));
    const topRec = [...ay.entries()].filter(([a]) => a !== "Anonymous").map(([a, ys]) => ({{ a, n: ys.size, ys: [...ys].sort() }})).sort((a, b) => b.n - a.n || a.a.localeCompare(b.a)).slice(0, 6);
    anchorQ = "Which authors keep returning across years?";
    anchorH = `${{topRec[0].a}} & ${{topRec[1].a}} (${{topRec[0].n}} yrs)`;
    anchorBody = `Authors you returned to across the most separate calendar years:<div class="faq-chips">${{topRec.map(r => `<span class="faq-chip" style="cursor:default;">${{esc(r.a)}} · ${{r.n}} yrs (${{r.ys.join(", ")}})</span>`).join("")}}</div>`;
  }} else {{
    const longest = bs.reduce((a, b) => b.pages > a.pages ? b : a, bs[0]);
    const shortest = bs.filter(b => b.pages > 0).reduce((a, b) => b.pages < a.pages ? b : a, bs[0]);
    anchorQ = "Widest volume-length contrast?";
    anchorH = `${{fmt(longest.pages)}}p vs. ${{fmt(shortest.pages)}}p`;
    anchorBody = `Your heaviest volume (${{esc(longest.short_title)}}, ${{fmt(longest.pages)}}p) was <strong>${{(longest.pages / Math.max(1, shortest.pages)).toFixed(1)}}&times;</strong> the length of your shortest (${{esc(shortest.short_title)}}, ${{fmt(shortest.pages)}}p).<div class="faq-chips"><button class="faq-chip" type="button" data-open-id="${{longest.id}}">${{esc(longest.short_title)}}</button><button class="faq-chip" type="button" data-open-id="${{shortest.id}}">${{esc(shortest.short_title)}}</button></div>`;
  }}

  // 7. Rating strictness
  const fiveN = v.rated.filter(b => b.rating === 5).length;
  const fivePct = v.rated.length ? Math.round(100 * fiveN / v.rated.length) : 0;
  const lowRated = [...v.rated].filter(b => b.rating <= 3).sort((a, b) => a.rating - b.rating);

  // 8. Longest quiet gap between consecutive reads
  let maxGap = {{ days: 0, a: null, b: null }};
  for (let i = 1; i < pts.length; i++) {{
    const days = Math.round((pts[i].t - pts[i - 1].t) / 86400000);
    if (days > maxGap.days) maxGap = {{ days, a: pts[i - 1].b, b: pts[i].b }};
  }}

  const items = [
    {{
      q: "Fastest 7-day reading sprint?",
      h: `${{bestSprint.n}} books · ${{fmt(bestSprint.p)}}p`,
      body: `Between <strong>${{bestSprint.start}}</strong> and <strong>${{bestSprint.end}}</strong> you finished ${{bestSprint.n}} volumes totaling ${{fmt(bestSprint.p)}} pages.<div class="faq-chips">${{bestSprint.books.slice(0, 6).map(b => `<button class="faq-chip" type="button" data-open-id="${{b.id}}">${{esc(b.short_title)}}</button>`).join("")}}${{bestSprint.books.length > 6 ? `<span class="meta" style="align-self:center;">+${{bestSprint.books.length - 6}} more</span>` : ""}}</div>`,
    }},
    {{
      q: "Which weekday do I finish books most?",
      h: `${{peakWd.d}} (${{peakWd.n}} finishes)`,
      body: `Peak finish day is <strong>${{peakWd.d}}</strong> (${{peakWd.n}}); quietest is <strong>${{slowWd.d}}</strong> (${{slowWd.n}}).<div class="wd-strip">${{wdCounts.map(w => `<div class="wd-col"><span class="meta" style="font-size:10px;">${{w.n}}</span><div class="wd-bar ${{w.d === peakWd.d ? "peak" : ""}}" style="height:${{Math.max(4, Math.round((w.n / maxWd) * 32))}}px"></div><span class="meta" style="font-size:10px;">${{w.short}}</span></div>`).join("")}}</div>`,
    }},
    {{
      q: "How patient is my TBR shelf?",
      h: longWait ? `${{fmt(longWait.days_since_added)}}-day max wait` : `${{sameDay}} same-day reads`,
      body: longWait
        ? `Median positive wait from adding to finishing is <strong>${{medWait}} days</strong> (${{sameDay}} same-day finishes). Longest wait: <strong>${{esc(longWait.short_title)}}</strong> (${{longWait.date_added}} &rarr; ${{longWait.date_read}}).<div class="faq-chips"><button class="faq-chip" type="button" data-open-id="${{longWait.id}}">Inspect ${{esc(longWait.short_title)}}</button></div>`
        : `All recorded finishes in this period were completed the same day they were added.`,
    }},
    {{
      q: "How deep in history do I read?",
      h: medPub != null ? `Median year ${{fmtYr(medPub)}}` : "Undated",
      body: dated.length
        ? `<strong>${{Math.round(100 * pre1900 / dated.length)}}%</strong> (${{pre1900}} of ${{dated.length}} dated volumes) were originally published before 1900, including <strong>${{antiquity}}</strong> work${{antiquity === 1 ? "" : "s"}} from Antiquity (&lt;500 CE).`
        : "No publication years recorded.",
    }},
    {{
      q: "How tall would this stack be printed?",
      h: `${{stackStr}}`,
      body: `At ~30 pages per millimeter of archival book paper, <strong>${{fmt(v.pages)}} pages</strong> stacks to roughly <strong>${{stackStr}}</strong>—equivalent to <strong>${{warPeaceEq}} copies of Tolstoy's <em>Guerra y paz</em></strong> (1,680p).`,
    }},
    {{ q: anchorQ, h: anchorH, body: anchorBody }},
    {{
      q: "How strict are my star ratings?",
      h: `${{fivePct}}% five-star (${{v.avgRating || "—"}} avg)`,
      body: `<strong>${{fiveN}}</strong> of ${{v.rated.length}} rated books earned 5&starf;.${{lowRated.length ? ` Rarest lower ratings (&le;3&starf;):<div class="faq-chips">${{lowRated.slice(0, 6).map(b => `<button class="faq-chip" type="button" data-open-id="${{b.id}}">${{esc(b.short_title)}} (${{b.rating}}&starf;)</button>`).join("")}}</div>` : " Zero books rated 3 stars or lower in this period."}}`,
    }},
    {{
      q: "Longest quiet spell between reads?",
      h: maxGap.days ? `${{fmt(maxGap.days)}} days` : "Single volume",
      body: maxGap.a && maxGap.b
        ? `Longest stretch between consecutive finished dates: <strong>${{maxGap.a.date_read}}</strong> (${{esc(maxGap.a.short_title)}}) to <strong>${{maxGap.b.date_read}}</strong> (${{esc(maxGap.b.short_title)}}).`
        : "Only one finished volume logged in this period.",
    }},
  ];

  const rereadBooks = bs.filter(b => (b.read_count || 1) > 1 || b.is_reread);
  if (rereadBooks.length) {{
    items.push({{
      q: "Which volumes have I re-read?",
      h: `${{rereadBooks.length}} re-read volume${{rereadBooks.length === 1 ? "" : "s"}}`,
      body: `Volumes logged as read more than once${{v.isAll ? " across the archive" : ` in ${{v.yr}}`}} (distinct editions of classics like the <em>Bhagavad Gita</em> are also tracked individually):<div class="faq-chips">${{rereadBooks.map(b => `<button class="faq-chip" type="button" data-open-id="${{b.id}}">${{esc(b.short_title)}} (${{b.read_count}}&times;${{b.reread_dates?.length ? " · " + b.reread_dates.map(d => d.slice(0,4)).join(", ") : ""}})</button>`).join("")}}</div>`,
    }});
  }}

  document.getElementById("faqGrid").innerHTML = items.map((it, i) => `
    <details class="faq-item" ${{i < 2 ? "open" : ""}}>
      <summary>
        <div>
          <div class="faq-q">${{esc(it.q)}}</div>
          <div class="faq-headline">${{esc(it.h)}}</div>
        </div>
        <span class="faq-plus" aria-hidden="true">+</span>
      </summary>
      <div class="faq-body">${{it.body}}</div>
    </details>
  `).join("");
  document.querySelectorAll("#faqGrid [data-open-id]").forEach(btn => btn.addEventListener("click", () => openDossier(Number(btn.dataset.openId), btn)));
}}

// ============================================================================
// 07. TACTILE COVERS CATALOGUE & 08. NIGHTSTAND
// ============================================================================
function renderShelf(v) {{
  const q = document.getElementById("shelfSearch").value.trim().toLowerCase();
  let list = v.books.filter(b => {{
    if (filterMedium !== "all" && b.broad_medium !== filterMedium) return false;
    if (filterLang !== "all" && b.language !== filterLang) return false;
    if (filterFormat !== "all" && b.format !== filterFormat) return false;
    if (shelfTag && !b.shelves.includes(shelfTag)) return false;
    if (activeWave && (b.date_read < activeWave.start || b.date_read > activeWave.end)) return false;
    if (q) {{
      const hay = `${{b.title}} ${{b.authors.join(" ")}} ${{b.shelves.join(" ")}} ${{(b.translators || []).join(" ")}} ${{b.publisher}}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});

  const sorters = {{
    "date-desc": (a, b) => b.date_read.localeCompare(a.date_read) || b.id - a.id,
    "date-asc": (a, b) => a.date_read.localeCompare(b.date_read) || a.id - b.id,
    "pages-desc": (a, b) => b.pages - a.pages,
    "year-asc": (a, b) => (a.original_publish_year ?? 9999) - (b.original_publish_year ?? 9999),
  }};
  list.sort(sorters[sortBy] || sorters["date-desc"]);

  const chips = [];
  if (shelfTag) chips.push(`<button class="tag-btn" type="button" id="clearTagBtn" style="border-color:var(--accent);color:var(--accent);">Shelf: ${{esc(shelfTag)}} &times;</button>`);
  if (activeWave) chips.push(`<button class="tag-btn" type="button" id="clearWaveBtn" style="border-color:var(--accent);color:var(--accent);">Wave: ${{esc(activeWave.title)}} &times;</button>`);
  document.getElementById("activeFilterWrap").innerHTML = chips.join(" ");
  document.getElementById("clearTagBtn")?.addEventListener("click", () => {{ shelfTag = ""; renderShelf(v); }});
  document.getElementById("clearWaveBtn")?.addEventListener("click", () => {{ activeWave = null; renderWaves(v); renderShelf(v); }});

  document.getElementById("shelfHeading").textContent = v.isAll ? "The complete archive" : `Books of ${{v.yr}}`;
  const totP = list.reduce((a, b) => a + b.pages, 0);
  document.getElementById("shelfCount").textContent = `${{list.length}} of ${{v.books.length}} · ${{fmt(totP)}} pages`;

  const visible = list.slice(0, shelfLimit);
  const grid = document.getElementById("shelfGrid");
  grid.innerHTML = visible.map(b => `
    <button class="tactile-book" type="button" data-book-id="${{b.id}}">
      <span class="book-object"><span class="book-shell">
        ${{b.cover ? `<img src="${{b.cover}}" alt="${{esc(b.short_title)}}" loading="lazy" decoding="async" />` : `<span style="width:128px;height:192px;background:var(--surface-2);padding:10px;display:grid;align-content:end;font-size:var(--t-meta);">${{esc(b.short_title)}}</span>`}}
      </span></span>
      <span class="book-title">${{esc(b.short_title)}}</span>
      <span class="book-author">${{esc(b.authors.join(", "))}}</span>
      <span class="book-date">${{b.date_read}} &middot; ${{fmt(b.pages)}}p${{b.is_reread ? ` <span class="reread-badge">Re-read</span>` : ((b.read_count || 1) > 1 ? ` <span class="reread-badge">${{b.read_count}}&times;</span>` : "")}}</span>
    </button>
  `).join("");
  grid.querySelectorAll(".tactile-book").forEach(btn => btn.addEventListener("click", () => openDossier(Number(btn.dataset.bookId), btn)));
  bindBookTilt(grid);

  const moreEl = document.getElementById("shelfMore");
  if (list.length > visible.length) {{
    moreEl.innerHTML = `<button class="btn-quiet" type="button" id="loadMoreBtn">Show remaining ${{list.length - visible.length}} books</button>`;
    moreEl.querySelector("#loadMoreBtn").addEventListener("click", () => {{ shelfLimit = list.length; renderShelf(v); if (window._refreshPiranesi) requestAnimationFrame(window._refreshPiranesi); }});
  }} else moreEl.innerHTML = "";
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
        <h3 style="margin-top:4px;">${{esc(c.short_title)}}</h3>
        <div class="meta" style="color:var(--ink-secondary);margin-top:2px;">${{esc(c.authors.join(", "))}}</div>
        <div class="meta" style="margin-top:4px;">${{fmt(c.pages)}}p &middot; ${{esc(c.format)}}</div>
      </div>
    </div>
  `).join("");
}}

// Dossier (Book + Author), Recap & Poster Dialogs
const dossier = document.getElementById("dossier");
let originatingTrigger = null;

function fmtLifespan(a) {{
  if (a.birth_year == null && a.death_year == null) return "";
  if (a.birth_year != null && a.death_year != null) return `${{fmtYr(a.birth_year)}}–${{fmtYr(a.death_year)}}`;
  if (a.birth_year != null) return `b. ${{fmtYr(a.birth_year)}}`;
  return `d. ${{fmtYr(a.death_year)}}`;
}}

function openDossier(bookId, trigger, opts = {{}}) {{
  const b = BOOK_BY_ID[bookId]; if (!b) return;
  if (!dossier.open) originatingTrigger = trigger || document.activeElement;
  const stars = b.rating ? `${{"★".repeat(b.rating)}}${{"☆".repeat(5 - b.rating)}} (${{b.rating}}/5)` : "Unrated";
  const wait = b.days_since_added != null ? (b.days_since_added === 0 ? "Same day" : `${{fmt(b.days_since_added)}} days`) : "—";
  const kickerEl = document.getElementById("dossierKicker");
  if (opts.backAuthor) {{
    kickerEl.innerHTML = `<button class="author-link" type="button" id="backToAuthorBtn" style="font-size:var(--t-meta);text-transform:uppercase;letter-spacing:.08em;">&larr; ${{esc(opts.backAuthor)}}</button>`;
    kickerEl.querySelector("#backToAuthorBtn").addEventListener("click", () => openAuthorDossier(opts.backAuthor, trigger));
  }} else {{
    kickerEl.textContent = `Volume #${{String(b.id).padStart(3, "0")}} · ${{b.year}}`;
  }}
  const rrDetails = (b.read_count || 1) > 1
    ? `<div><div class="eyebrow">Re-reads</div><div class="meta-v">Read ${{b.read_count}}&times;${{(b.reread_spans || []).length ? ` &middot; ${{esc(b.reread_spans.join(", "))}}` : " (no second date logged)"}}</div></div>`
    : "";
  document.getElementById("dossierContent").innerHTML = `
    <div class="dossier-head">
      <img src="${{b.cover}}" alt="${{esc(b.title)}}" />
      <div>
        <h2 id="dossierTitle">${{esc(b.title)}}</h2>
        <div style="margin-top:8px;color:var(--ink-secondary);display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
          ${{b.authors.map(an => `<button class="author-link" type="button" data-open-author="${{esc(an)}}">${{esc(an)}}</button>`).join(`<span style="color:var(--ink-muted);">&middot;</span>`)}}
        </div>
        ${{b.countries.length ? `<div class="eyebrow" style="margin-top:8px;">${{esc(b.countries.join(" · "))}}</div>` : ""}}
      </div>
    </div>
    <div class="meta-table">
      <div><div class="eyebrow">Date read</div><div class="meta-v">${{b.date_read}} (${{b.weekday.slice(0,3)}})${{(b.read_count || 1) > 1 ? ` <span class="reread-badge">${{b.read_count}}&times;</span>` : ""}}</div></div>
      <div><div class="eyebrow">Added &rarr; Read</div><div class="meta-v">${{b.date_added || "—"}} &middot; ${{wait}}</div></div>
      <div><div class="eyebrow">Length</div><div class="meta-v">${{fmt(b.pages)}} pages</div></div>
      <div><div class="eyebrow">Published</div><div class="meta-v">${{fmtYr(b.original_publish_year)}}</div></div>
      <div><div class="eyebrow">Format &amp; Language</div><div class="meta-v">${{esc(b.format)}} &middot; ${{esc(b.language)}}</div></div>
      <div><div class="eyebrow">Rating</div><div class="meta-v">${{stars}}</div></div>
      <div><div class="eyebrow">Publisher</div><div class="meta-v">${{esc(b.publisher || "Not recorded")}}</div></div>
      <div><div class="eyebrow">Translator${{(b.translators || []).length > 1 ? "s" : ""}}</div><div class="meta-v">${{esc((b.translators || []).join(", ") || "—")}}</div></div>
      ${{rrDetails}}
    </div>
    <div class="tag-list">${{b.shelves.length ? b.shelves.map(s => `<button class="tag-btn" type="button" data-tag="${{esc(s)}}">${{esc(s)}}</button>`).join("") : `<span class="eyebrow">No shelves tagged</span>`}}</div>
  `;
  dossier.querySelectorAll(".tag-btn").forEach(btn => btn.addEventListener("click", () => {{ dossier.close(); filterShelfByTag(btn.dataset.tag); }}));
  dossier.querySelectorAll("[data-open-author]").forEach(btn => btn.addEventListener("click", () => openAuthorDossier(btn.dataset.openAuthor, btn)));
  if (!dossier.open) dossier.showModal();
  dossier.scrollTop = 0;
}}

async function openAuthorDossier(name, trigger) {{
  const meta = AUTHOR_BY_NAME[name]; if (!meta) return;
  if (!dossier.open) originatingTrigger = trigger || document.activeElement;
  if (!window.__AUTHOR_BIOS__ && !meta.bio) await loadLazyScript("assets/author_bios.js");
  const fullBioText = (window.__AUTHOR_BIOS__ && window.__AUTHOR_BIOS__[name]) || meta.bio || meta.bio_short || "";
  const v = getPeriodView();
  const yr = v.yr;
  const allByAuthor = ALL_BOOKS.filter(b => b.authors.includes(name)).sort((a, b) => b.date_read.localeCompare(a.date_read));
  const inYear = yr != null
    ? allByAuthor.filter(b => b.year === yr || (b.reread_dates || []).some(rd => Number(rd.slice(0, 4)) === yr))
    : [];
  const otherYears = yr != null ? allByAuthor.filter(b => !inYear.includes(b)) : allByAuthor;
  const yrsList = meta.years_read && meta.years_read.length ? meta.years_read : [...(AUTHOR_YEARS_MAP.get(name) || [])].sort((a, b) => a - b);
  const ratedB = allByAuthor.filter(b => b.rating != null);
  const avgR = ratedB.length ? (ratedB.reduce((a, b) => a + b.rating, 0) / ratedB.length).toFixed(2) + "★" : "—";
  const life = fmtLifespan(meta);
  const subParts = [meta.country || "Origin unrecorded", life].filter(Boolean);
  const totalReads = meta.all_time_reads || allByAuthor.reduce((a, b) => a + (b.read_count || 1), 0);
  const avHtml = meta.portrait
    ? `<img src="${{meta.portrait}}" alt="${{esc(name)}}" />`
    : `<span class="author-mono">${{initials(name)}}</span>`;

  const renderRow = (b, isHi) => {{
    const rrInYr = yr != null && b.year !== yr && (b.reread_dates || []).some(rd => Number(rd.slice(0, 4)) === yr);
    const rrDates = (b.reread_dates || []).length ? ` · Re-read ${{b.reread_dates.join(", ")}}` : ((b.read_count || 1) > 1 ? ` · ${{b.read_count}}× read` : "");
    const pill = isHi ? (rrInYr ? `Re-read ${{yr}}` : String(yr)) : String(b.year);
    const stars = b.rating ? ` · ${{"★".repeat(b.rating)}}` : "";
    return `
      <button class="ab-row ${{isHi ? "in-year" : ""}}" type="button" data-book-id="${{b.id}}">
        ${{b.thumb ? `<img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" />` : `<span style="width:36px;height:54px;background:var(--surface-2);border-radius:2px;"></span>`}}
        <div style="min-width:0;">
          <div class="ab-title">${{esc(b.short_title)}}</div>
          <div class="ab-sub">${{b.date_read}} &middot; ${{fmt(b.pages)}}p${{stars}}${{rrDates}}</div>
        </div>
        <span class="ab-pill">${{esc(pill)}}</span>
      </button>
    `;
  }};

  const paras = fullBioText.split(/\\n\\n+/).filter(Boolean);
  const bioHtml = paras.length
    ? `<div class="author-bio">
        <div class="eyebrow" style="margin-bottom:10px;">Biography</div>
        <p>${{esc(paras[0])}}</p>
        ${{paras.length > 1 ? `<div id="bioMoreWrap" style="display:none;">${{paras.slice(1).map(p => `<p>${{esc(p)}}</p>`).join("")}}</div><button class="btn-quiet" type="button" id="toggleBioBtn" style="margin-top:6px;">Read full biography (+${{paras.length - 1}} paragraph${{paras.length === 2 ? "" : "s"}})</button>` : ""}}
      </div>`
    : "";

  document.getElementById("dossierKicker").textContent = `Author Dossier · ${{yrsList.length}} active year${{yrsList.length === 1 ? "" : "s"}}`;
  document.getElementById("dossierContent").innerHTML = `
    <div class="author-head">
      ${{avHtml}}
      <div>
        <h2 id="dossierTitle">${{esc(name)}}</h2>
        <div class="meta" style="margin-top:5px;color:var(--ink-secondary);">${{esc(subParts.join(" · "))}}</div>
        <div class="eyebrow" style="margin-top:6px;">Read in ${{yrsList.join(", ")}}</div>
      </div>
    </div>
    <div class="author-stats">
      <div><div class="author-stat-v">${{allByAuthor.length}}</div><div class="eyebrow">${{totalReads > allByAuthor.length ? `${{totalReads}} reads` : "Volumes"}}</div></div>
      <div><div class="author-stat-v">${{fmt(meta.all_time_pages)}}</div><div class="eyebrow">Pages</div></div>
      <div><div class="author-stat-v">${{yrsList.length}}</div><div class="eyebrow">Years</div></div>
      <div><div class="author-stat-v">${{avgR}}</div><div class="eyebrow">Avg rating</div></div>
    </div>
    ${{inYear.length ? `
      <div class="author-books-grp">
        <div class="eyebrow" style="color:var(--accent);">Read in ${{yr}} (${{inYear.length}} volume${{inYear.length === 1 ? "" : "s"}})</div>
        <div class="author-books-list">${{inYear.map(b => renderRow(b, true)).join("")}}</div>
      </div>
    ` : ""}}
    ${{bioHtml}}
    ${{otherYears.length ? `
      <div class="author-books-grp">
        <div class="eyebrow">${{inYear.length ? `Other years in archive (${{otherYears.length}})` : `Books read in archive (${{otherYears.length}})`}}</div>
        <div class="author-books-list">${{otherYears.map(b => renderRow(b, false)).join("")}}</div>
      </div>
    ` : ""}}
    <div style="margin-top:16px;display:flex;gap:8px;flex-wrap:wrap;">
      <button class="btn-quiet" type="button" id="filterByAuthorBtn">Filter catalogue by ${{esc(name)}} &rarr;</button>
    </div>
  `;

  dossier.querySelectorAll(".ab-row[data-book-id]").forEach(row => row.addEventListener("click", () => {{
    openDossier(Number(row.dataset.bookId), row, {{ backAuthor: name }});
  }}));
  dossier.querySelector("#toggleBioBtn")?.addEventListener("click", e => {{
    const w = document.getElementById("bioMoreWrap");
    const open = w.style.display === "block";
    w.style.display = open ? "none" : "block";
    e.currentTarget.textContent = open ? `Read full biography (+${{paras.length - 1}} paragraph${{paras.length === 2 ? "" : "s"}})` : "Collapse biography";
  }});
  dossier.querySelector("#filterByAuthorBtn")?.addEventListener("click", () => {{
    dossier.close();
    document.getElementById("shelfSearch").value = name;
    shelfLimit = 48;
    renderShelf(getPeriodView());
    document.getElementById("sec-shelf").scrollIntoView({{ behavior: canAnimate() ? "smooth" : "instant" }});
  }});
  if (!dossier.open) dossier.showModal();
  dossier.scrollTop = 0;
}}
dossier.addEventListener("close", () => {{ originatingTrigger?.focus?.({{ preventScroll: true }}); }});
dossier.addEventListener("click", e => {{ if (e.target !== dossier) return; const r = dossier.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dossier.close(); }});

const recapDialog = document.getElementById("recapDialog");
let recapIdx = 0, recapSlides = [];
function buildRecapSlides(v) {{
  const dated = v.books.filter(b => b.original_publish_year != null);
  const oldest = dated.length ? dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b) : null;
  const newest = dated.length ? dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b) : null;
  const longest = v.books.reduce((a, b) => b.pages > a.pages ? b : a, v.books[0]);
  const virtPct = Math.round(100 * v.books.filter(b => b.format === "virtual").length / Math.max(1, v.books.length));
  const physN = v.books.filter(b => b.format === "physical").length, virtN = v.books.filter(b => b.format === "virtual").length;
  const ws = DATA.reading_waves[currentPeriod] || [];
  const topCovers = [...v.books].sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages).filter(b => b.thumb).slice(0, 5);
  const pts = [...v.books].sort((a, b) => a.date_read.localeCompare(b.date_read)).map(b => ({{ t: new Date(b.date_read + "T00:00:00").getTime(), b }}));
  let sprint = {{ n: 0, p: 0, s: "", e: "", books: [] }};
  for (let i = 0; i < pts.length; i++) {{ let j = i, ps = 0, sub = []; while (j < pts.length && pts[j].t - pts[i].t <= 6*86400000) {{ ps += pts[j].b.pages; sub.push(pts[j].b); j++; }} if (sub.length > sprint.n || (sub.length === sprint.n && ps > sprint.p)) sprint = {{ n: sub.length, p: ps, s: sub[0].date_read, e: sub[sub.length-1].date_read, books: sub }}; }}
  const pillars = v.authors.filter(a => v.isAll ? ((AUTHOR_YEARS_MAP.get(a.name)?.size || 1) >= 3) : !a.isNew).slice(0, 6);
  const stackM = v.pages / 30000;
  return [
    {{
      k: v.isAll ? `${{FIRST_YEAR}}–${{LATEST_YEAR}} ARCHIVE` : `${{v.yr}} READING WRAPPED`,
      h: `${{fmt(v.books.length)}} volumes. ${{fmt(v.pages)}} pages.`,
      p: `Across ${{v.authors.length}} authors and ${{v.countries.length}} countries—stacking roughly ${{stackM >= 1 ? stackM.toFixed(2) + " meters" : Math.round(stackM * 100) + " cm"}} high (${{(v.pages / 1680).toFixed(1)}}× War and Peace).`,
      extra: `<div class="recap-covers">${{topCovers.map(b => `<img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" />`).join("")}}</div>`,
    }},
    {{
      k: "THEMATIC READING WAVES",
      h: v.isAll ? "Five eras across a decade." : `${{ws.length}} distinct waves in ${{v.yr}}.`,
      p: "How your reading interests unfolded chronologically:",
      extra: `<div class="recap-waves">${{ws.map(w => `<div class="recap-wave"><div class="eyebrow">ACT ${{w.num}} &middot; ${{esc(w.range)}}</div><div style="font-weight:600;margin-top:3px;">${{esc(w.title)}}</div></div>`).join("")}}</div>`,
    }},
    {{
      k: "FASTEST 7-DAY SPRINT",
      h: `${{sprint.n}} books · ${{fmt(sprint.p)}} pages.`,
      p: `Finished between ${{sprint.s}} and ${{sprint.e}}—your sharpest burst of reading momentum.`,
      extra: `<div class="recap-covers">${{sprint.books.filter(b => b.thumb).slice(0, 6).map(b => `<img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" />`).join("")}}</div>`,
    }},
    {{
      k: "TIME MACHINE",
      h: oldest && newest ? `${{fmt(newest.original_publish_year - oldest.original_publish_year)}} years spanned.` : `${{v.books.length}} volumes.`,
      p: oldest && newest ? `From ${{oldest.short_title}} (${{fmtYr(oldest.original_publish_year)}}) all the way to ${{newest.short_title}} (${{fmtYr(newest.original_publish_year)}}).` : "",
      extra: oldest && newest ? `<div class="recap-covers">${{[oldest, longest, newest].filter((b, i, arr) => b && b.thumb && arr.indexOf(b) === i).map(b => `<div style="text-align:center;"><img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" /><div class="meta" style="margin-top:4px;">${{fmtYr(b.original_publish_year)}}</div></div>`).join("")}}</div>` : "",
    }},
    {{
      k: "THE FORMAT BALANCE",
      h: `${{virtPct}}% virtual · ${{100 - virtPct}}% physical & audio.`,
      p: (() => {{
        const allVP = Math.round(100 * ALL_BOOKS.filter(b => b.format === "virtual").length / Math.max(1, ALL_BOOKS.length));
        const cmp = v.isAll ? "Across all tracked years." : (virtPct > allVP ? `Above your ${{allVP}}% all-time virtual average.` : (virtPct < allVP ? `Below your ${{allVP}}% all-time virtual average.` : `Matching your ${{allVP}}% all-time virtual average.`));
        return `${{physN}} physical · ${{virtN}} virtual · ${{v.books.filter(b => b.format === "audiobook").length}} audiobook. ${{cmp}}`;
      }})(),
      extra: "",
    }},
    {{
      k: "RETURNING PILLARS & VOICES",
      h: v.isAll ? `${{v.authors.length}} distinct authors.` : `${{v.authors.filter(a => a.isNew).length}} discoveries & ${{pillars.length}} returning.`,
      p: pillars.length ? "The library pillars you kept coming back to:" : `Led by ${{v.authors[0]?.name || "diverse voices"}}.`,
      extra: pillars.length ? `<div class="recap-pillars">${{pillars.map(a => `<div class="recap-pillar">${{a.meta.portrait_thumb ? `<img src="${{a.meta.portrait_thumb}}" alt="" />` : ""}}<div><div style="font-size:12px;font-weight:600;">${{esc(a.name)}}</div><div class="meta">#${{a.meta.all_time_count}} all-time</div></div></div>`).join("")}}</div>` : "",
    }},
    {{
      k: "WORLD ORIGINS",
      h: v.countries[0] ? `${{v.countries[0].country}} led (${{v.countries[0].count}} books).` : `${{v.countries.length}} countries.`,
      p: `Top origins: ${{v.countries.slice(0, 5).map(c => `${{c.country}} (${{c.count}})`).join(" · ")}}.`,
      extra: v.countries[0] ? `<div class="recap-covers">${{v.countries[0].books.filter(b => b.thumb).slice(0, 5).map(b => `<img src="${{b.thumb}}" alt="${{esc(b.short_title)}}" />`).join("")}}</div>` : "",
    }},
    {{
      k: "SHARE YOUR ARCHIVE",
      h: "Ready for your 1080 × 1350 poster.",
      p: "Generate a clean Babel gallery poster with a 12-book cover mosaic and your key stats in Limestone or Copperplate finish.",
      extra: `<div style="margin-top:8px;"><button class="btn-primary" type="button" id="recapOpenPoster">Open Share Poster &rarr;</button></div>`,
    }},
  ];
}}
function renderRecap() {{
  const prog = document.getElementById("recapProgress");
  prog.style.gridTemplateColumns = `repeat(${{recapSlides.length}}, 1fr)`;
  prog.innerHTML = recapSlides.map((_, i) => `<div class="recap-seg ${{i < recapIdx ? "done" : (i === recapIdx ? "active" : "")}}" data-i="${{i}}"></div>`).join("");
  prog.querySelectorAll(".recap-seg").forEach(s => s.addEventListener("click", () => {{ recapIdx = Number(s.dataset.i); renderRecap(); }}));
  const sl = recapSlides[recapIdx];
  document.getElementById("recapStage").innerHTML = `<div class="eyebrow">${{esc(sl.k)}}</div><h2 id="recapTitle" style="font-size:32px;line-height:1.12;margin-top:2px;">${{esc(sl.h)}}</h2><p class="lead" style="margin-top:0;">${{esc(sl.p)}}</p>${{sl.extra || ""}}`;
  document.getElementById("recapOpenPoster")?.addEventListener("click", async () => {{ recapDialog.close(); await drawPoster(getPeriodView()); posterDialog.showModal(); segUpdaters.forEach(fn => fn(false)); }});
  document.getElementById("recapCount").textContent = `Slide ${{recapIdx + 1}} of ${{recapSlides.length}}`;
  document.getElementById("recapPrev").disabled = recapIdx === 0;
  document.getElementById("recapNext").textContent = recapIdx === recapSlides.length - 1 ? "Done" : "Next →";
}}
document.getElementById("openRecap").addEventListener("click", () => {{ recapSlides = buildRecapSlides(getPeriodView()); recapIdx = 0; renderRecap(); recapDialog.showModal(); }});
document.getElementById("recapPrev").addEventListener("click", () => {{ if (recapIdx > 0) {{ recapIdx--; renderRecap(); }} }});
document.getElementById("recapNext").addEventListener("click", () => {{ if (recapIdx < recapSlides.length - 1) {{ recapIdx++; renderRecap(); }} else recapDialog.close(); }});
recapDialog.addEventListener("keydown", e => {{
  if (e.key === "ArrowRight" && recapIdx < recapSlides.length - 1) {{ e.preventDefault(); recapIdx++; renderRecap(); }}
  else if (e.key === "ArrowLeft" && recapIdx > 0) {{ e.preventDefault(); recapIdx--; renderRecap(); }}
}});

// 1080 x 1350 Gallery Share Poster (12-Cover 6x2 Mosaic + Limestone / Copperplate Finish)
const posterDialog = document.getElementById("posterDialog");
async function drawPoster(v) {{
  const dark = posterFinish === "dark";
  const pal = dark
    ? {{ bg: "#151311", border: "#342F2A", ink: "#F2ECE0", sec: "#C5BCB0", muted: "#938A7E", accent: "#D4786A" }}
    : {{ bg: "#F5F1E8", border: "#CFC7B9", ink: "#1C1B19", sec: "#524E48", muted: "#736B61", accent: "#82382F" }};
  const canvas = document.getElementById("posterCanvas"), ctx = canvas.getContext("2d");
  const W = 1080, H = 1350;
  ctx.fillStyle = pal.bg; ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = pal.border; ctx.lineWidth = 2; ctx.strokeRect(42, 42, W - 84, H - 84);
  ctx.strokeStyle = pal.border; ctx.lineWidth = 1; ctx.strokeRect(52, 52, W - 104, H - 104);

  const dated = v.books.filter(b => b.original_publish_year != null);
  const oldest = dated.length ? dated.reduce((a, b) => b.original_publish_year < a.original_publish_year ? b : a) : null;
  const newest = dated.length ? dated.reduce((a, b) => b.original_publish_year > a.original_publish_year ? b : a) : null;
  const ws = DATA.reading_waves[currentPeriod] || [];

  ctx.fillStyle = pal.muted; ctx.font = "600 18px Helvetica, Arial, sans-serif";
  ctx.fillText(`EX LIBRIS · SAPIENTIA LIBRARY · ${{v.isAll ? FIRST_YEAR + "–" + LATEST_YEAR : v.yr}}`, 84, 114);
  ctx.fillStyle = pal.ink; ctx.font = "600 66px Helvetica, Arial, sans-serif";
  ctx.fillText(v.isAll ? "A Decade in Books" : `${{v.yr}} Reading Wrapped`, 82, 188);
  ctx.fillStyle = pal.accent; ctx.font = "500 22px Helvetica, Arial, sans-serif";
  const subLine = ws.length ? `${{ws[0].title}} → ${{ws[ws.length - 1].title}}` : (oldest && newest ? `${{fmtYr(oldest.original_publish_year)}} to ${{fmtYr(newest.original_publish_year)}}` : "Reading Archive");
  ctx.fillText(subLine.slice(0, 62), 84, 228);

  // 12-Book 6x2 Contact-Sheet Mosaic (1 cover per distinct author first)
  // On GitHub Pages (https:), draw directly from same-origin b.thumb; on file://, lazy-load assets/poster_uris.js once!
  const isFileProto = location.protocol === "file:";
  if (isFileProto && !window.__POSTER_URIS__) await loadLazyScript("assets/poster_uris.js");
  const uriMap = window.__POSTER_URIS__ || {{}};
  const srcFor = b => (isFileProto ? uriMap[b.id] : b.thumb) || uriMap[b.id] || b.thumb;
  const rankedCov = v.books.filter(b => srcFor(b)).sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages);
  const covers = [], seenAuth = new Set();
  for (const b of rankedCov) {{ const a0 = b.authors[0] || ""; if (a0 && seenAuth.has(a0)) continue; if (a0) seenAuth.add(a0); covers.push(b); if (covers.length === 12) break; }}
  for (const b of rankedCov) {{ if (covers.length === 12) break; if (!covers.includes(b)) covers.push(b); }}
  const imgs = await Promise.all(covers.map(b => new Promise(res => {{ const img = new Image(); if (!isFileProto) img.crossOrigin = "anonymous"; img.onload = () => res(img); img.onerror = () => res(null); img.src = srcFor(b); }})));
  const cols = 6, cw = 136, ch = 204, gx = 19, gy = 18, sx = 84, sy = 264;
  imgs.forEach((img, i) => {{
    if (!img) return;
    const col = i % cols, row = Math.floor(i / cols);
    const x = sx + col * (cw + gx), y = sy + row * (ch + gy);
    ctx.drawImage(img, x, y, cw, ch);
    ctx.strokeStyle = pal.border; ctx.lineWidth = 1; ctx.strokeRect(x, y, cw, ch);
  }});

  // 4-Column Zero-Line KPI Strip
  const kpis = [
    [fmt(v.books.length), "BOOKS READ", v.isAll ? `${{YEARS_ASC.length}} active years` : `avg ${{Math.round(v.pages / Math.max(1, v.books.length))}}p/book`],
    [fmt(v.pages), "PAGES TURNED", `${{(v.pages / 1680).toFixed(1)}}× War & Peace`],
    [fmt(v.authors.length), "AUTHORS", v.isAll ? "distinct voices" : `${{v.authors.filter(a=>a.isNew).length}} first-time`],
    [fmt(v.countries.length), "COUNTRIES", `${{new Set(v.countries.map(c=>c.geo.continent)).size}} continents`],
  ];
  kpis.forEach(([val, lbl, sub], i) => {{
    const x = 84 + i * 230;
    ctx.fillStyle = pal.ink; ctx.font = "600 50px Helvetica, Arial, sans-serif"; ctx.fillText(val, x, 796);
    ctx.fillStyle = pal.muted; ctx.font = "600 14px Helvetica, Arial, sans-serif"; ctx.fillText(lbl, x, 828);
    ctx.fillStyle = pal.sec; ctx.font = "400 15px Helvetica, Arial, sans-serif"; ctx.fillText(sub, x, 854);
  }});

  // 5 Key Facts
  const longest = v.books.reduce((a, b) => b.pages > a.pages ? b : a, v.books[0]);
  const virtPct = Math.round(100 * v.books.filter(b => b.format === "virtual").length / Math.max(1, v.books.length));
  const proseN = v.books.filter(b => b.broad_medium === "prose").length;
  let ry = 948;
  [
    ["LONGEST TOME", `${{longest.short_title}} (${{fmt(longest.pages)}} pages)`],
    ["TIME SPAN", oldest && newest ? `${{fmt(newest.original_publish_year - oldest.original_publish_year)}} years: ${{fmtYr(oldest.original_publish_year)}} → ${{fmtYr(newest.original_publish_year)}}` : "—"],
    ["TOP ORIGIN", v.countries.slice(0, 3).map(c => `${{c.country}} (${{c.count}})`).join(" · ") || "—"],
    ["BALANCE", `${{proseN}} Prose · ${{v.books.length - proseN}} Visual · ${{virtPct}}% Virtual · ${{v.books.filter(b=>b.language==="English").length}} EN / ${{v.books.filter(b=>b.language==="Spanish").length}} ES`],
    ["ANCHOR VOICE", v.authors[0] ? `${{v.authors[0].name}} (${{v.authors[0].count}} books, ${{fmt(v.authors[0].pages)}}p)` : "—"],
  ].forEach(([k, val]) => {{
    ctx.fillStyle = pal.accent; ctx.font = "600 15px Helvetica, Arial, sans-serif"; ctx.fillText(k, 84, ry);
    ctx.fillStyle = pal.ink; ctx.font = "400 20px Helvetica, Arial, sans-serif"; ctx.fillText(val.slice(0, 56), 278, ry);
    ry += 56;
  }});

  ctx.strokeStyle = pal.border; ctx.beginPath(); ctx.moveTo(84, 1236); ctx.lineTo(W - 84, 1236); ctx.stroke();
  ctx.fillStyle = pal.muted; ctx.font = "500 15px Helvetica, Arial, sans-serif";
  ctx.fillText(`SAPIENTIA · AS OF ${{DATA.meta.as_of}} · ${{v.avgRating ? v.avgRating + "★ AVG" : ""}}`, 84, 1272);
}}
document.getElementById("openPoster").addEventListener("click", async () => {{ await drawPoster(getPeriodView()); posterDialog.showModal(); segUpdaters.forEach(fn => fn(false)); }});
document.getElementById("downloadPoster").addEventListener("click", () => {{ const a = document.createElement("a"); a.download = `reading-wrapped-${{currentPeriod}}-${{posterFinish}}.png`; a.href = document.getElementById("posterCanvas").toDataURL("image/png"); a.click(); }});

function renderAll() {{
  const v = getPeriodView();
  renderHeroAndKPIs(v);
  renderWaves(v);
  renderAtlas(v);
  renderCadence(v);
  renderChronoscope(v);
  renderConstellation(v);
  renderVoices(v);
  renderFAQ(v);
  renderShelf(v);
  renderNightstand(v);
  document.getElementById("footerLeft").textContent = v.isAll
    ? `All time (${{FIRST_YEAR}}–${{LATEST_YEAR}}) · ${{v.books.length}} books · ${{fmt(v.pages)}} pages`
    : `${{v.yr}} · ${{v.books.length}} books · ${{fmt(v.pages)}} pages`;
  document.getElementById("liveStatus").textContent = v.isAll ? `Showing all-time reading archive: ${{v.books.length}} books.` : `Showing ${{v.yr}}: ${{v.books.length}} books.`;
  if (window._refreshPiranesi) requestAnimationFrame(window._refreshPiranesi);
}}

document.getElementById("shelfSearch").addEventListener("input", () => renderShelf(getPeriodView()));

initPiranesiBackdrop();
initPeriodSlider();
initSegmentedToggles();
renderAll();
let _lastIsPhone = window.innerWidth <= 640;
window.addEventListener("resize", () => {{
  const nowPhone = window.innerWidth <= 640;
  if (nowPhone !== _lastIsPhone) {{
    _lastIsPhone = nowPhone;
    renderConstellation(getPeriodView());
    segUpdaters.forEach(fn => fn(false));
  }}
}}, {{ passive: true }});
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build standalone Babel Reading Archive (index.html).")
    parser.add_argument("--data", required=True, type=Path, help="Path to wrapped_all_time.json")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    args = parser.parse_args()
    data = json.loads(args.data.read_text(encoding="utf-8"))
    html = render_standalone_html(data, args.out.resolve())
    out_file = args.out.resolve() / "index.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Wrote {out_file} ({out_file.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
