"""
Builds the T3-Code-native inline interactive preview:
  <out>/inline_preview.html

Supports live switching across ALL years (2016–2026 + All time) and ALL THREE
Astra 6.3 minimalist themes (Babel, Nature, Sci-Fi) while honoring every
html_render constraint (transparent outer html/body/root, zero vh/height:100%,
fixed-pixel chart heights, 16px-padded rounded surface boxes, fluid 728px/360px).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from themes import GOOGLE_FONTS_LINK, HERO_PATTERNS_CSS, THEME_TOKENS_CSS
from world_geo import polygons_to_svg_paths


def render_inline_html(data: dict, out_root: Path) -> str:
    world_paths = polygons_to_svg_paths(width=660, height=240, lat_min=-56.0, lat_max=82.0)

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
            "date_added": b["date_added"],
            "date_read": b["date_read"],
            "year": b["year"],
            "month": b["month"],
            "days_since_added": b["days_since_added"],
            "language": b["language"],
            "publisher": b["publisher"],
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
            "first_read_year": a["first_read_year"],
            "all_time_count": a["all_time_count"],
            "portrait_abs": abs_p(a["portrait_thumb"]),
        }
        for a in data["authors"]
    ]
    cr = [
        {
            "short_title": c["short_title"],
            "authors": c["authors"],
            "date_added": c["date_added"],
            "pages": c["pages"],
            "format": c["format"],
            "thumb_abs": abs_p(c["thumb"]),
        }
        for c in data["currently_reading"]
    ]

    payload = {
        "meta": data["meta"],
        "countries_geo": data["countries_geo"],
        "books": books,
        "authors": authors,
        "currently_reading": cr,
        "highlights": data["highlights"],
        "world_paths": world_paths,
    }
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-input="keyboard">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="stylesheet" href="{GOOGLE_FONTS_LINK}" />
<style>
{THEME_TOKENS_CSS}
{HERO_PATTERNS_CSS}

*, *::before, *::after {{ box-sizing: border-box; }}
html, body {{
  margin: 0;
  padding: 0;
  font-family: var(--font-sans, var(--sans));
  line-height: 1.45;
  -webkit-font-smoothing: antialiased;
}}
img {{ display: block; max-width: 100%; }}
button {{ font-family: inherit; }}

/* Outer wrapper stays completely transparent per html_render rules */
.root {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
}}

/* Themed stage box (16px+ padding & var(--radius)) */
.stage {{
  background: var(--bg);
  color: var(--ink);
  border: 1px solid var(--hairline);
  border-radius: var(--radius);
  padding: 16px;
  font-family: var(--body);
  display: flex;
  flex-direction: column;
  gap: 16px;
}}

/* Controls row inside themed surface */
.top-controls {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}}
.period-strip {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--hairline);
}}

/* Sliding Segmented Controls */
.segment-scroll {{
  max-width: 100%;
  overflow-x: auto;
  scrollbar-width: thin;
}}
.segments {{
  position: relative;
  isolation: isolate;
  display: flex;
  width: max-content;
  padding: 2px;
  background: var(--surface-2);
  border-radius: var(--radius-pill);
}}
.segments label {{
  position: relative;
  display: grid;
  place-items: center;
  min-height: 28px;
  padding-inline: 10px;
  border-radius: var(--radius-pill);
  font: 500 11.5px/1 var(--body);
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
.indicator {{
  position: absolute;
  z-index: -1;
  inset-block: 2px;
  left: 0;
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: var(--radius-pill);
  pointer-events: none;
}}
.segments[data-motion] .indicator {{
  transition: transform 220ms var(--ease-out), width 220ms var(--ease-out);
}}

/* Quiet Buttons */
.btn-q {{
  border: 1px solid var(--hairline);
  background: transparent;
  color: var(--ink-secondary);
  border-radius: var(--radius-pill);
  padding: 4px 10px;
  font: 500 11px/1.2 var(--body);
  cursor: pointer;
  transition: transform 100ms var(--ease-out), background-color 150ms var(--ease-out), color 150ms var(--ease-out);
}}
.btn-q:hover {{ background: var(--surface-2); color: var(--ink); }}
html[data-input="pointer"] .btn-q:active {{ transform: scale(.97); }}

/* Type */
.eyebrow {{
  font: 500 10px/1.35 var(--mono);
  text-transform: uppercase;
  letter-spacing: var(--label-tracking);
  color: var(--ink-muted);
}}
.disp {{
  margin: 0;
  font-family: var(--display);
  font-weight: var(--display-weight);
  letter-spacing: var(--display-tracking);
  color: var(--ink);
}}
.numeric {{ font-family: var(--mono); font-variant-numeric: tabular-nums; }}
.sub {{ font-size: 12px; color: var(--ink-secondary); margin: 4px 0 0; }}

/* Hero inside stage */
.hero-box {{
  padding: 12px 4px 16px;
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.75fr);
  gap: 18px;
  align-items: center;
}}
.hero-covers {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  align-items: end;
}}
.hc-btn {{
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  aspect-ratio: 2 / 3;
  display: grid;
  align-items: end;
}}
.hc-btn:nth-child(1) {{ transform: translateY(8px); }}
.hc-btn:nth-child(2) {{ transform: translateY(-6px); }}
.hc-btn:nth-child(3) {{ transform: translateY(3px); }}
.hc-btn img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  border-radius: var(--radius-sm);
  box-shadow: var(--cover-shadow);
  transition: transform 180ms var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .hc-btn:hover img {{ transform: translateY(-3px); }}
}}

/* 4-col Hairline KPI Strip (no individual cards) */
.kpis {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.kpi {{ padding: 14px 12px 14px 0; }}
.kpi + .kpi {{ padding-inline-start: 14px; border-inline-start: 1px solid var(--hairline); }}
.kpi-val {{
  font-family: var(--display);
  font-weight: var(--display-weight);
  letter-spacing: var(--display-tracking);
  font-size: 30px;
  line-height: 1.05;
  font-variant-numeric: lining-nums tabular-nums;
  color: var(--ink);
}}
.kpi-sub {{ font-size: 11px; color: var(--ink-secondary); margin-top: 3px; }}

/* Inline Dossier Strip */
.dossier-strip {{
  display: none;
  padding: 12px;
  background: var(--surface);
  border: 1px solid var(--hairline-strong);
  border-radius: var(--radius-sm);
  gap: 12px;
  align-items: start;
}}
.dossier-strip.open {{ display: flex; }}
.dossier-strip img {{
  width: 44px;
  height: 66px;
  object-fit: contain;
  border-radius: var(--radius-sm);
  flex-shrink: 0;
}}

/* Section headers */
.sec-head {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}}
.legend {{
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font: 400 11px/1.3 var(--mono);
  color: var(--ink-muted);
  margin-bottom: 6px;
}}
.leg-i {{ display: inline-flex; align-items: center; gap: 5px; }}
.sw {{ width: 8px; height: 8px; border-radius: 2px; display: inline-block; }}

/* 3-col Hairline Breakdown (zero colored stripes) */
.breakdown {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-block: 1px solid var(--hairline);
}}
.breakdown article {{
  padding: 14px 14px 14px 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}}
.breakdown article + article {{
  padding-inline-start: 14px;
  border-inline-start: 1px solid var(--hairline);
}}
.bd-covers {{
  display: grid;
  grid-template-columns: repeat(3, 36px);
  gap: 6px;
  margin-top: 4px;
  align-items: end;
}}
.bd-covers button {{
  padding: 0; border: 0; background: none; cursor: pointer;
  aspect-ratio: 2/3; display: grid; align-items: end;
}}
.bd-covers img {{ width: 100%; height: 100%; object-fit: contain; object-position: bottom; border-radius: var(--radius-sm); }}

/* Atlas & Lists */
.atlas-split {{
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(0, 0.85fr);
  gap: 14px;
  align-items: start;
  border-block: 1px solid var(--hairline);
  padding-block: 14px;
}}
.c-list {{ max-height: 240px; overflow-y: auto; scrollbar-width: thin; }}
.c-row {{
  width: 100%;
  display: flex;
  justify-content: space-between;
  padding: 6px 8px;
  border: 0;
  border-bottom: 1px solid var(--hairline);
  background: transparent;
  color: var(--ink-secondary);
  font-size: 12px;
  cursor: pointer;
  text-align: start;
}}
.c-row:hover {{ background: var(--surface-2); color: var(--ink); }}
.c-row[data-active="true"] {{ background: var(--accent-soft); color: var(--accent); font-weight: 500; }}

.two-col {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  border-top: 1px solid var(--hairline);
  padding-top: 14px;
}}
.rank-row {{
  width: 100%;
  display: grid;
  grid-template-columns: 102px minmax(0, 1fr) 32px;
  gap: 8px;
  align-items: center;
  padding: 3px 0;
  font-size: 11.5px;
  color: var(--ink-secondary);
}}
.rank-track {{ display: block; height: 5px; background: var(--surface-2); border-radius: 1px; overflow: hidden; }}
.rank-fill {{ display: block; height: 100%; background: var(--chart-2); }}

.auth-row {{
  width: 100%;
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) auto;
  gap: 8px;
  align-items: center;
  padding: 6px 4px;
  border: 0;
  border-bottom: 1px solid var(--hairline);
  background: transparent;
  color: inherit;
  text-align: start;
  cursor: pointer;
  font-size: 12px;
}}
.auth-row:hover {{ background: var(--surface-2); }}
.av {{ width: 26px; height: 26px; border-radius: 50%; object-fit: cover; border: 1px solid var(--hairline); }}
.av-m {{ width: 26px; height: 26px; border-radius: 50%; background: var(--surface-2); display: grid; place-items: center; font: 500 9.5px var(--mono); color: var(--ink-muted); }}

.quote-box {{
  padding-block: 16px;
  border-block: 1px solid var(--hairline);
}}
.quote-box blockquote {{
  margin: 8px 0 10px;
  max-width: 46ch;
  font: 400 18px/1.45 var(--literary);
  color: var(--ink);
}}

/* Shelf */
.shelf-grid {{
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 14px 10px;
}}
.sb {{
  padding: 0; border: 0; background: none; color: inherit;
  text-align: start; cursor: pointer;
  display: grid; align-content: start; gap: 5px;
}}
.sb-cov {{ aspect-ratio: 2/3; display: grid; align-items: end; }}
.sb-cov img {{ width: 100%; height: 100%; object-fit: contain; object-position: bottom; border-radius: var(--radius-sm); transition: transform 180ms var(--ease-out); }}
@media (hover: hover) and (pointer: fine) {{ .sb:hover .sb-cov img {{ transform: translateY(-2px); }} }}
.sb-t {{ font-size: 11px; font-weight: 500; line-height: 1.2; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
.sb-m {{ font: 400 10px/1 var(--mono); color: var(--ink-muted); }}

.view-panel {{ display: none; flex-direction: column; gap: 16px; }}
.view-panel.active {{ display: flex; }}

@media (max-width: 560px) {{
  .hero-box, .atlas-split, .two-col {{ grid-template-columns: 1fr; }}
  .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .kpi:nth-child(3) {{ padding-inline-start: 0; border-inline-start: 0; border-top: 1px solid var(--hairline); }}
  .kpi:nth-child(4) {{ border-top: 1px solid var(--hairline); }}
  .breakdown {{ grid-template-columns: 1fr; }}
  .breakdown article + article {{ padding-inline-start: 0; border-inline-start: 0; border-top: 1px solid var(--hairline); }}
  .shelf-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
}}

html[data-input="keyboard"] *, html[data-input="keyboard"] *::before, html[data-input="keyboard"] *::after {{
  transition-duration: 0s !important;
  animation-duration: 0s !important;
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ transition-duration: 0s !important; animation-duration: 0s !important; }}
}}
</style>
</head>
<body>
<div class="root">
  <div class="stage" id="themedStage" data-theme="babel">
    <div class="top-controls">
      <div class="segment-scroll">
        <div class="segments" id="viewGroup" role="radiogroup" aria-label="View">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="view" value="overview" checked /><span>Overview</span></label>
          <label><input type="radio" name="view" value="atlas" /><span>Chronoscope &amp; Atlas</span></label>
          <label><input type="radio" name="view" value="voices" /><span>Voices &amp; Excerpts</span></label>
          <label><input type="radio" name="view" value="shelf" /><span>Shelf</span></label>
        </div>
      </div>
      <div class="segment-scroll">
        <div class="segments" id="themeGroup" role="radiogroup" aria-label="Theme">
          <span class="indicator" aria-hidden="true"></span>
          <label><input type="radio" name="theme" value="babel" checked /><span>Babel</span></label>
          <label><input type="radio" name="theme" value="nature" /><span>Nature</span></label>
          <label><input type="radio" name="theme" value="scifi" /><span>Sci-Fi</span></label>
        </div>
      </div>
    </div>

    <div class="period-strip">
      <div class="segment-scroll">
        <div class="segments" id="periodGroup" role="radiogroup" aria-label="Reading period"></div>
      </div>
      <span class="eyebrow" id="periodBadge"></span>
    </div>

    <!-- Inline Dossier Strip -->
    <div class="dossier-strip" id="dossierStrip"></div>

    <!-- VIEW 1: OVERVIEW -->
    <div class="view-panel active" id="view-overview">
      <div class="hero-surface hero-box">
        <div>
          <div class="eyebrow" id="heroEyebrow"></div>
          <h1 class="disp" id="heroTitle" style="font-size:34px;line-height:1.05;margin-top:6px;"></h1>
          <p class="sub" id="heroLead"></p>
        </div>
        <div class="hero-covers" id="heroCovers"></div>
      </div>

      <div class="kpis">
        <div class="kpi"><div class="kpi-val" id="kBooks">—</div><div class="eyebrow">Books</div><div class="kpi-sub" id="kBooksSub"></div></div>
        <div class="kpi"><div class="kpi-val" id="kPages">—</div><div class="eyebrow">Pages</div><div class="kpi-sub" id="kPagesSub"></div></div>
        <div class="kpi"><div class="kpi-val" id="kAuthors">—</div><div class="eyebrow">Authors</div><div class="kpi-sub" id="kAuthorsSub"></div></div>
        <div class="kpi"><div class="kpi-val" id="kCountries">—</div><div class="eyebrow">Countries</div><div class="kpi-sub" id="kCountriesSub"></div></div>
      </div>

      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow" id="cadenceEyebrow">Rhythm</div>
            <div class="disp" style="font-size:18px;margin-top:2px;" id="cadenceTitle"></div>
          </div>
          <div class="segment-scroll">
            <div class="segments" id="cadenceGroup" role="radiogroup" aria-label="Cadence metric">
              <span class="indicator" aria-hidden="true"></span>
              <label><input type="radio" name="cadence" value="pages" checked /><span>Pages</span></label>
              <label><input type="radio" name="cadence" value="books" /><span>Books</span></label>
              <label><input type="radio" name="cadence" value="formats" /><span>Formats</span></label>
            </div>
          </div>
        </div>
        <div class="legend" id="cadenceLegend"></div>
        <div id="cadenceSvg"></div>
        <div class="sub numeric" id="cadenceHover" style="font-size:11px;color:var(--ink-muted);"></div>
      </div>

      <div class="breakdown" id="breakdownGrid"></div>
    </div>

    <!-- VIEW 2: CHRONOSCOPE & ATLAS -->
    <div class="view-panel" id="view-atlas">
      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow">Chronoscope</div>
            <div class="disp" style="font-size:19px;margin-top:2px;" id="chronoTitle"></div>
          </div>
          <span class="eyebrow" id="chronoSub"></span>
        </div>
        <div id="chronoSvg"></div>
      </div>

      <div>
        <div class="sec-head">
          <div>
            <div class="eyebrow">Geography</div>
            <div class="disp" style="font-size:19px;margin-top:2px;" id="atlasTitle"></div>
          </div>
        </div>
        <div class="atlas-split">
          <div>
            <div id="atlasSvg"></div>
            <div id="atlasDetail" style="margin-top:10px;"></div>
          </div>
          <div class="c-list" id="countryList"></div>
        </div>
      </div>
    </div>

    <!-- VIEW 3: VOICES & EXCERPTS -->
    <div class="view-panel" id="view-voices">
      <div class="two-col" style="border-top:0;padding-top:0;">
        <div>
          <div class="eyebrow" style="margin-bottom:8px;">Top bookshelves</div>
          <div id="shelfBars"></div>
          <div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--hairline);" id="distSummary"></div>
        </div>
        <div>
          <div class="eyebrow" style="margin-bottom:6px;" id="authTitle">Top authors</div>
          <div id="authList"></div>
        </div>
      </div>
      <div class="quote-box" id="quoteBox"></div>
    </div>

    <!-- VIEW 4: SHELF -->
    <div class="view-panel" id="view-shelf">
      <div class="sec-head">
        <div>
          <div class="eyebrow">Catalogue</div>
          <div class="disp" style="font-size:19px;margin-top:2px;" id="shelfTitle"></div>
        </div>
        <div style="display:flex;gap:5px;flex-wrap:wrap;" id="shelfPills">
          <button class="btn-q" data-f="all" type="button">All</button>
          <button class="btn-q" data-f="prose" type="button">Prose</button>
          <button class="btn-q" data-f="visual" type="button">Visual</button>
          <button class="btn-q" data-f="English" type="button">EN</button>
          <button class="btn-q" data-f="Spanish" type="button">ES</button>
          <button class="btn-q" data-f="virtual" type="button">Virtual</button>
          <button class="btn-q" data-f="physical" type="button">Physical</button>
        </div>
      </div>
      <div class="shelf-grid" id="shelfGrid"></div>
      <div id="shelfMore" style="text-align:center;"></div>
    </div>
  </div>
</div>

<script>
const DATA = {json_blob};
const ALL = DATA.books;
const BY_ID = Object.fromEntries(ALL.map(b => [b.id, b]));
const AUTH_BY = Object.fromEntries(DATA.authors.map(a => [a.name, a]));
const YEARS = [...DATA.meta.years].sort((a, b) => a - b);
const LATEST = YEARS[YEARS.length - 1];
const FIRST = YEARS[0];

const docEl = document.documentElement;
const stageEl = document.getElementById("themedStage");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
document.addEventListener("pointerdown", () => {{ docEl.dataset.input = "pointer"; }}, true);
document.addEventListener("keydown", () => {{ docEl.dataset.input = "keyboard"; }}, true);
const canAnimate = () => !reducedMotion.matches && docEl.dataset.input === "pointer";

const nf = new Intl.NumberFormat("en-US");
const fmt = n => n == null ? "—" : nf.format(n);
const fmtYr = y => y == null ? "Undated" : (y < 0 ? `${{Math.abs(y)}} BCE` : String(y));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
const initMonogram = s => s.split(/\\s+/).filter(Boolean).slice(0,2).map(w => w[0].toUpperCase()).join("") || "?";

let curPeriod = String(LATEST);
let curTheme = "babel";
let curView = "overview";
let cadMode = "pages";
let selCountry = null;
let qIdx = 0;
let shelfFilter = "all";
let shelfLimit = 24;

function updateNum(el, val) {{
  const next = fmt(val);
  if (el.textContent === next) return;
  el.getAnimations().forEach(a => a.cancel());
  el.textContent = next;
  if (!canAnimate()) return;
  el.animate([{{ opacity: .35, transform: "translateY(4px)" }}, {{ opacity: 1, transform: "translateY(0)" }}], {{ duration: 180, easing: "cubic-bezier(.23, 1, .32, 1)" }});
}}

// Build period radios
const pg = document.getElementById("periodGroup");
pg.innerHTML = `<span class="indicator" aria-hidden="true"></span>`
  + `<label><input type="radio" name="period" value="all" /><span>All time</span></label>`
  + YEARS.map(y => `<label><input type="radio" name="period" value="${{y}}" ${{String(y) === curPeriod ? "checked" : ""}} /><span>${{y}}</span></label>`).join("");

const indUpdaters = [];
function wireSegments() {{
  document.querySelectorAll(".segments").forEach(group => {{
    const ind = group.querySelector(".indicator");
    function pos(anim = false) {{
      const sel = group.querySelector(":checked")?.closest("label");
      if (!sel || !ind) return;
      group.toggleAttribute("data-motion", anim && canAnimate());
      ind.style.width = `${{sel.offsetWidth}}px`;
      ind.style.transform = `translateX(${{sel.offsetLeft}}px)`;
    }}
    indUpdaters.push(pos);
    group.addEventListener("change", ({{ target }}) => {{
      const {{ name, value }} = target;
      if (name === "theme") {{ curTheme = value; stageEl.dataset.theme = value; }}
      else if (name === "view") {{
        curView = value;
        document.querySelectorAll(".view-panel").forEach(p => p.classList.remove("active"));
        document.getElementById("view-" + value).classList.add("active");
        renderCurrent();
      }} else if (name === "period") {{
        curPeriod = value; selCountry = null; qIdx = 0; shelfLimit = 24;
        renderCurrent();
      }} else if (name === "cadence") {{
        cadMode = value;
        renderOverview(getViewModel());
      }}
      pos(true);
    }});
    const ro = new ResizeObserver(() => pos(false));
    group.querySelectorAll("label").forEach(l => ro.observe(l));
    pos(false);
  }});
}}

function inspectBook(id) {{
  const b = BY_ID[id]; if (!b) return;
  const el = document.getElementById("dossierStrip");
  const stars = b.rating ? "★".repeat(b.rating) : "Unrated";
  const tr = b.translators.length ? ` · Tr: ${{esc(b.translators.join(", "))}}` : "";
  el.innerHTML = `
    <img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" />
    <div style="flex:1;min-width:0;">
      <div style="font-size:13px;font-weight:600;color:var(--ink);">${{esc(b.title)}}</div>
      <div class="sub">${{esc(b.authors.join(", "))}}${{b.countries.length ? " · " + esc(b.countries.join(", ")) : ""}}${{tr}}</div>
      <div class="numeric" style="font-size:10.5px;color:var(--ink-muted);margin-top:4px;">${{b.date_read}} &middot; ${{fmt(b.pages)}}p &middot; ${{fmtYr(b.original_publish_year)}} &middot; ${{b.language}} &middot; ${{b.format}} &middot; ${{stars}}</div>
    </div>
    <button class="btn-q" type="button" onclick="document.getElementById('dossierStrip').classList.remove('open')">Close</button>
  `;
  el.classList.add("open");
}}

function getViewModel() {{
  const isAll = curPeriod === "all";
  const yr = isAll ? null : Number(curPeriod);
  const books = isAll ? ALL : ALL.filter(b => b.year === yr);
  const prev = (!isAll && YEARS.includes(yr - 1)) ? ALL.filter(b => b.year === yr - 1) : null;
  const pages = books.reduce((a, b) => a + b.pages, 0);

  const amap = new Map();
  books.forEach(b => b.authors.forEach(an => {{
    if (!amap.has(an)) amap.set(an, {{ name: an, books: [], pages: 0 }});
    amap.get(an).books.push(b); amap.get(an).pages += b.pages;
  }}));
  const authors = [...amap.values()].map(a => ({{ ...a, meta: AUTH_BY[a.name] || {{}}, count: a.books.length, isNew: !isAll && (AUTH_BY[a.name]?.first_read_year === yr) }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages);

  const cmap = new Map();
  books.forEach(b => b.countries.forEach(c => {{
    if (!DATA.countries_geo[c]) return;
    if (!cmap.has(c)) cmap.set(c, {{ country: c, geo: DATA.countries_geo[c], books: [], pages: 0, authors: new Set() }});
    const e = cmap.get(c); e.books.push(b); e.pages += b.pages;
    b.authors.forEach(an => {{ if (AUTH_BY[an]?.country === c) e.authors.add(an); }});
  }}));
  const countries = [...cmap.values()].map(c => ({{ ...c, count: c.books.length, authorList: [...c.authors] }}))
    .sort((a, b) => b.count - a.count || b.pages - a.pages);

  const smap = new Map();
  books.forEach(b => new Set(b.shelves).forEach(s => smap.set(s, (smap.get(s) || 0) + 1)));
  const shelves = [...smap.entries()].sort((a, b) => b[1] - a[1]);

  const ids = new Set(books.map(b => b.id));
  const highlights = DATA.highlights.filter(h => ids.has(h.book_id));
  return {{ isAll, yr, books, prev, pages, authors, countries, shelves, highlights }};
}}

function renderOverview(v) {{
  document.getElementById("periodBadge").textContent = v.isAll ? `${{FIRST}}–${{LATEST}} · ${{v.books.length}}b` : `${{v.yr}} · ${{v.books.length}}b`;
  document.getElementById("heroEyebrow").textContent = v.isAll ? `YOUR LIBRARY · ${{FIRST}}–${{LATEST}}` : `YOUR LIBRARY · ${{v.yr}}`;
  document.getElementById("heroTitle").textContent = v.isAll ? "A decade of reading." : "Your year in books.";

  const dated = v.books.filter(b => b.original_publish_year != null);
  const old = dated.length ? dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b) : null;
  const neu = dated.length ? dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b) : null;
  const virtPct = Math.round(100 * v.books.filter(b => b.format === "virtual").length / Math.max(1, v.books.length));
  document.getElementById("heroLead").textContent = v.isAll
    ? `${{fmt(v.books.length)}} volumes and ${{fmt(v.pages)}} pages across ${{YEARS.length}} years${{old && neu ? `, from ${{fmtYr(old.original_publish_year)}} to ${{fmtYr(neu.original_publish_year)}}` : ""}}.`
    : `${{fmt(v.books.length)}} volumes (${{fmt(v.pages)}} pages), ${{virtPct}}% virtual${{old && neu ? ` · ${{fmtYr(old.original_publish_year)}} to ${{fmtYr(neu.original_publish_year)}}` : ""}}.`;

  const picks = [], seenA = new Set();
  for (const b of [...v.books].sort((a, b) => (b.rating || 0) - (a.rating || 0) || b.pages - a.pages)) {{
    const k = b.authors[0] || b.id;
    if (!seenA.has(k) && b.thumb_abs) {{ picks.push(b); seenA.add(k); }}
    if (picks.length === 3) break;
  }}
  document.getElementById("heroCovers").innerHTML = picks.map(b =>
    `<button class="hc-btn" type="button" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})"><img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" /></button>`
  ).join("");

  updateNum(document.getElementById("kBooks"), v.books.length);
  updateNum(document.getElementById("kPages"), v.pages);
  updateNum(document.getElementById("kAuthors"), v.authors.length);
  updateNum(document.getElementById("kCountries"), v.countries.length);

  if (!v.isAll && v.prev && v.prev.length) {{
    const dB = Math.round(100 * (v.books.length - v.prev.length) / v.prev.length);
    document.getElementById("kBooksSub").textContent = `${{dB >= 0 ? "+" : ""}}${{dB}}% vs ${{v.yr - 1}}`;
  }} else {{
    document.getElementById("kBooksSub").textContent = v.isAll ? `${{YEARS.length}} active years` : "Single year";
  }}
  document.getElementById("kPagesSub").textContent = `avg ${{Math.round(v.pages / Math.max(1, v.books.length))}}p/book`;
  const newA = v.authors.filter(a => a.isNew).length;
  document.getElementById("kAuthorsSub").textContent = v.isAll ? "distinct voices" : `${{newA}} new (${{v.authors.length ? Math.round(100 * newA / v.authors.length) : 0}}%)`;
  document.getElementById("kCountriesSub").textContent = `${{new Set(v.countries.map(c => c.geo.continent)).size}} continents`;

  // Cadence SVG (fixed height 185px)
  const W = 660, H = 185, padL = 40, padR = 10, padT = 20, padB = 24;
  const pW = W - padL - padR, pH = H - padT - padB;
  const rows = v.isAll
    ? YEARS.map(y => {{
        const bs = ALL.filter(b => b.year === y);
        return {{
          lbl: String(y), books: bs, count: bs.length,
          pages: bs.reduce((a, b) => a + b.pages, 0),
          proseP: bs.filter(b => b.broad_medium === "prose").reduce((a, b) => a + b.pages, 0),
          visP: bs.filter(b => b.broad_medium === "visual").reduce((a, b) => a + b.pages, 0),
          proseB: bs.filter(b => b.broad_medium === "prose").length,
          visB: bs.filter(b => b.broad_medium === "visual").length,
          phys: bs.filter(b => b.format === "physical").length,
          virt: bs.filter(b => b.format === "virtual").length,
          aud: bs.filter(b => b.format === "audiobook").length,
        }};
      }})
    : ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"].map((lbl, i) => {{
        const bs = v.books.filter(b => b.month === i + 1);
        return {{
          lbl, books: bs, count: bs.length,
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

  document.getElementById("cadenceTitle").textContent = v.isAll ? "Annual rhythm (2016–2026)" : `Monthly rhythm (${{v.yr}})`;
  const isFmt = cadMode === "formats", isP = cadMode === "pages";
  document.getElementById("cadenceLegend").innerHTML = isFmt
    ? `<span class="leg-i"><span class="sw" style="background:var(--chart-2)"></span>Physical</span><span class="leg-i"><span class="sw" style="background:var(--accent)"></span>Virtual</span><span class="leg-i"><span class="sw" style="background:var(--chart-4)"></span>Audiobook</span>`
    : `<span class="leg-i"><span class="sw" style="background:var(--chart-2)"></span>Prose</span><span class="leg-i"><span class="sw" style="background:var(--chart-4)"></span>Visual</span>`;

  const maxRaw = Math.max(1, ...rows.map(r => isP ? r.pages : r.count));
  const yMax = isP ? Math.ceil(maxRaw / (v.isAll ? 10000 : 500)) * (v.isAll ? 10000 : 500) : Math.max(4, Math.ceil(maxRaw / (v.isAll ? 20 : 2)) * (v.isAll ? 20 : 2));
  const step = pW / rows.length, barW = Math.min(34, step * 0.56);

  let svg = `<svg width="100%" height="185" viewBox="0 0 ${{W}} ${{H}}">`;
  for (let i = 0; i <= 4; i++) {{
    const val = Math.round(yMax * i / 4);
    const y = padT + pH - (val / yMax) * pH;
    svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="${{i===0?'var(--hairline-strong)':'var(--hairline)'}}" stroke-width="1" />`;
    svg += `<text x="${{padL-6}}" y="${{y+3.5}}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--mono)" font-size="9.5">${{isP && val >= 1000 ? (val/1000)+'k' : val}}</text>`;
  }}
  rows.forEach((r, i) => {{
    const cx = padL + i * step + step / 2, x = cx - barW / 2;
    svg += `<g class="cb" data-i="${{i}}" style="cursor:pointer;">`;
    if (isFmt) {{
      const h1 = (r.phys / yMax) * pH, h2 = (r.virt / yMax) * pH, h3 = (r.aud / yMax) * pH;
      const y1 = padT + pH - h1, y2 = y1 - h2, y3 = y2 - h3;
      if (r.phys) svg += `<rect x="${{x}}" y="${{y1}}" width="${{barW}}" height="${{h1}}" rx="1.5" fill="var(--chart-2)" />`;
      if (r.virt) svg += `<rect x="${{x}}" y="${{y2}}" width="${{barW}}" height="${{h2}}" rx="1.5" fill="var(--accent)" />`;
      if (r.aud) svg += `<rect x="${{x}}" y="${{y3}}" width="${{barW}}" height="${{Math.max(2,h3)}}" rx="1.5" fill="var(--chart-4)" />`;
      if (r.count) svg += `<text x="${{cx}}" y="${{y3-4}}" text-anchor="middle" fill="var(--ink-secondary)" font-family="var(--mono)" font-size="9.5">${{r.count}}</text>`;
    }} else {{
      const a = isP ? r.proseP : r.proseB, b = isP ? r.visP : r.visB, tot = isP ? r.pages : r.count;
      const hA = (a / yMax) * pH, hB = (b / yMax) * pH;
      const yA = padT + pH - hA, yB = yA - hB;
      if (a) svg += `<rect x="${{x}}" y="${{yA}}" width="${{barW}}" height="${{Math.max(2,hA)}}" rx="1.5" fill="var(--chart-2)" />`;
      if (b) svg += `<rect x="${{x}}" y="${{yB}}" width="${{barW}}" height="${{Math.max(2,hB)}}" rx="1.5" fill="var(--chart-4)" />`;
      if (tot) svg += `<text x="${{cx}}" y="${{yB-4}}" text-anchor="middle" fill="var(--ink-secondary)" font-family="var(--mono)" font-size="9.5">${{isP && v.isAll && tot >= 1000 ? (tot/1000).toFixed(1)+'k' : fmt(tot)}}</text>`;
    }}
    svg += `<text x="${{cx}}" y="${{H-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--mono)" font-size="9.5">${{r.lbl}}</text></g>`;
  }});
  svg += `</svg>`;
  document.getElementById("cadenceSvg").innerHTML = svg;
  const peak = rows.reduce((a, b) => b.pages > a.pages ? b : a, rows[0]);
  document.getElementById("cadenceHover").textContent = `Peak: ${{peak.lbl}} (${{peak.count}} books · ${{fmt(peak.pages)}}p). Hover any column for details.`;
  document.querySelectorAll("#cadenceSvg .cb").forEach(g => {{
    const r = rows[Number(g.dataset.i)];
    g.addEventListener("mouseenter", () => {{
      document.getElementById("cadenceHover").textContent = `${{r.lbl}}: ${{r.count}} books · ${{fmt(r.pages)}}p · Phys ${{r.phys}}, Virt ${{r.virt}}, Aud ${{r.aud}}`;
    }});
    g.addEventListener("click", () => {{
      if (v.isAll) {{
        const inp = document.querySelector(`#periodGroup input[value="${{r.lbl}}"]`);
        if (inp) {{ inp.checked = true; inp.dispatchEvent(new Event("change", {{ bubbles: true }})); }}
      }} else if (r.books.length) inspectBook(r.books[0].id);
    }});
  }});

  // 3-Column Breakdown (strictly neutral hairlines)
  const parts = v.isAll
    ? [
        {{ idx: "01 / Early Archive", range: "2016 — 2019", bs: v.books.filter(b => b.year <= 2019) }},
        {{ idx: "02 / Peak Expansion", range: "2020 — 2021", bs: v.books.filter(b => b.year >= 2020 && b.year <= 2021) }},
        {{ idx: "03 / Curated Years", range: "2022 — 2026", bs: v.books.filter(b => b.year >= 2022) }},
      ]
    : [
        {{ idx: "01 / Opening", range: "Jan — Apr", bs: v.books.filter(b => b.month <= 4) }},
        {{ idx: "02 / Middle", range: "May — Aug", bs: v.books.filter(b => b.month >= 5 && b.month <= 8) }},
        {{ idx: "03 / Close", range: "Sep — Dec", bs: v.books.filter(b => b.month >= 9) }},
      ];
  document.getElementById("breakdownGrid").innerHTML = parts.map(p => {{
    const pgSum = p.bs.reduce((a, b) => a + b.pages, 0);
    const covs = [...p.bs].sort((a, b) => b.pages - a.pages).slice(0, 3);
    return `
      <article>
        <div class="eyebrow">${{p.idx}}</div>
        <div class="disp" style="font-size:16px;">${{p.range}}</div>
        <div class="numeric" style="font-size:11px;color:var(--ink-muted);">${{p.bs.length}} books &middot; ${{fmt(pgSum)}}p</div>
        <div class="bd-covers">${{covs.map(b => `<button type="button" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})"><img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" /></button>`).join("")}}</div>
      </article>
    `;
  }}).join("");
}}

function renderAtlasView(v) {{
  // Chronoscope
  const dated = v.books.filter(b => b.original_publish_year != null);
  if (dated.length) {{
    const old = dated.reduce((a, b) => a.original_publish_year < b.original_publish_year ? a : b);
    const neu = dated.reduce((a, b) => a.original_publish_year > b.original_publish_year ? a : b);
    const longest = dated.reduce((a, b) => a.pages > b.pages ? a : b);
    document.getElementById("chronoTitle").textContent = `${{fmt(neu.original_publish_year - old.original_publish_year)}} years (${{fmtYr(old.original_publish_year)}} → ${{fmtYr(neu.original_publish_year)}})`;
    document.getElementById("chronoSub").textContent = `${{dated.length}} dated`;
    const W = 660, H = 180, padL = 42, padR = 14, padT = 18, padB = 26;
    const pW = W - padL - padR, pH = H - padT - padB;
    const minY = old.original_publish_year;
    const knots = minY < -600
      ? [[-2100,0],[-500,0.14],[500,0.24],[1500,0.38],[1800,0.52],[1900,0.68],[2000,0.86],[2026,1]]
      : (minY < 1400 ? [[-500,0],[1400,0.12],[1600,0.24],[1800,0.38],[1900,0.56],[2000,0.80],[2026,1]] : [[Math.min(1800,minY-20),0],[1900,0.3],[1960,0.55],[2000,0.8],[2026,1]]);
    const xY = yr => {{
      for (let i = 0; i < knots.length - 1; i++) {{
        const [y0,p0] = knots[i], [y1,p1] = knots[i+1];
        if (yr <= y1) return padL + (p0 + Math.max(0,Math.min(1,(yr-y0)/(y1-y0)))*(p1-p0))*pW;
      }}
      return padL + pW;
    }};
    const maxP = Math.max(600, Math.ceil(Math.max(...dated.map(b => b.pages)) / 250) * 250);
    const yP = p => padT + pH - (p / maxP) * pH;
    let svg = `<svg width="100%" height="180" viewBox="0 0 ${{W}} ${{H}}">`;
    [0, Math.round(maxP/2), maxP].forEach((val, idx) => {{
      const y = yP(val);
      svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="${{idx===0?'var(--hairline-strong)':'var(--hairline)'}}" />`;
      svg += `<text x="${{padL-6}}" y="${{y+3.5}}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--mono)" font-size="9.5">${{val}}p</text>`;
    }});
    const ticks = minY < -600 ? [[-2000,"2000 BCE"],[-400,"400 BCE"],[1500,"1500"],[1800,"1800"],[1900,"1900"],[2000,"2000"],[2025,"2025"]]
      : (minY < 1400 ? [[-423,"423 BCE"],[1485,"1485"],[1700,"1700"],[1850,"1850"],[1950,"1950"],[2000,"2000"],[2025,"2025"]] : [[1850,"1850"],[1900,"1900"],[1960,"1960"],[2000,"2000"],[2025,"2025"]]);
    ticks.forEach(([yr,lb]) => svg += `<text x="${{xY(yr)}}" y="${{H-7}}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--mono)" font-size="9.5">${{lb}}</text>`);
    dated.forEach(b => {{
      const isK = b.id === old.id || b.id === longest.id;
      svg += `<circle cx="${{xY(b.original_publish_year).toFixed(1)}}" cy="${{yP(b.pages).toFixed(1)}}" r="${{isK?5:3.8}}" fill="${{isK?'var(--accent)':(b.broad_medium==='visual'?'var(--chart-4)':'var(--chart-1)')}}" fill-opacity="0.82" stroke="var(--bg)" stroke-width="1" style="cursor:pointer;" onclick="inspectBook(${{b.id}})"><title>${{esc(b.short_title)}} (${{fmtYr(b.original_publish_year)}}, ${{b.pages}}p)</title></circle>`;
    }});
    const ox = xY(old.original_publish_year), oy = yP(old.pages);
    const oLblY = Math.max(padT + 10, oy - 26);
    svg += `<line x1="${{ox.toFixed(1)}}" y1="${{(oy - 6).toFixed(1)}}" x2="${{ox.toFixed(1)}}" y2="${{(oLblY + 3).toFixed(1)}}" stroke="var(--hairline-strong)" stroke-width="1" />`;
    svg += `<text x="${{ox.toFixed(1)}}" y="${{oLblY.toFixed(1)}}" fill="var(--ink-secondary)" font-family="var(--mono)" font-size="9.5">${{esc(old.short_title)}}</text>`;
    svg += `</svg>`;
    document.getElementById("chronoSvg").innerHTML = svg;
  }}

  // World Atlas
  if (!v.countries.length) return;
  if (!selCountry || !v.countries.some(c => c.country === selCountry)) selCountry = v.countries[0].country;
  document.getElementById("atlasTitle").textContent = `${{v.countries.length}} countries`;
  const W = 660, H = 240, latMin = -56, latMax = 82;
  const proj = (lon, lat) => [(lon + 180) / 360 * W, (latMax - lat) / (latMax - latMin) * H];
  const maxC = v.countries[0].count;
  const tone = cnt => cnt/maxC >= 0.66 ? "var(--chart-1)" : (cnt/maxC >= 0.35 ? "var(--chart-2)" : (cnt/maxC >= 0.16 ? "var(--chart-3)" : "var(--chart-4)"));
  let svg = `<svg width="100%" height="240" viewBox="0 0 ${{W}} ${{H}}">`;
  DATA.world_paths.forEach(d => svg += `<path d="${{d}}" fill="var(--surface-2)" stroke="var(--hairline-strong)" stroke-width="0.6" />`);
  v.countries.forEach(c => {{
    const [x, y] = proj(c.geo.lon, c.geo.lat);
    const r = Math.min(14, 4 + Math.sqrt(c.count) * (v.isAll ? 1.8 : 2.6));
    const sel = c.country === selCountry;
    svg += `<g style="cursor:pointer;" onclick="pickC('${{esc(c.country)}}')">`;
    if (sel) svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{(r+3.5).toFixed(1)}}" fill="none" stroke="var(--accent)" stroke-width="1.4" />`;
    svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{r.toFixed(1)}}" fill="${{sel?'var(--accent)':tone(c.count)}}" stroke="var(--bg)" stroke-width="1" />`;
    if (r >= 7.5) svg += `<text x="${{x.toFixed(1)}}" y="${{(y+3).toFixed(1)}}" text-anchor="middle" fill="var(--surface)" font-family="var(--mono)" font-size="8">${{c.count}}</text>`;
    svg += `</g>`;
  }});
  svg += `</svg>`;
  document.getElementById("atlasSvg").innerHTML = svg;
  document.getElementById("countryList").innerHTML = v.countries.map(c =>
    `<button class="c-row" type="button" data-active="${{c.country===selCountry}}" onclick="pickC('${{esc(c.country)}}')"><span>${{esc(c.country)}}</span><span class="numeric">${{c.count}}b</span></button>`
  ).join("");
  const cur = v.countries.find(c => c.country === selCountry) || v.countries[0];
  document.getElementById("atlasDetail").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
      <div>
        <div style="font-size:13px;font-weight:600;">${{esc(cur.country)}} &middot; ${{cur.count}} books &middot; ${{fmt(cur.pages)}}p</div>
        <div class="sub">${{esc(cur.authorList.slice(0,5).join(", "))}}${{cur.authorList.length>5?` +${{cur.authorList.length-5}}`:""}}</div>
      </div>
      <div style="display:flex;gap:5px;">${{cur.books.slice(0,5).map(b => `<img src="${{b.thumb_abs}}" title="${{esc(b.short_title)}}" onclick="inspectBook(${{b.id}})" style="width:26px;height:39px;object-fit:contain;cursor:pointer;border-radius:var(--radius-sm);" />`).join("")}}</div>
    </div>
  `;
}}
function pickC(c) {{ selCountry = c; renderAtlasView(getViewModel()); }}

function renderVoicesView(v) {{
  const maxS = v.shelves.length ? v.shelves[0][1] : 1;
  document.getElementById("shelfBars").innerHTML = v.shelves.slice(0, 7).map(([s, cnt]) => `
    <div class="rank-row">
      <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(s)}}</span>
      <span class="rank-track"><span class="rank-fill" style="width:${{(100*cnt/maxS).toFixed(1)}}%"></span></span>
      <span class="numeric" style="text-align:right;color:var(--ink-muted);">${{cnt}}</span>
    </div>
  `).join("");

  const en = v.books.filter(b => b.language === "English").length;
  const es = v.books.filter(b => b.language === "Spanish").length;
  const phys = v.books.filter(b => b.format === "physical").length;
  const virt = v.books.filter(b => b.format === "virtual").length;
  const aud = v.books.filter(b => b.format === "audiobook").length;
  document.getElementById("distSummary").innerHTML = `
    <div class="eyebrow">Composition</div>
    <div class="numeric" style="font-size:11.5px;color:var(--ink-secondary);margin-top:6px;">EN ${{en}} · ES ${{es}} &nbsp;|&nbsp; Physical ${{phys}} · Virtual ${{virt}}${{aud?` · Audio ${{aud}}`:""}}</div>
  `;

  document.getElementById("authTitle").textContent = `Top authors (${{v.authors.length}} total)`;
  document.getElementById("authList").innerHTML = v.authors.slice(0, 6).map(a => `
    <button class="auth-row" type="button" onclick="inspectBook(${{a.books[0].id}})">
      ${{a.meta.portrait_abs ? `<img class="av" src="${{a.meta.portrait_abs}}" alt="${{esc(a.name)}}" />` : `<span class="av-m">${{initMonogram(a.name)}}</span>`}}
      <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{esc(a.name)}}</span>
      <span class="numeric" style="font-size:11px;color:var(--ink-muted);">${{a.count}}b · ${{fmt(a.pages)}}p</span>
    </button>
  `).join("");

  const qb = document.getElementById("quoteBox");
  if (!v.highlights.length) {{
    qb.innerHTML = `<div class="eyebrow">Highlights</div><p class="sub">No matched Kindle highlights for ${{v.yr}}. Switch to 2020, 2021, 2022, 2026, or All time.</p>`;
  }} else {{
    const idx = ((qIdx % v.highlights.length) + v.highlights.length) % v.highlights.length;
    const h = v.highlights[idx];
    qb.innerHTML = `
      <div class="sec-head" style="margin-bottom:0;">
        <span class="eyebrow">${{esc(h.book)}} &middot; ${{h.date_read}}</span>
        <div style="display:flex;gap:6px;align-items:center;">
          <button class="btn-q" type="button" onclick="stepQ(-1)">&larr;</button>
          <span class="numeric" style="font-size:11px;color:var(--ink-muted);">${{idx+1}} / ${{v.highlights.length}}</span>
          <button class="btn-q" type="button" onclick="stepQ(1)">&rarr;</button>
        </div>
      </div>
      <blockquote>${{esc(h.text)}}</blockquote>
      <div class="numeric" style="font-size:11px;color:var(--ink-muted);">${{esc(h.author)}}${{h.location ? " · Loc. " + h.location : ""}}</div>
    `;
  }}
}}
function stepQ(d) {{ qIdx += d; renderVoicesView(getViewModel()); }}

function renderShelfView(v) {{
  const list = v.books.filter(b => {{
    if (shelfFilter === "all") return true;
    if (shelfFilter === "prose" || shelfFilter === "visual") return b.broad_medium === shelfFilter;
    if (shelfFilter === "English" || shelfFilter === "Spanish") return b.language === shelfFilter;
    return b.format === shelfFilter;
  }}).sort((a, b) => b.date_read.localeCompare(a.date_read));

  document.getElementById("shelfTitle").textContent = `${{list.length}} of ${{v.books.length}} books`;
  const vis = list.slice(0, shelfLimit);
  document.getElementById("shelfGrid").innerHTML = vis.map(b => `
    <button class="sb" type="button" onclick="inspectBook(${{b.id}})">
      <span class="sb-cov"><img src="${{b.thumb_abs}}" alt="${{esc(b.short_title)}}" /></span>
      <span class="sb-t">${{esc(b.short_title)}}</span>
      <span class="sb-m">${{b.date_read.slice(0,7)}} · ${{b.pages}}p</span>
    </button>
  `).join("");
  document.getElementById("shelfMore").innerHTML = list.length > vis.length
    ? `<button class="btn-q" type="button" onclick="moreShelf()">Show more (${{list.length - vis.length}} remaining)</button>`
    : "";
}}
function moreShelf() {{ shelfLimit += 36; renderShelfView(getViewModel()); }}

document.getElementById("shelfPills").addEventListener("click", e => {{
  const btn = e.target.closest("button"); if (!btn) return;
  shelfFilter = btn.dataset.f; shelfLimit = 24;
  document.querySelectorAll("#shelfPills button").forEach(b => {{
    b.style.borderColor = b === btn ? "var(--accent)" : "var(--hairline)";
    b.style.color = b === btn ? "var(--accent)" : "var(--ink-secondary)";
  }});
  renderShelfView(getViewModel());
}});

function renderCurrent() {{
  const v = getViewModel();
  if (curView === "overview") renderOverview(v);
  else if (curView === "atlas") renderAtlasView(v);
  else if (curView === "voices") renderVoicesView(v);
  else if (curView === "shelf") renderShelfView(v);
}}

wireSegments();
renderCurrent();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build T3 inline multi-year 3-theme Reading Wrapped preview.")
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
