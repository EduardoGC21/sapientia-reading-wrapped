"""
Builds the T3-Code-native inline interactive explorer for the Babel Reading Archive:
  <out>/inline_preview.html

5 clean tabs exposing every signature upgrade live in chat:
- Waves & Overview: Monumental header with Piranesi Babel ambiance + KPIs + Title-First Reading Waves
- 3D Globe & Atlas: Natural Earth 110m interactive 3D Globe & 2D Choropleth + zero-scrollbar Country ledger
- Cadence & Chrono: Daily Reading Beads, Monotone Volume Curve & Books/Year framed by Act/Era bays,
  Format Crossover, & 90-deg straight Cover Chronoscope
- Constellation: Luminous Babel astronomical star-chart Thematic Constellation (draggable stars & curved arcs)
- Voices & Q&A: Full Author Portrait Gallery (Returning Pillars vs. Discoveries) + live computed Archive Curiosities
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from themes import BABEL_TOKENS_CSS, GOOGLE_FONTS_LINK
from waves import READING_WAVES

REPO_ROOT = Path(__file__).resolve().parent
WORLD_110M_PATH = REPO_ROOT / "static" / "world_110m.json"


def _resolve_inline_plates(data: dict, out_root: Path) -> dict[str, str]:
    raw = data.get("babel_plates") or {}
    if raw:
        return {
            k: (out_root / v["inline"]).resolve().as_posix()
            for k, v in raw.items()
            if v.get("inline") and (out_root / v["inline"]).exists()
        }
    defaults = [
        ("chasm", "assets/plates/inline/plate-1-chasm.jpg"),
        ("stair_mirror", "assets/plates/inline/plate-2-stair-mirror.jpg"),
        ("horizon", "assets/plates/inline/plate-3-horizon.jpg"),
        ("observatory", "assets/plates/inline/plate-4-observatory.jpg"),
        ("bridges", "assets/plates/inline/plate-5-bridges.jpg"),
        ("atrium", "assets/plates/inline/plate-6-atrium.jpg"),
    ]
    return {k: (out_root / rel).resolve().as_posix() for k, rel in defaults if (out_root / rel).exists()}


def render_inline_html(data: dict, out_root: Path) -> str:
    world_110m = json.loads(WORLD_110M_PATH.read_text(encoding="utf-8"))

    def abs_p(rel: str) -> str:
        return (out_root / rel).resolve().as_posix() if rel else ""

    books = [
        {
            "id": b["id"],
            "title": b["title"],
            "short_title": b["short_title"],
            "authors": b["authors"],
            "translators": b["translators"],
            "rating": b["rating"],
            **({"read_count": b["read_count"]} if (b.get("read_count") or 1) > 1 else {}),
            **({"reread_dates": b["reread_dates"]} if b.get("reread_dates") else {}),
            "date_added": b["date_added"],
            "date_read": b["date_read"],
            "year": b["year"],
            "month": b["month"],
            "weekday": b["weekday"],
            "days_since_added": b["days_since_added"],
            "added_same_year": b["added_same_year"],
            "language": b["language"],
            "original_publish_year": b["original_publish_year"],
            "pages": b["pages"],
            "format": b["format"],
            "broad_medium": b["broad_medium"],
            "shelves": b["shelves"],
            "countries": b["countries"],
            "thumb_abs": abs_p(b["thumb"]),
        }
        for b in data["books"]
    ]
    authors = [
        {
            "name": a["name"],
            "country": a["country"],
            **({"birth_year": a["birth_year"]} if a.get("birth_year") is not None else {}),
            **({"death_year": a["death_year"]} if a.get("death_year") is not None else {}),
            **({"bio_short": (a["bio_short"][:110].rsplit(" ", 1)[0].rstrip(",;:") + "…") if len(a["bio_short"]) > 110 else a["bio_short"]} if a.get("bio_short") else {}),
            "first_read_year": a["first_read_year"],
            "all_time_count": a["all_time_count"],
            "all_time_pages": a.get("all_time_pages", 0),
            "portrait_abs": abs_p(a["portrait_thumb"]),
        }
        for a in data["authors"]
    ]
    plates_abs = _resolve_inline_plates(data, out_root)

    payload = {
        "meta": data["meta"],
        "countries_geo": data["countries_geo"],
        "world_110m": world_110m,
        "reading_waves": READING_WAVES,
        "books": books,
        "authors": authors,
        "babel_plates": plates_abs,
    }
    json_blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-input="keyboard">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="stylesheet" href="{GOOGLE_FONTS_LINK}" />
<style>
{BABEL_TOKENS_CSS}

*, *::before, *::after {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; font-family: var(--font); line-height: 1.45; -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums; }}
img {{ display: block; max-width: 100%; }}
button {{ font-family: inherit; }}

.root {{ display: flex; flex-direction: column; width: 100%; }}
.stage {{
  --t-display: 30px; --t-heading: 18px; --t-body: 13px; --t-meta: 11px;
  position: relative; isolation: isolate;
  background: var(--bg); color: var(--ink); border: 1px solid var(--hairline); border-radius: var(--radius);
  padding: 16px; font-family: var(--font); font-size: var(--t-body); display: flex; flex-direction: column; gap: 14px;
}}

.t-display {{ margin: 0; font-size: var(--t-display); font-weight: 500; line-height: 1.04; letter-spacing: -.032em; color: var(--ink); font-variant-numeric: lining-nums tabular-nums; }}
.t-heading {{ margin: 0; font-size: var(--t-heading); font-weight: 500; line-height: 1.2; letter-spacing: -.02em; color: var(--ink); }}
.t-body {{ margin: 0; font-size: var(--t-body); color: var(--ink-secondary); }}
.eyebrow, .t-meta {{ font-size: var(--t-meta); font-weight: 500; line-height: 1.35; color: var(--ink-muted); font-variant-numeric: tabular-nums; }}
.eyebrow {{ text-transform: uppercase; letter-spacing: .09em; }}

.ambient-band {{ position: relative; overflow: visible; }}
.ambient-band > :not(.ambient-bg) {{ position: relative; z-index: 1; }}
.ambient-bg {{ position: absolute; inset: -14px -14px -8px -14px; z-index: 0; pointer-events: none; overflow: hidden; mix-blend-mode: multiply; }}
.ambient-bg img {{ width: 100%; height: 100%; object-fit: cover; filter: contrast(1.12) brightness(1.02); }}
.ambient-hero img {{ object-position: 60% 48%; opacity: .20; -webkit-mask-image: radial-gradient(ellipse 68% 66% at 60% 50%, #000 14%, rgba(0,0,0,.42) 52%, transparent 90%); mask-image: radial-gradient(ellipse 68% 66% at 60% 50%, #000 14%, rgba(0,0,0,.42) 52%, transparent 90%); }}
.ambient-mid img {{ object-position: center; opacity: .14; -webkit-mask-image: radial-gradient(ellipse 70% 68% at 54% 50%, #000 16%, rgba(0,0,0,.40) 54%, transparent 90%); mask-image: radial-gradient(ellipse 70% 68% at 54% 50%, #000 16%, rgba(0,0,0,.40) 54%, transparent 90%); }}

.top-controls {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }}
.period-readout {{ white-space: nowrap; }}
.period-readout strong {{ color: var(--ink); font-weight: 600; }}
.period-strip {{ padding-bottom: 12px; border-bottom: 1px solid var(--hairline); }}

/* Timeline Scrubber */
.scrubber {{ position: relative; user-select: none; outline: none; }}
.scrubber-inner {{ position: relative; margin-inline: 16px; }}
.scrubber-rail {{ position: relative; height: 24px; display: flex; align-items: center; cursor: grab; touch-action: none; }}
.scrubber.dragging .scrubber-rail {{ cursor: grabbing; }}
.scrubber-track {{ position: absolute; left: 0; right: 0; height: 2px; background: var(--hairline-strong); border-radius: 999px; }}
.scrubber-fill {{ position: absolute; left: 0; height: 2px; background: var(--accent); border-radius: 999px; pointer-events: none; }}
.scrubber-tick {{ position: absolute; top: 50%; width: 1px; height: 7px; background: var(--hairline-strong); transform: translate(-50%, -50%); pointer-events: none; }}
.scrubber-tick[data-passed="true"] {{ background: var(--accent); }}
.scrubber-thumb {{ position: absolute; top: 50%; width: 15px; height: 15px; border-radius: 50%; background: var(--surface); border: 2px solid var(--accent); box-shadow: 0 1px 4px rgb(28 24 19 / .18); transform: translate(-50%, -50%); pointer-events: none; }}
.scrubber[data-motion] .scrubber-thumb {{ transition: left 200ms var(--ease-out); }}
.scrubber[data-motion] .scrubber-fill {{ transition: width 200ms var(--ease-out); }}
.scrubber-labels {{ position: relative; height: 18px; margin-top: 1px; }}
.scrubber-lbl {{ position: absolute; top: 0; transform: translateX(-50%); border: 0; background: transparent; padding: 1px 3px; font-size: var(--t-meta); font-weight: 500; color: var(--ink-muted); cursor: pointer; white-space: nowrap; }}
.scrubber-lbl[aria-current="true"] {{ color: var(--ink); font-weight: 600; }}
.scrubber-lbl .yr-short {{ display: none; }}

.segment-scroll {{ max-width: 100%; overflow-x: auto; scrollbar-width: thin; }}
.segments {{ position: relative; isolation: isolate; display: inline-flex; width: max-content; padding: 2px; background: var(--surface-2); border-radius: var(--radius-pill); }}
.segments label {{ position: relative; display: grid; place-items: center; height: 26px; padding-inline: 9px; border-radius: var(--radius-pill); font-size: var(--t-meta); font-weight: 500; color: var(--ink-muted); cursor: pointer; white-space: nowrap; user-select: none; }}
.segments input {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}
.segments label:has(:checked) {{ color: var(--ink); font-weight: 600; }}
.indicator {{ position: absolute; z-index: -1; inset-block: 2px; left: 0; background: var(--surface); border: 1px solid var(--hairline); border-radius: var(--radius-pill); pointer-events: none; }}
.segments[data-motion] .indicator {{ transition: transform 200ms var(--ease-out), width 200ms var(--ease-out); }}
.btn-q {{ border: 1px solid var(--hairline-strong); background: transparent; color: var(--ink-secondary); border-radius: var(--radius-pill); padding: 4px 10px; font-size: var(--t-meta); font-weight: 500; cursor: pointer; }}
.btn-q:hover {{ background: var(--surface-2); color: var(--ink); }}

/* Hero & KPIs */
.hero-box {{ padding: 10px 6px 14px; display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr); gap: 16px; align-items: center; }}
.hero-covers {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; align-items: end; }}
.hc-btn {{ padding: 0; border: 0; background: none; cursor: pointer; aspect-ratio: 2 / 3; display: flex; align-items: flex-end; justify-content: center; }}
.hc-btn:nth-child(1) {{ transform: translateY(6px); }}
.hc-btn:nth-child(2) {{ transform: translateY(-6px); }}
.hc-btn:nth-child(3) {{ transform: translateY(2px); }}
.book-shell {{ position: relative; display: inline-flex; max-width: 100%; max-height: 100%; border-radius: 2px 3px 3px 2px; overflow: hidden; box-shadow: -3px 4px 12px rgb(28 24 19 / .18); }}
.book-shell img {{ width: 100%; height: 100%; object-fit: contain; }}
.book-shell::after {{ content: ""; position: absolute; inset: 0; pointer-events: none; background: linear-gradient(90deg, rgb(0 0 0 / .24) 0%, rgb(255 255 255 / .22) 4%, rgb(0 0 0 / .09) 7.5%, transparent 18%); }}

.kpis {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 14px 24px; flex-wrap: wrap; padding-block: 6px 4px; }}
.kpi {{ padding: 0; min-width: 92px; }}
.kpi-sub {{ font-size: var(--t-meta); color: var(--ink-secondary); margin-top: 2px; }}

/* Title-First Narrative Reading Waves (Pure Zero-Line Whitespace) */
.waves-grid {{
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px 28px; padding-top: 4px;
}}
.wave-item {{
  padding: 0;
  display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
}}
.wave-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.wave-title {{ font-size: 16px; font-weight: 500; letter-spacing: -.018em; line-height: 1.22; color: var(--ink); margin-top: 4px; }}
.wave-covs {{ display: flex; gap: 5px; align-items: flex-end; }}
.wave-covs img {{ width: 28px; height: 42px; object-fit: cover; border-radius: 2px; cursor: pointer; box-shadow: 0 2px 5px rgb(28 24 19 / .14); }}

.dossier-strip {{ display: none; padding: 10px 12px; background: var(--surface); border: 1px solid var(--hairline-strong); border-radius: var(--radius-sm); gap: 12px; align-items: start; }}
.dossier-strip.open {{ display: flex; }}
.dossier-strip img {{ width: 42px; height: 63px; object-fit: contain; border-radius: 2px; flex-shrink: 0; }}

/* Luminous Babel Star-Chart Constellation */
.const-box {{
  position: relative; isolation: isolate; overflow: clip;
  background: rgb(252 250 245 / .46); border: 1px solid var(--hairline);
  border-radius: var(--radius); padding: 14px;
}}
.g-edge {{ fill: none; stroke: #B5AA9A; transition: stroke 150ms var(--ease-out), stroke-opacity 150ms var(--ease-out); }}
.g-edge.lit {{ stroke: var(--accent); stroke-opacity: .88 !important; }}
.g-edge.dim {{ stroke-opacity: .07 !important; }}
.g-node {{ cursor: grab; transition: opacity 150ms var(--ease-out); }}
.g-node.dim {{ opacity: .16; }}

/* Cartography */
.atlas-split {{ display: grid; grid-template-columns: minmax(0, 1.38fr) minmax(210px, 0.92fr); gap: 14px; align-items: start; padding-block: 8px; }}
.globe-wrap {{ display: flex; flex-direction: column; align-items: center; }}
#inGlobe {{ width: 320px; height: 320px; max-width: 100%; display: block; cursor: grab; touch-action: none; }}
.list-head {{ display: grid; grid-template-columns: minmax(0, 1fr) 44px 62px; gap: 8px; padding: 0 8px 6px; border-bottom: 1px solid var(--hairline-strong); }}
.list-head span:nth-child(2), .list-head span:nth-child(3) {{ text-align: right; }}
.c-row {{ width: 100%; display: grid; grid-template-columns: minmax(0, 1fr) 44px 62px; gap: 8px; align-items: center; padding: 6px 8px; border: 0; border-bottom: 1px solid var(--hairline); background: transparent; color: var(--ink-secondary); font-size: var(--t-body); cursor: pointer; text-align: start; }}
.c-row:hover {{ background: var(--surface-2); color: var(--ink); }}
.c-row[data-active="true"] {{ background: var(--accent-soft); color: var(--accent); font-weight: 500; }}
.col-num {{ text-align: right; font-size: var(--t-meta); font-variant-numeric: tabular-nums; color: var(--ink-muted); }}
.c-row[data-active="true"] .col-num {{ color: var(--accent); }}

/* Author Portrait Gallery & FAQ */
.voices-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }}
.v-card {{
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: 5px;
  padding: 12px 8px; border: 1px solid var(--hairline); border-radius: var(--radius);
  background: rgb(252 250 245 / .7); color: inherit; cursor: pointer;
}}
.v-card[data-pillar="true"] {{ border-color: rgb(130 56 47 / .36); }}
.v-badge {{ font-size: 9.5px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; padding: 1px 6px; border-radius: var(--radius-pill); border: 1px solid var(--hairline); color: var(--ink-muted); }}
.v-card[data-pillar="true"] .v-badge {{ border-color: rgb(130 56 47 / .35); background: var(--accent-soft); color: var(--accent); }}
.v-av {{ width: 48px; height: 48px; border-radius: 50%; object-fit: cover; border: 1.5px solid var(--hairline-strong); }}
.v-card[data-pillar="true"] .v-av {{ border: 2px solid var(--accent); padding: 1px; background: var(--surface); }}
.v-mono {{ width: 48px; height: 48px; border-radius: 50%; background: var(--surface-2); display: grid; place-items: center; font-size: var(--t-meta); font-weight: 600; color: var(--ink-muted); }}
.v-name {{ font-size: 12px; font-weight: 600; color: var(--ink); max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}

.faq-list {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 20px; border-top: 1px solid var(--hairline-strong); padding-top: 12px; }}
.faq-card {{ padding: 10px 0; border-bottom: 1px solid var(--hairline); }}
.faq-val {{ font-size: 15px; font-weight: 600; color: var(--ink); margin-top: 2px; }}

.sec-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 12px; font-size: var(--t-meta); color: var(--ink-muted); margin-bottom: 6px; }}
.leg-i {{ display: inline-flex; align-items: center; gap: 5px; }}
.sw {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; }}
.sw-ring {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; background: var(--bg); border: 2px solid var(--accent); }}
.sw-line {{ width: 12px; height: 2px; display: inline-block; }}

.view-panel {{ display: none; flex-direction: column; gap: 14px; }}
.view-panel.active {{ display: flex; }}

.tab-short {{ display: none; }}
@media (max-width: 560px) {{
  .hero-box, .atlas-split, .waves-grid, .faq-list {{ grid-template-columns: 1fr; }}
  .kpis {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
  .voices-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .scrubber-lbl .yr-full, .tab-full {{ display: none; }}
  .scrubber-lbl .yr-short, .tab-short {{ display: inline; }}
  .segments label {{ padding: 4px 8px; font-size: 11px; }}
}}
html[data-input="keyboard"] *, html[data-input="keyboard"] *::before, html[data-input="keyboard"] *::after {{ transition-duration: 0s !important; animation-duration: 0s !important; }}
</style>
</head>
<body>
<div class="root">
  <div class="stage">
    <div class="top-controls">
      <div class="segment-scroll">
        <div class="segments" id="viewGroup" role="radiogroup" aria-label="Exhibition view">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="view" value="waves" checked /><span>Waves</span></label>
          <label><input type="radio" name="view" value="cartography" /><span><span class="tab-full">3D Globe &amp; Atlas</span><span class="tab-short">Atlas</span></span></label>
          <label><input type="radio" name="view" value="cadence" /><span><span class="tab-full">Cadence &amp; Chrono</span><span class="tab-short">Cadence</span></span></label>
          <label><input type="radio" name="view" value="graph" /><span><span class="tab-full">Constellation</span><span class="tab-short">Links</span></span></label>
          <label><input type="radio" name="view" value="voices" /><span><span class="tab-full">Voices &amp; Q&amp;A</span><span class="tab-short">Voices</span></span></label>
        </div>
      </div>
      <span class="eyebrow period-readout" id="periodBadge"></span>
    </div>

    <div class="period-strip">
      <div class="scrubber" id="periodSlider" role="slider" tabindex="0" aria-label="Drag or click to scrub reading period"></div>
    </div>

    <div class="dossier-strip" id="dossierStrip"></div>

    <!-- TAB 1: OVERVIEW + TITLE-FIRST READING WAVES -->
    <div class="view-panel active" id="view-waves">
      <div class="ambient-band hero-box">
        <div class="ambient-bg ambient-hero" id="ambientHero" aria-hidden="true"></div>
        <div>
          <div class="eyebrow" id="heroEyebrow"></div>
          <h1 class="t-display" id="heroTitle" style="margin-top:4px;"></h1>
          <p class="t-body" id="heroLead" style="margin-top:6px;"></p>
        </div>
        <div class="hero-covers" id="heroCovers"></div>
      </div>

      <div class="kpis">
        <div class="kpi"><div class="t-display" id="kBooks">—</div><div class="eyebrow" style="margin-top:3px;">Books</div><div class="kpi-sub" id="kBooksSub"></div></div>
        <div class="kpi"><div class="t-display" id="kPages">—</div><div class="eyebrow" style="margin-top:3px;">Pages</div><div class="kpi-sub" id="kPagesSub"></div></div>
        <div class="kpi"><div class="t-display" id="kAuthors">—</div><div class="eyebrow" style="margin-top:3px;">Authors</div><div class="kpi-sub" id="kAuthorsSub"></div></div>
        <div class="kpi"><div class="t-display" id="kCountries">—</div><div class="eyebrow" style="margin-top:3px;">Countries</div><div class="kpi-sub" id="kCountriesSub"></div></div>
      </div>

      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow">Thematic Reading Waves</div>
            <div class="t-heading" id="wavesTitle" style="margin-top:2px;"></div>
          </div>
          <span class="t-meta">Click any cover to inspect</span>
        </div>
        <div class="waves-grid" id="wavesGrid"></div>
      </div>
    </div>

    <!-- TAB 2: NATURAL EARTH 110m — 3D GLOBE & 2D CHOROPLETH -->
    <div class="view-panel ambient-band" id="view-cartography">
      <div class="ambient-bg ambient-mid" id="ambientMid" aria-hidden="true"></div>
      <div class="sec-head" style="margin-bottom:0;">
        <div>
          <div class="eyebrow">Natural Earth 110m Cartography</div>
          <div class="t-heading" id="atlasTitle" style="margin-top:2px;"></div>
        </div>
        <div class="segments" id="mapModeGroup" role="radiogroup" aria-label="Projection">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="mapMode" value="globe" checked /><span>3D Globe</span></label>
          <label><input type="radio" name="mapMode" value="atlas" /><span>2D Choropleth</span></label>
        </div>
      </div>
      <div class="atlas-split">
        <div>
          <div id="mapStage"></div>
          <div id="atlasDetail" style="margin-top:10px;"></div>
        </div>
        <div>
          <div class="list-head eyebrow"><span>Country</span><span>Books</span><span>Pages</span></div>
          <div id="countryLedger"></div>
          <div id="countryMore" style="margin-top:8px;text-align:right;"></div>
        </div>
      </div>
    </div>

    <!-- TAB 3: CADENCE (BEADS / CURVE / CROSSOVER) + 90-DEG STRAIGHT CHRONOSCOPE -->
    <div class="view-panel" id="view-cadence">
      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow">Cadence &amp; Curves</div>
            <div class="t-heading" id="cadenceTitle" style="margin-top:2px;"></div>
          </div>
          <div class="segments" id="cadenceGroup" role="radiogroup" aria-label="Cadence view">
            <span class="indicator" aria-hidden="true"></span>
            <label><input type="radio" name="cadence" value="beads" checked /><span id="cadFirst">Reading Beads</span></label>
            <label><input type="radio" name="cadence" value="curve" /><span id="cadSecond">Volume Curve</span></label>
            <label><input type="radio" name="cadence" value="formats" /><span>Crossover</span></label>
          </div>
        </div>
        <div class="legend" id="cadenceLegend"></div>
        <div id="cadenceSvg"></div>
        <div class="t-meta" id="cadenceHover"></div>
      </div>

      <div style="padding-top:12px;border-top:1px solid var(--hairline-strong);">
        <div class="sec-head">
          <div>
            <div class="eyebrow">Exhibition Chronoscope</div>
            <div class="t-heading" id="chronoTitle" style="margin-top:2px;"></div>
          </div>
          <span class="eyebrow" id="chronoSub"></span>
        </div>
        <div id="chronoSvg"></div>
      </div>
    </div>

    <!-- TAB 4: BABEL LUMINOUS THEMATIC CONSTELLATION -->
    <div class="view-panel ambient-band" id="view-graph">
      <div class="ambient-bg ambient-mid" id="ambientGraph" aria-hidden="true"></div>
      <div class="sec-head" style="margin-bottom:0;">
        <div>
          <div class="eyebrow">Taxonomy &amp; Co-Occurrence</div>
          <div class="t-heading" id="graphTitle" style="margin-top:2px;"></div>
        </div>
        <span class="t-meta">Drag stars &middot; hover to isolate links</span>
      </div>
      <div class="const-box">
        <div id="graphStage"></div>
        <div class="t-meta" id="graphNote" style="margin-top:6px;"></div>
      </div>
    </div>

    <!-- TAB 5: VOICES PORTRAIT GALLERY & COMPUTED ARCHIVE Q&A -->
    <div class="view-panel ambient-band" id="view-voices">
      <div class="ambient-bg ambient-mid" id="ambientVoices" aria-hidden="true"></div>
      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow">Voices</div>
            <div class="t-heading" id="voicesTitle" style="margin-top:2px;"></div>
          </div>
          <div class="segments" id="voicesGroup" role="radiogroup" aria-label="Filter voices">
            <span class="indicator" aria-hidden="true"></span>
            <label><input type="radio" name="vFilter" value="all" checked /><span id="vfAll">All</span></label>
            <label><input type="radio" name="vFilter" value="returning" /><span id="vfRet">Returning</span></label>
            <label><input type="radio" name="vFilter" value="new" /><span id="vfNew">New</span></label>
          </div>
        </div>
        <div class="voices-grid" id="voicesGrid"></div>
      </div>

      <div>
        <div class="eyebrow" style="margin-bottom:4px;">Archive Q&amp;A &amp; Curiosities</div>
        <div class="faq-list" id="faqList"></div>
      </div>
    </div>
  </div>
</div>

<script>
const DATA = {json_blob};
const ALL = DATA.books;
const BY_ID = Object.fromEntries(ALL.map(b => [b.id, b]));
const AUTH_BY = Object.fromEntries(DATA.authors.map(a => [a.name, a]));
const YEARS = [...DATA.meta.years].sort((a, b) => a - b);
const PERIODS = ["all", ...YEARS.map(String)];
const LATEST = YEARS[YEARS.length - 1];
const FIRST = YEARS[0];
const DEG = Math.PI / 180;

const docEl = document.documentElement;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
document.addEventListener("pointerdown", () => {{ docEl.dataset.input = "pointer"; }}, true);
document.addEventListener("keydown", () => {{ docEl.dataset.input = "keyboard"; }}, true);
const canAnimate = () => !reducedMotion.matches && docEl.dataset.input === "pointer";

const nf = new Intl.NumberFormat("en-US");
const fmt = n => n == null ? "—" : nf.format(n);
const fmtYr = y => y == null ? "Undated" : (y < 0 ? `${{Math.abs(y)}} BCE` : String(y));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
const initMono = s => s.split(/\\s+/).filter(Boolean).slice(0,2).map(w => w[0].toUpperCase()).join("") || "?";

let curPeriod = String(LATEST);
let curView = "waves";
let mapMode = "globe";
let cadMode = "beads";
let vFilter = "all";
let selCountry = null;
let showAllCountries = false;

const AUTH_YRS = (() => {{
  const m = new Map();
  ALL.forEach(b => b.authors.forEach(a => {{
    if (!m.has(a)) m.set(a, new Set());
    m.get(a).add(b.year);
    (b.reread_dates || []).forEach(rd => m.get(a).add(Number(rd.slice(0, 4))));
  }}));
  return m;
}})();

const WD_JS = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
function booksInYr(yr) {{
  const out = [];
  ALL.forEach(b => {{
    if (b.year === yr) out.push(b);
    (b.reread_dates || []).forEach(rd => {{
      if (Number(rd.slice(0, 4)) === yr) {{
        const d = new Date(rd + "T00:00:00");
        out.push({{ ...b, date_read: rd, year: yr, month: Number(rd.slice(5, 7)), weekday: WD_JS[d.getDay()], is_reread: true }});
      }}
    }});
  }});
  return out;
}}

function mountPlates() {{
  const bp = DATA.babel_plates || {{}};
  if (bp.horizon) document.getElementById("ambientHero").innerHTML = `<img src="${{bp.horizon}}" alt="" />`;
  if (bp.observatory || bp.chasm) document.getElementById("ambientMid").innerHTML = `<img src="${{bp.observatory || bp.chasm}}" alt="" />`;
  if (bp.bridges || bp.stair_mirror) document.getElementById("ambientGraph").innerHTML = `<img src="${{bp.bridges || bp.stair_mirror}}" alt="" />`;
  if (bp.atrium) document.getElementById("ambientVoices").innerHTML = `<img src="${{bp.atrium}}" alt="" />`;
}}

function inspectBook(id) {{
  const b = BY_ID[id]; if (!b) return;
  const el = document.getElementById("dossierStrip");
  const stars = b.rating ? "★".repeat(b.rating) : "Unrated";
  const tr = b.translators.length ? ` · Tr: ${{esc(b.translators.join(", "))}}` : "";
  const rr = (b.read_count || 1) > 1 ? ` · Read ${{b.read_count}}×${{(b.reread_dates || []).length ? " (" + b.reread_dates.join(", ") + ")" : ""}}` : "";
  el.innerHTML = `
    <img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" />
    <div style="flex:1;min-width:0;">
      <div style="font-size:var(--t-body);font-weight:600;color:var(--ink);">${{esc(b.title)}}</div>
      <div class="t-meta" style="color:var(--ink-secondary);margin-top:2px;">${{b.authors.map(an => `<button type="button" style="border:0;background:none;padding:0;color:var(--accent);font:inherit;cursor:pointer;text-decoration:underline;" onclick="inspectAuthor('${{esc(an).replace(/'/g, "\\\\'")}}')">${{esc(an)}}</button>`).join(", ")}}${{b.countries.length ? " · " + esc(b.countries.join(", ")) : ""}}${{tr}}</div>
      <div class="t-meta" style="margin-top:3px;">${{b.date_read}} &middot; ${{fmt(b.pages)}}p &middot; ${{fmtYr(b.original_publish_year)}} &middot; ${{b.language}} &middot; ${{b.format}} &middot; ${{stars}}${{rr}}</div>
    </div>
    <button class="btn-q" type="button" onclick="document.getElementById('dossierStrip').classList.remove('open')">Close</button>
  `;
  el.classList.add("open");
}}

function inspectAuthor(name) {{
  const a = AUTH_BY[name]; if (!a) return;
  const el = document.getElementById("dossierStrip");
  const yr = curPeriod === "all" ? null : Number(curPeriod);
  const allB = ALL.filter(b => b.authors.includes(name)).sort((x, y) => y.date_read.localeCompare(x.date_read));
  const life = a.birth_year != null && a.death_year != null ? `${{fmtYr(a.birth_year)}}–${{fmtYr(a.death_year)}}` : (a.birth_year != null ? `b. ${{fmtYr(a.birth_year)}}` : "");
  const metaLine = [a.country || "—", life, `${{allB.length}} vol · ${{fmt(a.all_time_pages)}}p`].filter(Boolean).join(" · ");
  const chips = allB.map(b => {{
    const hi = yr != null && (b.year === yr || (b.reread_dates || []).some(rd => Number(rd.slice(0, 4)) === yr));
    return `<button type="button" onclick="inspectBook(${{b.id}})" style="border:1px solid ${{hi ? 'var(--accent)' : 'var(--hairline-strong)'}};background:${{hi ? 'var(--accent-soft)' : 'var(--bg)'}};color:${{hi ? 'var(--accent)' : 'var(--ink-secondary)'}};border-radius:999px;padding:2px 8px;font-size:10.5px;font-weight:${{hi ? 600 : 400}};cursor:pointer;">${{esc(b.short_title)}} (${{b.year}})</button>`;
  }}).join("");
  el.innerHTML = `
    ${{a.portrait_abs ? `<img src="${{a.portrait_abs}}" alt="${{esc(name)}}" style="width:48px;height:48px;border-radius:50%;object-fit:cover;border:2px solid var(--accent);" />` : ""}}
    <div style="flex:1;min-width:0;">
      <div style="font-size:var(--t-body);font-weight:600;color:var(--ink);">${{esc(name)}} <span class="t-meta" style="font-weight:400;">&middot; ${{esc(metaLine)}}</span></div>
      ${{a.bio_short ? `<div class="t-meta" style="color:var(--ink-secondary);margin-top:3px;">${{esc(a.bio_short)}}</div>` : ""}}
      <div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px;">${{chips}}</div>
    </div>
    <button class="btn-q" type="button" onclick="document.getElementById('dossierStrip').classList.remove('open')">Close</button>
  `;
  el.classList.add("open");
}}

// Timeline Scrubber
let setScrubberPeriod = () => {{}};
function initPeriodSlider() {{
  const scrubber = document.getElementById("periodSlider");
  const maxIdx = Math.max(1, PERIODS.length - 1), pctOf = idx => (idx / maxIdx) * 100;
  scrubber.innerHTML = `
    <div class="scrubber-inner">
      <div class="scrubber-rail"><div class="scrubber-track"></div><div class="scrubber-fill"></div>
        ${{PERIODS.map((val, i) => `<span class="scrubber-tick" style="left:${{pctOf(i).toFixed(4)}}%"></span>`).join("")}}
        <div class="scrubber-thumb"></div>
      </div>
      <div class="scrubber-labels">
        ${{PERIODS.map((val, i) => `<button class="scrubber-lbl" type="button" data-val="${{val}}" style="left:${{pctOf(i).toFixed(4)}}%" aria-current="${{val === curPeriod}}"><span class="yr-full">${{val === "all" ? "All" : val}}</span><span class="yr-short">${{val === "all" ? "All" : "'" + val.slice(2)}}</span></button>`).join("")}}
      </div>
    </div>
  `;
  const rail = scrubber.querySelector(".scrubber-rail"), fill = scrubber.querySelector(".scrubber-fill"), thumb = scrubber.querySelector(".scrubber-thumb");
  const ticks = [...scrubber.querySelectorAll(".scrubber-tick")], labels = [...scrubber.querySelectorAll(".scrubber-lbl")];
  function paint(pct, idx, anim = false) {{
    scrubber.toggleAttribute("data-motion", anim && canAnimate());
    const p = `${{pct.toFixed(4)}}%`; thumb.style.left = p; fill.style.width = p;
    ticks.forEach((t, i) => t.setAttribute("data-passed", String(i <= idx)));
    labels.forEach((l, i) => l.setAttribute("aria-current", String(i === idx)));
  }}
  const snapTo = (val, anim = false) => {{ const idx = Math.max(0, PERIODS.indexOf(val)); paint(pctOf(idx), idx, anim); }};
  let raf = null;
  function commit(val) {{ if (val === curPeriod) return; curPeriod = val; selCountry = null; showAllCountries = false; if (raf) cancelAnimationFrame(raf); raf = requestAnimationFrame(() => {{ raf = null; renderCurrent(); }}); }}
  function select(val, anim = true) {{ snapTo(val, anim); if (val !== curPeriod) {{ curPeriod = val; selCountry = null; showAllCountries = false; renderCurrent(); }} }}
  setScrubberPeriod = select;
  const fracX = x => {{ const r = rail.getBoundingClientRect(); return Math.max(0, Math.min(1, (x - r.left) / Math.max(1, r.width))); }};
  let drag = false;
  rail.addEventListener("pointerdown", e => {{ if (e.button !== 0) return; drag = true; scrubber.classList.add("dragging"); rail.setPointerCapture(e.pointerId); const f = fracX(e.clientX), i = Math.round(f * maxIdx); paint(f * 100, i, false); commit(PERIODS[i]); }});
  rail.addEventListener("pointermove", e => {{ if (!drag) return; const f = fracX(e.clientX), i = Math.round(f * maxIdx); paint(f * 100, i, false); commit(PERIODS[i]); }});
  const endD = e => {{ if (!drag) return; drag = false; scrubber.classList.remove("dragging"); if (rail.hasPointerCapture(e.pointerId)) rail.releasePointerCapture(e.pointerId); snapTo(curPeriod, true); }};
  rail.addEventListener("pointerup", endD); rail.addEventListener("pointercancel", endD);
  labels.forEach(b => b.addEventListener("click", () => select(b.dataset.val, true)));
  snapTo(curPeriod, false);
}}

const segUpdaters = [];
function wireSegments() {{
  document.querySelectorAll(".segments").forEach(group => {{
    const ind = group.querySelector(".indicator");
    function pos(anim = false) {{
      const sel = group.querySelector(":checked")?.closest("label");
      if (!sel || !ind || sel.offsetWidth === 0) return;
      group.toggleAttribute("data-motion", anim && canAnimate());
      ind.style.width = `${{sel.offsetWidth}}px`; ind.style.transform = `translateX(${{sel.offsetLeft}}px)`;
    }}
    segUpdaters.push(pos);
    group.addEventListener("change", ({{ target }}) => {{
      const {{ name, value }} = target;
      if (name === "view") {{
        curView = value;
        document.querySelectorAll(".view-panel").forEach(p => p.classList.remove("active"));
        document.getElementById("view-" + value).classList.add("active");
        renderCurrent(); segUpdaters.forEach(fn => fn(false));
      }} else if (name === "mapMode") {{ mapMode = value; renderCartoTab(getVM()); }}
      else if (name === "cadence") {{ cadMode = value; renderCadenceTab(getVM()); }}
      else if (name === "vFilter") {{ vFilter = value; renderVoicesTab(getVM()); }}
      pos(true);
    }});
    const ro = new ResizeObserver(() => pos(false));
    group.querySelectorAll("label").forEach(l => ro.observe(l));
    pos(false);
  }});
}}

function getVM() {{
  const isAll = curPeriod === "all", yr = isAll ? null : Number(curPeriod);
  const books = isAll ? ALL : booksInYr(yr);
  const prev = (!isAll && YEARS.includes(yr - 1)) ? booksInYr(yr - 1) : null;
  const pages = books.reduce((a, b) => a + b.pages, 0);
  const amap = new Map();
  books.forEach(b => b.authors.forEach(an => {{
    if (!amap.has(an)) amap.set(an, {{ name: an, books: [], pages: 0 }});
    amap.get(an).books.push(b); amap.get(an).pages += b.pages;
  }}));
  const authors = [...amap.values()].map(a => ({{ ...a, meta: AUTH_BY[a.name] || {{}}, count: a.books.length, isNew: !isAll && (AUTH_BY[a.name]?.first_read_year === yr) }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages || a.name.localeCompare(b.name));
  const cmap = new Map();
  books.forEach(b => b.countries.forEach(c => {{
    if (!DATA.countries_geo[c]) return;
    if (!cmap.has(c)) cmap.set(c, {{ country: c, geo: DATA.countries_geo[c], books: [], pages: 0, authors: new Set() }});
    const e = cmap.get(c); e.books.push(b); e.pages += b.pages;
    b.authors.forEach(an => {{ if (AUTH_BY[an]?.country === c) e.authors.add(an); }});
  }}));
  const countries = [...cmap.values()].map(c => ({{ ...c, count: c.books.length, authorList: [...c.authors] }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages || a.country.localeCompare(b.country));
  const smap = new Map();
  books.forEach(b => new Set(b.shelves).forEach(s => smap.set(s, (smap.get(s) || 0) + 1)));
  const shelves = [...smap.entries()].sort((a, b) => b[1] - a[1]);
  return {{ isAll, yr, books, prev, pages, authors, countries, shelves }};
}}

function renderBadge(v) {{
  document.getElementById("periodBadge").innerHTML = v.isAll
    ? `<strong>All time</strong> &middot; ${{fmt(v.books.length)}}b &middot; ${{fmt(v.pages)}}p`
    : `<strong>${{v.yr}}</strong> &middot; ${{fmt(v.books.length)}}b &middot; ${{fmt(v.pages)}}p`;
}}

// TAB 1: WAVES & OVERVIEW
function renderWavesTab(v) {{
  renderBadge(v);
  document.getElementById("heroEyebrow").textContent = v.isAll ? `SAPIENTIA LIBRARY · ${{FIRST}}–${{LATEST}}` : `SAPIENTIA LIBRARY · ${{v.yr}}`;
  document.getElementById("heroTitle").textContent = v.isAll ? "A decade in books." : "Your year in books.";
  const virtPct = Math.round(100 * v.books.filter(b => b.format === "virtual").length / Math.max(1, v.books.length));
  document.getElementById("heroLead").textContent = v.isAll ? `${{fmt(v.books.length)}} volumes and ${{fmt(v.pages)}} pages across ${{YEARS.length}} years.` : `${{fmt(v.books.length)}} volumes (${{fmt(v.pages)}} pages), ${{virtPct}}% virtual.`;

  const picks = [], seenA = new Set();
  for (const b of [...v.books].sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages)) {{
    const k = b.authors[0] || b.id; if (!seenA.has(k) && b.thumb_abs) {{ picks.push(b); seenA.add(k); }} if (picks.length === 3) break;
  }}
  document.getElementById("heroCovers").innerHTML = picks.map(b => `<button class="hc-btn" type="button" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})"><span class="book-shell"><img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" /></span></button>`).join("");

  document.getElementById("kBooks").textContent = fmt(v.books.length);
  document.getElementById("kPages").textContent = fmt(v.pages);
  document.getElementById("kAuthors").textContent = fmt(v.authors.length);
  document.getElementById("kCountries").textContent = fmt(v.countries.length);
  document.getElementById("kBooksSub").textContent = (!v.isAll && v.prev && v.prev.length) ? `${{Math.round(100*(v.books.length-v.prev.length)/v.prev.length) >= 0 ? "+" : ""}}${{Math.round(100*(v.books.length-v.prev.length)/v.prev.length)}}% vs ${{v.yr - 1}}` : (v.isAll ? `${{YEARS.length}} active years` : "Single year");
  document.getElementById("kPagesSub").textContent = `avg ${{Math.round(v.pages / Math.max(1, v.books.length))}}p/book`;
  const newA = v.authors.filter(a => a.isNew).length;
  document.getElementById("kAuthorsSub").textContent = v.isAll ? "distinct voices" : `${{newA}} new (${{v.authors.length ? Math.round(100 * newA / v.authors.length) : 0}}%)`;
  document.getElementById("kCountriesSub").textContent = `${{new Set(v.countries.map(c => c.geo.continent)).size}} continents`;

  const waves = DATA.reading_waves[curPeriod] || [];
  document.getElementById("wavesTitle").textContent = v.isAll ? "How your reading evolved (2016–2026)" : `The waves of ${{v.yr}}`;
  document.getElementById("wavesGrid").innerHTML = waves.map(w => {{
    const bs = v.books.filter(b => b.date_read >= w.start && b.date_read <= w.end);
    const pg = bs.reduce((a, b) => a + b.pages, 0);
    const covs = [], sa = new Set();
    for (const b of [...bs].sort((a, b) => b.pages - a.pages)) {{ const k = b.authors[0] || b.id; if (!sa.has(k) && b.thumb_abs) {{ covs.push(b); sa.add(k); }} if (covs.length === 5) break; }}
    while (covs.length < 5 && covs.length < bs.length) {{ const nxt = bs.find(b => !covs.includes(b) && b.thumb_abs); if (!nxt) break; covs.push(nxt); }}
    return `
      <div class="wave-item">
        <div>
          <div class="wave-top"><span class="eyebrow">ACT ${{w.num}}</span><span class="t-meta">${{esc(w.range)}}</span></div>
          <div class="wave-title">${{esc(w.title)}}</div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:10px;flex-wrap:wrap;">
          <div class="wave-covs">${{covs.map(b => `<img src="${{b.thumb_abs}}" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})" alt="${{esc(b.short_title)}}" />`).join("")}}</div>
          <span class="t-meta">${{bs.length}}b &middot; ${{fmt(pg)}}p</span>
        </div>
      </div>
    `;
  }}).join("");
}}

// TAB 2: NATURAL EARTH 110m — 3D GLOBE & 2D CHOROPLETH
const WORLD_SUB = DATA.world_110m.map(feat => ({{ n: feat.n, p: feat.p.map(ring => {{ const out = []; for (let i = 0; i < ring.length; i++) {{ const [lo0, la0] = ring[i], [lo1, la1] = ring[(i + 1) % ring.length]; out.push([lo0 * DEG, la0 * DEG]); const dLo = lo1 - lo0, dLa = la1 - la0, st = Math.max(1, Math.ceil(Math.max(Math.abs(dLo), Math.abs(dLa)) / 7)); if (st > 1 && Math.abs(dLo) < 180) for (let s = 1; s < st; s++) out.push([(lo0 + dLo * s / st) * DEG, (la0 + dLa * s / st) * DEG]); }} return out; }}) }}));
const GL = {{ lon: 115, lat: 30, counts: new Map(), maxC: 1 }};
function rotPt(lon, lat, l0, p0) {{ const d = lon - l0, cl = Math.cos(lat), sl = Math.sin(lat), c0 = Math.cos(p0), s0 = Math.sin(p0), cd = Math.cos(d); return [cl * Math.sin(d), c0 * sl - s0 * cl * cd, s0 * sl + c0 * cl * cd]; }}
function clipHemi(pts) {{
  let anyP = false, allP = true; for (let i = 0; i < pts.length; i++) {{ if (pts[i][2] > 0) anyP = true; else allP = false; }}
  if (!anyP) return null; if (allP) return pts;
  const out = [];
  for (let i = 0; i < pts.length; i++) {{
    const a = pts[i], b = pts[(i + 1) % pts.length], inA = a[2] >= 0, inB = b[2] >= 0;
    if (inA && inB) out.push(b);
    else if (inA && !inB) {{ const t = a[2] / (a[2] - b[2]); let xi = a[0] + t * (b[0] - a[0]), yi = a[1] + t * (b[1] - a[1]); const h = Math.hypot(xi, yi) || 1; out.push([xi / h, yi / h, 0, true]); }}
    else if (!inA && inB) {{
      const t = a[2] / (a[2] - b[2]); let xi = a[0] + t * (b[0] - a[0]), yi = a[1] + t * (b[1] - a[1]); const h = Math.hypot(xi, yi) || 1;
      const ent = [xi / h, yi / h, 0, true], prev = out[out.length - 1];
      if (prev && prev[3]) {{ const a0 = Math.atan2(prev[1], prev[0]), a1 = Math.atan2(ent[1], ent[0]), dA = ((a1 - a0 + Math.PI * 3) % (Math.PI * 2)) - Math.PI, st = Math.max(1, Math.ceil(Math.abs(dA) / 0.15)); for (let s = 1; s < st; s++) {{ const ang = a0 + dA * (s / st); out.push([Math.cos(ang), Math.sin(ang), 0]); }} }}
      out.push(ent, b);
    }}
  }}
  return out.length >= 3 ? out : null;
}}
function toneHex(cnt, maxC, isSel) {{ if (isSel) return "#82382F"; const r = cnt / Math.max(1, maxC); return r >= 0.66 ? "#3F2524" : (r >= 0.35 ? "#704039" : (r >= 0.16 ? "#945B4D" : "#AC7B6B")); }}
function drawInGlobe() {{
  const c = document.getElementById("inGlobe"); if (!c) return;
  const size = 320, dpr = Math.min(2, window.devicePixelRatio || 1);
  if (c.width !== size * dpr) {{ c.width = size * dpr; c.height = size * dpr; }}
  const ctx = c.getContext("2d"); ctx.save(); ctx.scale(dpr, dpr); ctx.clearRect(0, 0, size, size);
  const cx = size / 2, cy = size / 2, R = size * 0.445, l0 = GL.lon * DEG, p0 = GL.lat * DEG;
  const g = ctx.createRadialGradient(cx - R * 0.28, cy - R * 0.28, R * 0.12, cx, cy, R * 1.05);
  g.addColorStop(0, "#FBF8F1"); g.addColorStop(0.75, "#EFEAE0"); g.addColorStop(1, "#E2DACB");
  ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = "#B9B0A1"; ctx.lineWidth = 1; ctx.stroke();
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2); ctx.clip();
  ctx.strokeStyle = "rgba(185, 176, 161, 0.38)"; ctx.lineWidth = 0.65;
  for (let la = -60; la <= 60; la += 30) {{ ctx.beginPath(); let pen = false; for (let lo = -180; lo <= 180; lo += 6) {{ const [x, y, z] = rotPt(lo * DEG, la * DEG, l0, p0); if (z >= 0) {{ const px = cx + x * R, py = cy - y * R; if (!pen) {{ ctx.moveTo(px, py); pen = true; }} else ctx.lineTo(px, py); }} else pen = false; }} ctx.stroke(); }}
  for (let lo = -150; lo <= 180; lo += 30) {{ ctx.beginPath(); let pen = false; for (let la = -85; la <= 85; la += 6) {{ const [x, y, z] = rotPt(lo * DEG, la * DEG, l0, p0); if (z >= 0) {{ const px = cx + x * R, py = cy - y * R; if (!pen) {{ ctx.moveTo(px, py); pen = true; }} else ctx.lineTo(px, py); }} else pen = false; }} ctx.stroke(); }}
  for (let f = 0; f < WORLD_SUB.length; f++) {{
    const feat = WORLD_SUB[f], cnt = GL.counts.get(feat.n) || 0, isSel = feat.n === selCountry;
    ctx.fillStyle = cnt ? toneHex(cnt, GL.maxC, isSel) : "#E5DFD3"; ctx.strokeStyle = isSel ? "#1C1B19" : (cnt ? "#F5F1E8" : "#CFC7B9"); ctx.lineWidth = isSel ? 1.05 : 0.55;
    for (let r = 0; r < feat.p.length; r++) {{ const cl = clipHemi(feat.p[r].map(([lo, la]) => rotPt(lo, la, l0, p0))); if (!cl) continue; ctx.beginPath(); for (let i = 0; i < cl.length; i++) {{ const px = cx + cl[i][0] * R, py = cy - cl[i][1] * R; if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py); }} ctx.closePath(); ctx.fill(); ctx.stroke(); }}
  }}
  if (selCountry && DATA.countries_geo[selCountry]) {{ const cg = DATA.countries_geo[selCountry], [x, y, z] = rotPt(cg.lon * DEG, cg.lat * DEG, l0, p0); if (z > 0.05) {{ const px = cx + x * R, py = cy - y * R; ctx.beginPath(); ctx.arc(px, py, 7.5, 0, Math.PI * 2); ctx.strokeStyle = "#82382F"; ctx.lineWidth = 1.4; ctx.stroke(); ctx.beginPath(); ctx.arc(px, py, 2.8, 0, Math.PI * 2); ctx.fillStyle = "#FCFAF5"; ctx.fill(); ctx.stroke(); }} }}
  ctx.restore(); ctx.restore();
}}
function projNE(lonD, latD, W, H) {{ const lo = lonD * DEG, la = latD * DEG, p2 = la * la, p4 = p2 * p2; return [(lo * (0.8707 - 0.131979 * p2 - 0.013791 * p4 + 0.003971 * p4 * p2 - 0.001529 * p4 * p4) / 2.74 + 1) * 0.5 * W, (1.39 - la * (1.007226 + 0.015085 * p2 - 0.044475 * p4 + 0.028874 * p4 * p2 - 0.005916 * p4 * p4)) / 2.40 * H]; }}

function renderCartoTab(v) {{
  renderBadge(v); if (!v.countries.length) return;
  if (!selCountry || !v.countries.some(c => c.country === selCountry)) selCountry = v.countries[0].country;
  document.getElementById("atlasTitle").textContent = `${{v.countries.length}} countries across ${{new Set(v.countries.map(c => c.geo.continent)).size}} continents`;
  const countMap = new Map(v.countries.map(c => [c.country, c.count])), maxC = v.countries[0].count, cur = v.countries.find(c => c.country === selCountry) || v.countries[0], st = document.getElementById("mapStage");
  if (mapMode === "globe") {{
    if (!document.getElementById("inGlobe")) {{
      st.innerHTML = `<div class="globe-wrap"><canvas id="inGlobe" width="320" height="320"></canvas><div class="t-meta" style="margin-top:4px;">Drag to rotate globe &middot; click any country row to focus</div></div>`;
      const c = document.getElementById("inGlobe"); let dr = false, sx = 0, sy = 0, sLo = 0, sLa = 0;
      c.addEventListener("pointerdown", e => {{ dr = true; sx = e.clientX; sy = e.clientY; sLo = GL.lon; sLa = GL.lat; c.setPointerCapture(e.pointerId); }});
      c.addEventListener("pointermove", e => {{ if (!dr) return; GL.lon = sLo - (e.clientX - sx) * 0.45; GL.lat = Math.max(-65, Math.min(65, sLa + (e.clientY - sy) * 0.38)); drawInGlobe(); }});
      const up = e => {{ if (!dr) return; dr = false; if (c.hasPointerCapture(e.pointerId)) c.releasePointerCapture(e.pointerId); }};
      c.addEventListener("pointerup", up); c.addEventListener("pointercancel", up);
    }}
    GL.counts = countMap; GL.maxC = maxC; GL.lon = cur.geo.lon; GL.lat = Math.max(-60, Math.min(60, cur.geo.lat)); drawInGlobe();
  }} else {{
    const W = 440, H = 228;
    let svg = `<svg width="100%" height="228" viewBox="0 0 ${{W}} ${{H}}">`;
    DATA.world_110m.forEach(feat => {{
      const cnt = countMap.get(feat.n) || 0, isSel = feat.n === selCountry;
      const d = feat.p.map(ring => "M" + ring.map(([lo, la]) => projNE(lo, la, W, H).map(n => n.toFixed(1)).join(",")).join("L") + "Z").join(" ");
      svg += `<path d="${{d}}" fill="${{cnt ? toneHex(cnt, maxC, isSel) : "#EAE4D8"}}" stroke="${{isSel ? "#1C1B19" : (cnt ? "#F5F1E8" : "#D3CBBF")}}" stroke-width="${{isSel ? 1.0 : 0.5}}" style="cursor:${{cnt ? "pointer" : "default"}};" ${{cnt ? `onclick="pickC('${{esc(feat.n)}}')"` : ""}} />`;
    }});
    svg += `</svg>`; st.innerHTML = svg;
  }}
  const shown = showAllCountries ? v.countries : v.countries.slice(0, 8);
  document.getElementById("countryLedger").innerHTML = shown.map(c => `<button class="c-row" type="button" data-active="${{c.country===selCountry}}" onclick="pickC('${{esc(c.country)}}')"><span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(c.country)}}</span><span class="col-num">${{c.count}}</span><span class="col-num">${{fmt(c.pages)}}</span></button>`).join("");
  document.getElementById("countryMore").innerHTML = v.countries.length > 8 ? `<button class="btn-q" type="button" onclick="toggleCountries()">${{showAllCountries ? "Show top 8" : `Show all ${{v.countries.length}}`}}</button>` : "";
  document.getElementById("atlasDetail").innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;"><div><div style="font-size:var(--t-body);font-weight:600;">${{esc(cur.country)}} &mdash; ${{cur.count}} books, ${{fmt(cur.pages)}} pages</div><div class="t-meta">${{esc(cur.authorList.slice(0,5).join(", "))}}${{cur.authorList.length>5?` +${{cur.authorList.length-5}}`:""}}</div></div><div style="display:flex;gap:5px;">${{cur.books.slice(0,5).map(b => `<img src="${{b.thumb_abs}}" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})" style="width:26px;height:39px;object-fit:contain;cursor:pointer;border-radius:2px;" />`).join("")}}</div></div>`;
}}
function pickC(c) {{ selCountry = c; renderCartoTab(getVM()); }}
function toggleCountries() {{ showAllCountries = !showAllCountries; renderCartoTab(getVM()); }}

// TAB 3: CADENCE (BEADS / CURVE / CROSSOVER) + 90-DEG STRAIGHT CHRONOSCOPE
function smoothPath(pts, minY, maxY) {{
  const n = pts.length;
  if (n < 2) return "";
  const clampY = y => Math.max(minY, Math.min(maxY, y));
  const dx = [], dy = [], m = [];
  for (let i = 0; i < n - 1; i++) {{ dx.push(pts[i+1][0] - pts[i][0]); dy.push(pts[i+1][1] - pts[i][1]); m.push(dy[i] / (dx[i] || 1)); }}
  const t = [m[0]];
  for (let i = 1; i < n - 1; i++) t.push(m[i-1] * m[i] <= 0 ? 0 : (m[i-1] + m[i]) / 2);
  t.push(m[n - 2]);
  for (let i = 0; i < n - 1; i++) {{
    if (m[i] === 0) {{ t[i] = 0; t[i+1] = 0; }}
    else {{ const a = t[i]/m[i], b = t[i+1]/m[i], h = Math.hypot(a, b); if (h > 3) {{ const tau = 3/h; t[i] *= tau; t[i+1] *= tau; }} }}
  }}
  let d = `M ${{pts[0][0].toFixed(1)}} ${{pts[0][1].toFixed(1)}}`;
  for (let i = 0; i < n - 1; i++) {{
    const s = dx[i] / 3;
    d += ` C ${{(pts[i][0]+s).toFixed(1)}} ${{clampY(pts[i][1]+t[i]*s).toFixed(1)}}, ${{(pts[i+1][0]-s).toFixed(1)}} ${{clampY(pts[i+1][1]-t[i+1]*s).toFixed(1)}}, ${{pts[i+1][0].toFixed(1)}} ${{pts[i+1][1].toFixed(1)}}`;
  }}
  return d;
}}

function renderCadenceTab(v) {{
  renderBadge(v);
  document.getElementById("cadFirst").textContent = v.isAll ? "Decade Pages" : "Reading Beads";
  document.getElementById("cadSecond").textContent = v.isAll ? "Books / Year" : "Volume Curve";
  segUpdaters.forEach(fn => fn(false));
  const W = 660, H = 208, padL = 42, padR = 16, padT = 38, padB = 26, pW = W - padL - padR, pH = H - padT - padB, baseY = padT + pH;
  const mNames = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const leg = document.getElementById("cadenceLegend");
  const waves = DATA.reading_waves[curPeriod] || [];

  const rows = v.isAll
    ? YEARS.map(y => {{ const bs = booksInYr(y), t = Math.max(1, bs.length); return {{ lbl: String(y), count: bs.length, proseN: bs.filter(b => b.broad_medium === "prose").length, pages: bs.reduce((a, b) => a + b.pages, 0), proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0), phys: bs.filter(b => b.format === "physical").length, virt: bs.filter(b => b.format === "virtual").length, physPct: Math.round(100*bs.filter(b=>b.format==="physical").length/t), virtPct: Math.round(100*bs.filter(b=>b.format==="virtual").length/t) }}; }})
    : mNames.map((lbl, i) => {{ const bs = v.books.filter(b => b.month === i + 1), t = Math.max(1, bs.length); return {{ lbl, count: bs.length, proseN: bs.filter(b => b.broad_medium === "prose").length, pages: bs.reduce((a, b) => a + b.pages, 0), proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0), phys: bs.filter(b => b.format === "physical").length, virt: bs.filter(b => b.format === "virtual").length, physPct: bs.length?Math.round(100*bs.filter(b=>b.format==="physical").length/t):0, virtPct: bs.length?Math.round(100*bs.filter(b=>b.format==="virtual").length/t):0 }}; }});

  const slotW = pW / Math.max(1, rows.length), xAt = i => padL + (i + 0.5) * slotW;
  function actBandsSvg(mode) {{
    if (!waves.length) return "";
    const bandTop = 4, bandH = baseY - bandTop, prefix = v.isAll ? "ERA" : "ACT";
    const t0 = !v.isAll ? new Date(`${{v.yr}}-01-01T00:00:00`).getTime() : 0;
    const t1 = !v.isAll ? new Date(`${{v.yr + 1}}-01-01T00:00:00`).getTime() : 1;
    return waves.map((w, wi) => {{
      let bx, bw;
      if (mode === "beads") {{
        const sMs = new Date(w.start + "T00:00:00").getTime(), eMs = new Date(w.end + "T00:00:00").getTime() + 86400000;
        const x0 = 18 + Math.max(0, Math.min(1, (sMs - t0) / (t1 - t0))) * (W - 36);
        const x1 = 18 + Math.max(0, Math.min(1, (eMs - t0) / (t1 - t0))) * (W - 36);
        bx = x0 + 1.5; bw = Math.max(8, x1 - x0 - 3);
      }} else if (v.isAll) {{
        const y0 = w.start.slice(0, 4), y1 = w.end.slice(0, 4);
        const idxs = YEARS.map((y, i) => (String(y) >= y0 && String(y) <= y1 ? i : -1)).filter(i => i >= 0);
        if (!idxs.length) return "";
        bx = padL + idxs[0] * slotW + 1.5; bw = (idxs[idxs.length - 1] - idxs[0] + 1) * slotW - 3;
      }} else {{
        const m0 = Number(w.start.slice(5, 7)) - 1, d0 = Number(w.start.slice(8, 10));
        const m1 = Number(w.end.slice(5, 7)) - 1, d1 = Number(w.end.slice(8, 10));
        const f0 = m0 + (d0 > 10 ? 0.5 : 0), f1 = m1 + (d1 < 20 ? 0.5 : 1);
        bx = padL + f0 * slotW + 1.5; bw = Math.max(8, (f1 - f0) * slotW - 3);
      }}
      const fill = wi % 2 === 0 ? "rgba(28, 27, 25, 0.032)" : "rgba(130, 56, 47, 0.048)";
      const stroke = wi % 2 === 0 ? "rgba(28, 27, 25, 0.068)" : "rgba(130, 56, 47, 0.11)";
      const lbl = bw >= 48 ? `${{prefix}} ${{w.num}}` : w.num;
      const wB = v.books.filter(b => b.date_read >= w.start && b.date_read <= w.end);
      const wP = wB.reduce((a, b) => a + b.pages, 0);
      const hoverTxt = `${{prefix}} ${{w.num}} · ${{w.title}} (${{w.range}}) · ${{wB.length}}b · ${{fmt(wP)}}p`;
      return `<g onmouseenter="setCadHover('${{esc(hoverTxt)}}')"><rect x="${{bx.toFixed(1)}}" y="${{bandTop}}" width="${{bw.toFixed(1)}}" height="${{bandH.toFixed(1)}}" rx="3.5" fill="${{fill}}" stroke="${{stroke}}" stroke-width="0.75" /><text x="${{(bx + bw / 2).toFixed(1)}}" y="${{bandTop + 13}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font)" font-size="9" font-weight="500" letter-spacing="1.2">${{lbl}}</text></g>`;
    }}).join("");
  }}

  if (!v.isAll && cadMode === "beads") {{
    document.getElementById("cadenceTitle").textContent = `Daily reading beads (${{v.yr}})`;
    leg.innerHTML = `<span class="leg-i"><span class="sw" style="background:var(--chart-1)"></span>Prose</span><span class="leg-i"><span class="sw-ring"></span>Visual</span><span class="leg-i"><span class="sw" style="background:var(--accent)"></span>Multi-year TBR</span>`;
    const t0 = new Date(`${{v.yr}}-01-01T00:00:00`).getTime(), t1 = new Date(`${{v.yr + 1}}-01-01T00:00:00`).getTime();
    const xOf = iso => 18 + Math.max(0, Math.min(1, (new Date(iso + "T00:00:00").getTime() - t0) / (t1 - t0))) * (W - 36);
    const placed = [];
    [...v.books].sort((a, b) => a.date_read.localeCompare(b.date_read) || b.pages - a.pages).forEach(b => {{
      const x = xOf(b.date_read), r = Math.min(10, Math.max(4, 2.8 + Math.sqrt(Math.max(40, b.pages)) * 0.21));
      let y = baseY - 18 - Math.min(92, (b.pages / 1000) * 82);
      for (let t = 0; t < 24; t++) {{ let hit = false; for (const p of placed) if (Math.hypot(x - p.x, y - p.y) < r + p.r + 2.5) {{ hit = true; y = p.y - (r + p.r + 2.8); break; }} if (!hit) break; }}
      placed.push({{ b, x, y: Math.max(padT + r, y), r }});
    }});
    let svg = `<svg width="100%" height="208" viewBox="0 0 ${{W}} ${{H}}">`;
    svg += actBandsSvg("beads");
    mNames.forEach((ml, i) => {{ const x = xOf(`${{v.yr}}-${{String(i+1).padStart(2,"0")}}-01`), nx = i < 11 ? xOf(`${{v.yr}}-${{String(i+2).padStart(2,"0")}}-01`) : (W - 18); svg += `<line x1="${{x.toFixed(1)}}" y1="${{padT-6}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline)" stroke-dasharray="2,3" /><text x="${{((x+nx)/2).toFixed(1)}}" y="${{H-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{ml}}</text>`; }});
    svg += `<line x1="18" y1="${{baseY}}" x2="${{W-18}}" y2="${{baseY}}" stroke="var(--hairline-strong)" />`;
    placed.forEach(({{ b, x, y, r }}) => {{
      const isTbr = !b.added_same_year && b.days_since_added != null && b.days_since_added > 90, isVis = b.broad_medium === "visual";
      svg += `<g style="cursor:pointer;" onclick="inspectBook(${{b.id}})" onmouseenter="setCadHover('${{esc(b.short_title)}} · ${{b.date_read}} · ${{fmt(b.pages)}}p')"><line x1="${{x.toFixed(1)}}" y1="${{(y+r).toFixed(1)}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline-strong)" /><circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{r.toFixed(1)}}" fill="${{isTbr?'var(--accent)':(isVis?'var(--surface)':'var(--chart-1)')}}" stroke="${{isVis&&!isTbr?'var(--accent)':'var(--bg)'}}" stroke-width="${{isVis&&!isTbr?1.8:1.1}}" /></g>`;
    }});
    svg += `</svg>`; document.getElementById("cadenceSvg").innerHTML = svg;
    document.getElementById("cadenceHover").textContent = "Every finished book plotted on its exact completion day across narrative acts.";
  }} else if (cadMode === "formats") {{
    document.getElementById("cadenceTitle").textContent = v.isAll ? "Physical vs. Virtual trajectory (2016–2026)" : `Format split (${{v.yr}})`;
    leg.innerHTML = `<span class="leg-i"><span class="sw-line" style="background:var(--chart-1)"></span>Physical</span><span class="leg-i"><span class="sw-line" style="background:var(--accent)"></span>Virtual</span>`;
    const yMax = v.isAll ? 100 : Math.max(4, Math.ceil(Math.max(...rows.map(r => Math.max(r.phys, r.virt))) / 2) * 2), yOf = val => baseY - (val / yMax) * pH;
    const pP = rows.map((r, i) => [xAt(i), yOf(v.isAll ? r.physPct : r.phys)]), pV = rows.map((r, i) => [xAt(i), yOf(v.isAll ? r.virtPct : r.virt)]);
    const dP = smoothPath(pP, padT, baseY), dV = smoothPath(pV, padT, baseY), aV = `${{dV}} L ${{pV[pV.length-1][0].toFixed(1)}} ${{baseY}} L ${{pV[0][0].toFixed(1)}} ${{baseY}} Z`;
    let svg = `<svg width="100%" height="208" viewBox="0 0 ${{W}} ${{H}}">`;
    svg += actBandsSvg("slots");
    for (let i = 0; i <= 4; i++) {{ const val = Math.round(yMax*i/4), y = yOf(val); svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="${{i===0?'var(--hairline-strong)':'var(--hairline)'}}" ${{i>0?'stroke-dasharray="3,4"':''}} /><text x="${{padL-6}}" y="${{y+3.5}}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{v.isAll?val+'%':val}}</text>`; }}
    svg += `<path d="${{aV}}" fill="var(--accent)" fill-opacity="0.10" /><path d="${{dP}}" fill="none" stroke="var(--chart-1)" stroke-width="1.8" /><path d="${{dV}}" fill="none" stroke="var(--accent)" stroke-width="2" />`;
    rows.forEach((r, i) => {{ svg += `<circle cx="${{pP[i][0].toFixed(1)}}" cy="${{pP[i][1].toFixed(1)}}" r="3.4" fill="var(--chart-1)" /><circle cx="${{pV[i][0].toFixed(1)}}" cy="${{pV[i][1].toFixed(1)}}" r="3.8" fill="var(--accent)" /><text x="${{xAt(i).toFixed(1)}}" y="${{H-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{r.lbl}}</text>`; }});
    svg += `</svg>`; document.getElementById("cadenceSvg").innerHTML = svg;
    const allV = ALL.filter(b => b.format === "virtual").length, allP = ALL.filter(b => b.format === "physical").length, allT = Math.max(1, ALL.length);
    document.getElementById("cadenceHover").textContent = v.isAll ? `All-time split: ${{Math.round(100*allV/allT)}}% virtual (${{allV}}) vs. ${{Math.round(100*allP/allT)}}% physical (${{allP}}).` : "Monthly physical vs. virtual trajectory across acts.";
  }} else {{
    const isBks = v.isAll && cadMode === "curve";
    document.getElementById("cadenceTitle").textContent = isBks ? "Books finished per year (2016–2026)" : (v.isAll ? "Annual volume curve (2016–2026)" : `Monthly volume curve (${{v.yr}})`);
    leg.innerHTML = isBks
      ? `<span class="leg-i"><span class="sw-line" style="background:var(--accent)"></span>Total books</span><span class="leg-i"><span class="sw-line" style="background:var(--chart-1)"></span>Prose only</span>`
      : `<span class="leg-i"><span class="sw-line" style="background:var(--accent)"></span>Total pages</span><span class="leg-i"><span class="sw-line" style="background:var(--chart-1)"></span>Prose only</span>`;
    const vT = r => isBks ? r.count : r.pages, vP = r => isBks ? r.proseN : r.proseP;
    const unit = isBks ? 20 : (v.isAll ? 10000 : 500);
    const maxRaw = Math.max(1, ...rows.map(vT)), yMax = Math.ceil(maxRaw / unit) * unit, yOf = val => baseY - (val / yMax) * pH;
    const pT = rows.map((r, i) => [xAt(i), yOf(vT(r)), r]), pPr = rows.map((r, i) => [xAt(i), yOf(vP(r)), r]);
    const dT = smoothPath(pT, padT, baseY), dPr = smoothPath(pPr, padT, baseY), aT = `${{dT}} L ${{pT[pT.length-1][0].toFixed(1)}} ${{baseY}} L ${{pT[0][0].toFixed(1)}} ${{baseY}} Z`;
    let svg = `<svg width="100%" height="208" viewBox="0 0 ${{W}} ${{H}}">`;
    svg += actBandsSvg("slots");
    for (let i = 0; i <= 4; i++) {{ const val = Math.round(yMax*i/4), y = yOf(val); svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="${{i===0?'var(--hairline-strong)':'var(--hairline)'}}" ${{i>0?'stroke-dasharray="3,4"':''}} /><text x="${{padL-6}}" y="${{y+3.5}}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{!isBks && val>=1000?(val/1000)+'k':val}}</text>`; }}
    svg += `<path d="${{aT}}" fill="var(--accent)" fill-opacity="0.11" /><path d="${{dPr}}" fill="none" stroke="var(--chart-1)" stroke-width="1.5" stroke-dasharray="4,3" /><path d="${{dT}}" fill="none" stroke="var(--accent)" stroke-width="2" />`;
    pT.forEach(([x, y, r]) => {{
      const rad = Math.min(8, 3.4 + Math.sqrt(r.count) * (v.isAll ? 0.55 : 0.95));
      const lbl = isBks ? String(r.count) : (r.pages >= 1000 ? (r.pages / 1000).toFixed(1) + "k" : (r.pages ? String(r.pages) : ""));
      svg += `<g onmouseenter="setCadHover('${{r.lbl}} · ${{r.count}}b · ${{fmt(r.pages)}}p (prose ${{fmt(r.proseP)}}p)')"><line x1="${{x.toFixed(1)}}" y1="${{y.toFixed(1)}}" x2="${{x.toFixed(1)}}" y2="${{baseY}}" stroke="var(--hairline-strong)" /><circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{rad.toFixed(1)}}" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.8" />${{lbl ? `<text x="${{x.toFixed(1)}}" y="${{(y - rad - 5).toFixed(1)}}" text-anchor="middle" fill="var(--ink-secondary)" stroke="rgba(245,241,232,0.92)" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round" font-family="var(--font)" font-size="10" font-weight="500">${{lbl}}</text>` : ""}}<text x="${{x.toFixed(1)}}" y="${{H-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{r.lbl}}</text></g>`;
    }});
    svg += `</svg>`; document.getElementById("cadenceSvg").innerHTML = svg;
    document.getElementById("cadenceHover").textContent = "Shaded bays frame each reading act; monotone curve tracks total vs. dashed prose.";
  }}

  // Cover-Anchored Chronoscope — STRICTLY 90-DEGREE VERTICAL STEMS (x1 === x2!)
  const dated = v.books.filter(b => b.original_publish_year != null);
  if (!dated.length) return;
  const old = dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b);
  const neu = dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b);
  const longest = dated.reduce((a, b) => a.pages > b.pages ? a : b);
  document.getElementById("chronoTitle").textContent = `${{fmt(neu.original_publish_year - old.original_publish_year)}} years (${{fmtYr(old.original_publish_year)}} → ${{fmtYr(neu.original_publish_year)}})`;
  document.getElementById("chronoSub").textContent = `${{dated.length}} dated`;

  const cH = 246, cPadL = 62, cPadR = 32, cPadT = 72, cPadB = 26, cPW = W - cPadL - cPadR, cPH = cH - cPadT - cPadB, minY = old.original_publish_year;
  const knots = minY < -600 ? [[-2100,0],[-500,0.14],[500,0.24],[1500,0.38],[1800,0.52],[1900,0.68],[2000,0.86],[2026,1]] : (minY < 1400 ? [[-500,0],[1400,0.14],[1600,0.26],[1800,0.40],[1900,0.58],[2000,0.80],[2026,1]] : [[Math.min(1800,minY-20),0],[1900,0.3],[1960,0.55],[2000,0.8],[2026,1]]);
  const xY = yr => {{ for (let i = 0; i < knots.length - 1; i++) {{ const [y0,p0] = knots[i], [y1,p1] = knots[i+1]; if (yr <= y1) return cPadL + (p0 + Math.max(0,Math.min(1,(yr-y0)/(y1-y0)))*(p1-p0))*cPW; }} return cPadL + cPW; }};
  const maxP = Math.max(600, Math.ceil(Math.max(...dated.map(b => b.pages)) / 250) * 250), yP = p => cPadT + cPH - (p / maxP) * cPH;
  const anchors = [];
  for (const b of [old, longest, neu, ...[...dated].sort((a, b) => b.pages - a.pages)]) {{
    if (!b.thumb_abs || anchors.some(a => a.b.id === b.id)) continue;
    const bx = xY(b.original_publish_year);
    if (anchors.every(a => Math.abs(a.x - bx) >= 94)) anchors.push({{ b, x: bx, y: yP(b.pages) }});
    if (anchors.length === 5) break;
  }}
  const aIds = new Set(anchors.map(a => a.b.id));

  let csvg = `<svg width="100%" height="246" viewBox="0 0 ${{W}} ${{cH}}">`;
  [0, Math.round(maxP/2), maxP].forEach((val, idx) => {{ const y = yP(val); csvg += `<line x1="${{cPadL}}" y1="${{y}}" x2="${{W-cPadR}}" y2="${{y}}" stroke="${{idx===0?'var(--hairline-strong)':'var(--hairline)'}}" /><text x="${{cPadL-8}}" y="${{y+3.5}}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{val}}p</text>`; }});
  const ticks = minY < -600 ? [[-2000,"2000 BCE"],[-400,"400 BCE"],[1500,"1500"],[1800,"1800"],[1900,"1900"],[2000,"2000"],[2025,"2025"]] : (minY < 1400 ? [[-423,"423 BCE"],[1485,"1485"],[1700,"1700"],[1850,"1850"],[1950,"1950"],[2000,"2000"],[2025,"2025"]] : [[1850,"1850"],[1900,"1900"],[1960,"1960"],[2000,"2000"],[2025,"2025"]]);
  ticks.forEach(([yr, lb]) => {{ const tx = xY(yr); csvg += `<line x1="${{tx.toFixed(1)}}" y1="${{cPadT}}" x2="${{tx.toFixed(1)}}" y2="${{cPadT+cPH}}" stroke="var(--hairline)" stroke-dasharray="2,3" /><text x="${{tx.toFixed(1)}}" y="${{cH-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font)" font-size="11">${{lb}}</text>`; }});
  const cw = 28, ch = 42, cy = 6;
  anchors.forEach(({{ b, x, y }}) => {{
    const xs = x.toFixed(1);
    csvg += `<g style="cursor:pointer;" onclick="inspectBook(${{b.id}})"><line x1="${{xs}}" y1="${{(y-5).toFixed(1)}}" x2="${{xs}}" y2="${{cy+ch+16}}" stroke="var(--hairline-strong)" /><rect x="${{(x-cw/2-1).toFixed(1)}}" y="${{cy-1}}" width="${{cw+2}}" height="${{ch+2}}" rx="2" fill="var(--surface)" stroke="var(--hairline-strong)" /><image href="${{b.thumb_abs}}" x="${{(x-cw/2).toFixed(1)}}" y="${{cy}}" width="${{cw}}" height="${{ch}}" preserveAspectRatio="xMidYMid slice" /><text x="${{xs}}" y="${{cy+ch+13}}" text-anchor="middle" fill="var(--ink-secondary)" font-family="var(--font)" font-size="10" font-weight="500">${{fmtYr(b.original_publish_year)}}</text></g>`;
  }});
  dated.forEach(b => {{
    const isK = aIds.has(b.id), isVis = b.broad_medium === "visual";
    csvg += `<circle cx="${{xY(b.original_publish_year).toFixed(1)}}" cy="${{yP(b.pages).toFixed(1)}}" r="${{isK?5:3.8}}" fill="${{isK?'var(--accent)':(isVis?'var(--surface)':'var(--chart-1)')}}" stroke="${{isVis&&!isK?'var(--accent)':'var(--bg)'}}" stroke-width="${{isVis&&!isK?1.6:1}}" style="cursor:pointer;" onclick="inspectBook(${{b.id}})"><title>${{esc(b.short_title)}} (${{fmtYr(b.original_publish_year)}}, ${{b.pages}}p)</title></circle>`;
  }});
  csvg += `</svg>`; document.getElementById("chronoSvg").innerHTML = csvg;
}}
function setCadHover(t) {{ document.getElementById("cadenceHover").textContent = t; }}

// TAB 4: LUMINOUS BABEL ASTRONOMICAL THEMATIC CONSTELLATION
function renderGraphTab(v) {{
  renderBadge(v);
  const topS = v.shelves.slice(0, 14);
  document.getElementById("graphTitle").textContent = v.isAll ? `Thematic constellation (${{v.shelves.length}} shelves)` : `${{v.yr}} thematic constellation`;
  const st = document.getElementById("graphStage");
  if (!topS.length) {{ st.innerHTML = `<div class="t-meta">No bookshelf tags recorded.</div>`; return; }}
  const W = 640, H = 390, cx = W / 2, cy = H / 2, names = new Set(topS.map(s => s[0])), maxC = topS[0][1];
  const emap = new Map();
  v.books.forEach(b => {{
    const tags = [...new Set(b.shelves)].filter(t => names.has(t)).sort();
    for (let i = 0; i < tags.length; i++) for (let j = i + 1; j < tags.length; j++) {{ const k = `${{tags[i]}}|||${{tags[j]}}`; emap.set(k, (emap.get(k) || 0) + 1); }}
  }});
  const edges = [...emap.entries()].map(([k, w]) => {{ const [s, t] = k.split("|||"); return {{ s, t, w }}; }}), maxW = Math.max(1, ...edges.map(e => e.w));
  const nodes = topS.map(([id, count], idx) => {{
    const r = Math.round(5 + Math.sqrt(count / maxC) * 7);
    const ring = idx === 0 ? 0 : (idx <= 5 ? 1 : 2);
    const ri = ring === 1 ? idx - 1 : idx - 6, rt = ring === 1 ? Math.min(5, topS.length - 1) : Math.max(1, topS.length - 6);
    const ang = ring === 0 ? 0 : (ri / rt) * Math.PI * 2 - Math.PI / 2 + (ring === 2 ? 0.34 : 0);
    const radX = ring === 0 ? 0 : (ring === 1 ? W * 0.21 : W * 0.39), radY = ring === 0 ? 0 : (ring === 1 ? H * 0.24 : H * 0.40);
    return {{ id, count, r, x: cx + Math.cos(ang) * radX, y: cy + Math.sin(ang) * radY }};
  }});
  const byId = Object.fromEntries(nodes.map(n => [n.id, n]));
  st.innerHTML = `<svg id="inGraphSvg" width="100%" height="390" viewBox="0 0 ${{W}} ${{H}}" style="display:block;touch-action:none;"></svg>`;
  const svgEl = document.getElementById("inGraphSvg");
  const drawG = () => {{
    let s = `<g opacity="0.55" pointer-events="none"><ellipse cx="${{cx}}" cy="${{cy}}" rx="${{(W*0.21).toFixed(1)}}" ry="${{(H*0.24).toFixed(1)}}" fill="none" stroke="var(--hairline)" stroke-dasharray="2,4" /><ellipse cx="${{cx}}" cy="${{cy}}" rx="${{(W*0.39).toFixed(1)}}" ry="${{(H*0.40).toFixed(1)}}" fill="none" stroke="var(--hairline)" stroke-dasharray="2,4" /><line x1="28" y1="${{cy}}" x2="${{W-28}}" y2="${{cy}}" stroke="var(--hairline)" stroke-opacity="0.5" /><line x1="${{cx}}" y1="20" x2="${{cx}}" y2="${{H-20}}" stroke="var(--hairline)" stroke-opacity="0.5" /></g>`;
    edges.forEach(e => {{
      const a = byId[e.s], b = byId[e.t], mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, qx = mx + (cx - mx) * 0.24, qy = my + (cy - my) * 0.24;
      s += `<path class="g-edge" d="M ${{a.x.toFixed(1)}} ${{a.y.toFixed(1)}} Q ${{qx.toFixed(1)}} ${{qy.toFixed(1)}} ${{b.x.toFixed(1)}} ${{b.y.toFixed(1)}}" stroke-width="${{(0.8 + (e.w / maxW) * 2.4).toFixed(1)}}" stroke-opacity="${{(0.18 + (e.w / maxW) * 0.44).toFixed(2)}}" />`;
    }});
    nodes.forEach((n, idx) => {{
      const isHub = idx === 0, fill = isHub ? "var(--accent)" : (idx <= 5 ? "var(--chart-1)" : "var(--surface)"), stroke = isHub ? "var(--accent)" : "var(--chart-1)";
      const lblY = n.y < cy ? -(n.r + 7) : (n.r + 14);
      s += `<g class="g-node" data-id="${{esc(n.id)}}" transform="translate(${{n.x.toFixed(1)}},${{n.y.toFixed(1)}})">${{isHub ? `<circle r="${{n.r+4.5}}" fill="none" stroke="var(--accent)" stroke-opacity="0.45" />` : ""}}<circle r="${{n.r}}" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.5" /><text y="${{lblY}}" text-anchor="middle" fill="var(--ink)" stroke="#F9F6EF" stroke-width="4" paint-order="stroke" stroke-linejoin="round" font-family="var(--font)" font-size="11" font-weight="${{isHub?600:500}}">${{esc(n.id)}} <tspan fill="var(--ink-muted)" font-weight="400">${{n.count}}</tspan></text></g>`;
    }});
    svgEl.innerHTML = s;
    svgEl.querySelectorAll(".g-node").forEach(g => {{
      const nid = g.dataset.id, n = byId[nid];
      g.addEventListener("pointerenter", () => {{
        const links = edges.filter(ed => ed.s === nid || ed.t === nid).sort((a, b) => b.w - a.w);
        const nbrs = new Set([nid, ...links.map(ed => ed.s === nid ? ed.t : ed.s)]);
        svgEl.querySelectorAll(".g-node").forEach(el => el.classList.toggle("dim", !nbrs.has(el.dataset.id)));
        svgEl.querySelectorAll(".g-edge").forEach((el, i) => {{ const lit = edges[i].s === nid || edges[i].t === nid; el.classList.toggle("lit", lit); el.classList.toggle("dim", !lit); }});
        document.getElementById("graphNote").textContent = `${{nid}} (${{n.count}} books) · shared themes: ${{links.slice(0,5).map(ed => `${{ed.s===nid?ed.t:ed.s}} (${{ed.w}})`).join(", ") || "standalone"}}`;
      }});
      g.addEventListener("pointerleave", () => svgEl.querySelectorAll(".g-node, .g-edge").forEach(el => el.classList.remove("lit", "dim")));
      g.addEventListener("pointerdown", e => {{ dragN = n; svgEl.setPointerCapture(e.pointerId); }});
    }});
  }};
  let dragN = null;
  svgEl.onpointermove = e => {{ if (!dragN) return; const r = svgEl.getBoundingClientRect(); dragN.x = Math.max(48, Math.min(W-48, (e.clientX-r.left)/r.width*W)); dragN.y = Math.max(26, Math.min(H-26, (e.clientY-r.top)/r.height*H)); drawG(); }};
  svgEl.onpointerup = e => {{ if (!dragN) return; dragN = null; if (svgEl.hasPointerCapture(e.pointerId)) svgEl.releasePointerCapture(e.pointerId); }};
  document.getElementById("graphNote").textContent = `${{nodes.length}} linked shelves · ${{edges.length}} co-occurrence arcs.`;
  drawG();
}}

// TAB 5: VOICES PORTRAIT GALLERY & COMPUTED ARCHIVE Q&A
function renderVoicesTab(v) {{
  renderBadge(v);
  const enriched = v.authors.map(a => {{
    const yrs = AUTH_YRS.get(a.name)?.size || 1;
    return {{ ...a, yrs, isPillar: v.isAll ? (yrs >= 3 || a.count >= 4) : !a.isNew }};
  }});
  const pillars = enriched.filter(a => a.isPillar), disc = enriched.filter(a => !a.isPillar);
  document.getElementById("voicesTitle").textContent = v.isAll ? `${{enriched.length}} Voices (${{pillars.length}} Multi-Year Pillars)` : `${{enriched.length}} Voices: ${{disc.length}} Discoveries & ${{pillars.length}} Returning`;
  document.getElementById("vfAll").textContent = `All (${{enriched.length}})`;
  document.getElementById("vfRet").textContent = v.isAll ? `Pillars (${{pillars.length}})` : `Returning (${{pillars.length}})`;
  document.getElementById("vfNew").textContent = v.isAll ? `Others (${{disc.length}})` : `New (${{disc.length}})`;
  segUpdaters.forEach(fn => fn(false));

  const list = vFilter === "returning" ? pillars : (vFilter === "new" ? disc : enriched);
  document.getElementById("voicesGrid").innerHTML = list.slice(0, 12).map(a => `
    <button class="v-card" type="button" data-pillar="${{a.isPillar}}" onclick="inspectAuthor('${{esc(a.name).replace(/'/g, "\\\\'")}}')">
      <span class="v-badge">${{v.isAll ? (a.isPillar ? `${{a.yrs}} yrs · ${{a.count}}b` : `${{a.meta.first_read_year||""}}`) : (a.isPillar ? `Returning · #${{a.meta.all_time_count}}` : "New")}}</span>
      ${{a.meta.portrait_abs ? `<img class="v-av" src="${{a.meta.portrait_abs}}" alt="${{esc(a.name)}}" />` : `<span class="v-mono">${{initMono(a.name)}}</span>`}}
      <span class="v-name">${{esc(a.name)}}</span>
      <span class="t-meta">${{esc(a.meta.country || "—")}} &middot; ${{a.count}}b</span>
    </button>
  `).join("");

  // Live computed curiosities
  const bs = v.books;
  const pts = [...bs].sort((a, b) => a.date_read.localeCompare(b.date_read)).map(b => ({{ t: new Date(b.date_read + "T00:00:00").getTime(), b }}));
  let sprint = {{ n: 0, p: 0, s: "", e: "" }};
  for (let i = 0; i < pts.length; i++) {{ let j = i, ps = 0; while (j < pts.length && pts[j].t - pts[i].t <= 6*86400000) {{ ps += pts[j].b.pages; j++; }} if (j - i > sprint.n || (j - i === sprint.n && ps > sprint.p)) sprint = {{ n: j - i, p: ps, s: pts[i].b.date_read, e: pts[j-1].b.date_read }}; }}
  const wdMap = {{}}; bs.forEach(b => wdMap[b.weekday] = (wdMap[b.weekday] || 0) + 1);
  const topWd = Object.entries(wdMap).sort((a, b) => b[1] - a[1])[0] || ["—", 0];
  const waits = bs.filter(b => b.days_since_added != null && b.days_since_added > 0).sort((a, b) => b.days_since_added - a.days_since_added);
  const dated = bs.filter(b => b.original_publish_year != null).sort((a, b) => a.original_publish_year - b.original_publish_year);
  const medPub = dated.length ? dated[Math.floor(dated.length / 2)].original_publish_year : null;
  const pre1900 = dated.length ? Math.round(100 * dated.filter(b => b.original_publish_year < 1900).length / dated.length) : 0;
  const stackM = v.pages / 30000;
  const faqs = [
    ["Fastest 7-day sprint", `${{sprint.n}} books (${{fmt(sprint.p)}}p)`, `${{sprint.s}} → ${{sprint.e}}`],
    ["Busiest finish weekday", `${{topWd[0]}} (${{topWd[1]}} finishes)`, `Most frequent completion day`],
    ["Longest TBR shelf wait", waits[0] ? `${{fmt(waits[0].days_since_added)}} days` : "Same day", waits[0] ? `${{waits[0].short_title}}` : "Zero wait recorded"],
    ["Time-travel depth", medPub != null ? `Median ${{fmtYr(medPub)}}` : "—", `${{pre1900}}% published before 1900`],
    ["Printed stack height", stackM >= 1 ? `${{stackM.toFixed(2)}} meters` : `${{Math.round(stackM * 100)}} cm`, `${{(v.pages / 1680).toFixed(1)}}× Tolstoy's Guerra y paz`],
    ["5-star share", `${{Math.round(100 * bs.filter(b => b.rating === 5).length / Math.max(1, bs.filter(b => b.rating).length))}}% five-star`, `${{bs.filter(b => b.rating === 5).length}} of ${{bs.filter(b => b.rating).length}} rated volumes`],
  ];
  document.getElementById("faqList").innerHTML = faqs.map(([q, val, sub]) => `
    <div class="faq-card"><div class="eyebrow">${{esc(q)}}</div><div class="faq-val">${{esc(val)}}</div><div class="t-meta">${{esc(sub)}}</div></div>
  `).join("");
}}

function renderCurrent() {{
  const v = getVM();
  if (curView === "waves") renderWavesTab(v);
  else if (curView === "cartography") renderCartoTab(v);
  else if (curView === "cadence") renderCadenceTab(v);
  else if (curView === "graph") renderGraphTab(v);
  else if (curView === "voices") renderVoicesTab(v);
}}

mountPlates();
initPeriodSlider();
wireSegments();
renderCurrent();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build T3 inline Babel Reading Archive explorer.")
    parser.add_argument("--data", required=True, type=Path, help="Path to wrapped_all_time.json")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    args = parser.parse_args()
    data = json.loads(args.data.read_text(encoding="utf-8"))
    html = render_inline_html(data, args.out.resolve())
    out_file = args.out.resolve() / "inline_preview.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Wrote {out_file} ({out_file.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
