"""
Read-only multi-year & all-time extractor for an Obsidian book library
structured like Sapientia's Library_base.base (`Arte/Libros/Library/Authors`).

Extracts all read books across all years, currently-reading titles, and author
metadata + portraits. Writes derived JSON and optimized thumbnails into the
specified external output directory (never touching the Obsidian vault).
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from PIL import Image, ImageOps

from world_geo import COUNTRY_COORDS

VISUAL_SHELVES = {"novela-grafica", "manga", "historia-arte"}

COUNTRY_NORMALIZE = {
    "England": "United Kingdom",
    "Scotland": "United Kingdom",
    "Wales": "United Kingdom",
    "United Kingdom": "United Kingdom",
    "Prussia": "Germany",
    "Germany": "Germany",
}

SHORT_TITLE_OVERRIDES = {
    "Poe: Stories and Poems: A Graphic Novel (A Haunting Visual Adaptation and Retelling of Edgar Allan Poe's Chilling Works - For Young Adults and Teens)": "Poe: Stories and Poems",
    "Batman: The Court of Owls Saga: DC Compact Comics Edition": "Batman: Court of Owls",
    "Watchmen: DC Compact Comics Edition": "Watchmen",
    "Genghis Khan and the Making of the Modern World": "Genghis Khan & the Modern World",
    "Los mitos que nos dieron traumas: México en el diván": "Los mitos que nos dieron traumas",
    "Frankenstein: Junji Ito Story Collection": "Frankenstein (Junji Ito)",
    "Persepolis: The Story of a Childhood": "Persepolis",
    "Persepolis 2: The Story of a Return": "Persepolis 2",
    "Hyperion (Hyperion Cantos, Num. 1)": "Hyperion",
    "The Fall of Hyperion (Hyperion Cantos, Num. 2)": "The Fall of Hyperion",
    "Endymion (Hyperion Cantos, Num. 3)": "Endymion",
    "The Rise of Endymion (Hyperion Cantos, Num. 4)": "The Rise of Endymion",
    "Hieronymus Bosch. The Complete Works. 45th Ed.": "Hieronymus Bosch: Complete Works",
    "地獄星 レミナ [Jiigokusei Remina]": "Remina (地獄星 レミナ)",
}


def slugify(value: str) -> str:
    norm = unicodedata.normalize("NFKD", value)
    ascii_str = norm.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_str).strip("-")
    if not slug:
        slug = f"item-{abs(hash(value)) % 100000}"
    return slug[:64]


def make_short_title(title: str) -> str:
    if title in SHORT_TITLE_OVERRIDES:
        return SHORT_TITLE_OVERRIDES[title]
    cleaned = re.sub(r"\s*\((?:Spanish Edition|English Edition|Penguin Classics[^)]*|Alba Clásica[^)]*)\)\s*$", "", title, flags=re.I)
    if len(cleaned) > 58 and ":" in cleaned:
        left = cleaned.split(":", 1)[0].strip()
        if len(left) >= 12:
            cleaned = left
    return cleaned.strip() or title


def parse_markdown(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?(.*)", text, re.S)
    if not match:
        return {}, text
    fm = yaml.safe_load(match.group(1)) or {}
    return (fm if isinstance(fm, dict) else {}), match.group(2)


def strip_wikilink(value: Any) -> str:
    if value is None:
        return ""
    s = str(value).strip()
    m = re.match(r"^\[\[(.*?)(?:\|(.*?))?\]\]$", s)
    out = (m.group(2) or m.group(1).split("/")[-1]).strip() if m else s
    return re.sub(r"\s+", " ", out)


def wikilink_target(value: Any) -> str:
    if value is None:
        return ""
    s = str(value).strip()
    m = re.match(r"^\[\[(.*?)(?:\|.*?)?\]\]$", s)
    return m.group(1).strip() if m else s


def parse_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return None


def parse_iso_date(value: Any) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")
    s = str(value).strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m2 = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m2:
        mo, dy, yr = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
        if 1 <= mo <= 12 and 1 <= dy <= 31:
            return f"{yr:04d}-{mo:02d}-{dy:02d}"
    return ""


def parse_reread_entry(value: Any) -> tuple[str, str]:
    """Parse a reread_dates entry (ISO date, M/D/YYYY, or M/D/YYYY-M/D/YYYY span) -> (finish_iso, span_label)."""
    if value is None or value == "":
        return ("", "")
    if isinstance(value, (date, datetime)):
        iso = value.strftime("%Y-%m-%d")
        return (iso, iso)
    s = str(value).strip()
    iso_direct = parse_iso_date(s)
    if iso_direct:
        return (iso_direct, iso_direct)
    # Handle slash-date ranges like "5/12/2022-07/03/2022"
    m = re.match(r"^(\d{1,2}/\d{1,2}/\d{4})\s*[-–—]\s*(\d{1,2}/\d{1,2}/\d{4})$", s)
    if m:
        d0 = parse_iso_date(m.group(1))
        d1 = parse_iso_date(m.group(2))
        if d1:
            return (d1, f"{d0} → {d1}" if d0 else d1)
    # Handle ISO ranges like "2022-05-12..2022-07-03" or "2022-05-12 to 2022-07-03"
    m_iso = re.match(r"^(\d{4}-\d{2}-\d{2})\s*(?:\.\.|to|—|–)\s*(\d{4}-\d{2}-\d{2})$", s)
    if m_iso:
        return (m_iso.group(2), f"{m_iso.group(1)} → {m_iso.group(2)}")
    return ("", "")


def extract_author_bio(body: str) -> tuple[str, str]:
    """Extract clean multi-paragraph biography + compact summary from an author note."""
    m = re.search(r"##\s*Biography\s*\r?\n(.*?)(?:\r?\n<!--|\r?\n##\s|$)", body, re.S)
    if not m:
        return ("", "")
    raw = m.group(1).strip()
    # Strip wikilinks [[Target|Label]] -> Label, [[Target]] -> Target
    cleaned = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", raw)
    cleaned = re.sub(r"\[\[([^\]]+)\]\]", lambda mt: mt.group(1).split("/")[-1], cleaned)
    # Strip markdown emphasis markers while keeping text intact
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.S)
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\r?\n\s*\r?\n", cleaned) if p.strip()]
    full_bio = "\n\n".join(paras)
    if not paras:
        return ("", "")
    first = paras[0]
    if len(first) <= 220:
        short_bio = first
    else:
        sent = re.match(r"^(.{70,220}?[.!?])(?:\s|$)", first)
        short_bio = sent.group(1) if sent else (first[:200].rsplit(" ", 1)[0].rstrip(",;:") + "…")
    return (full_bio, short_bio)


def resolve_cover(raw_cover: Any, library_root: Path, att_index: dict[str, Path]) -> Path | None:
    target = wikilink_target(raw_cover)
    if not target:
        return None
    direct = library_root / target
    if direct.exists():
        return direct
    by_name = att_index.get(Path(target).name.lower())
    if by_name and by_name.exists():
        return by_name
    return None


def optimize_cover(src: Path, dst: Path, max_w: int, max_h: int, quality: int) -> None:
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (245, 241, 232))
            rgba = img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            img = bg
        else:
            img = img.convert("RGB")
        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        if dst.suffix.lower() == ".webp":
            img.save(dst, format="WEBP", quality=quality, method=5)
        else:
            img.save(dst, format="JPEG", quality=quality, optimize=True, progressive=True)


def optimize_portrait(src: Path, dst: Path, size: int, quality: int) -> None:
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (245, 241, 232))
            rgba = img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            img = bg
        else:
            img = img.convert("RGB")
        fitted = ImageOps.fit(img, (size, size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.22))
        if dst.suffix.lower() == ".webp":
            fitted.save(dst, format="WEBP", quality=quality, method=5)
        else:
            fitted.save(dst, format="JPEG", quality=quality, optimize=True, progressive=True)


def classify_medium(shelves: list[str]) -> str:
    sset = set(shelves)
    if "historia-arte" in sset:
        return "artbook"
    if "manga" in sset:
        return "manga"
    if "novela-grafica" in sset:
        return "graphic-novel"
    return "prose"


def classify_broad_medium(medium: str) -> str:
    return "visual" if medium in {"manga", "graphic-novel", "artbook"} else "prose"


def _hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    def lin(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])


def _soften_cloth(r: float, g: float, b: float) -> tuple[int, int, int]:
    """Subtly harmonize raw cover RGB into archival bookcloth ink without losing its true hue."""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    s = min(s, 0.56) * 0.88
    # Keep values clear of pure pitch-black or harsh neon-white glare
    v = max(0.14, min(0.90, v))
    rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
    return (int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255)))


def extract_spine_palette(img_path: Path | None) -> tuple[str, str, str]:
    """Sample a cover's authentic dominant bookcloth color, readable ink foreground, and accent band."""
    if not img_path or not img_path.exists():
        return ("#2E2925", "#F5F1E8", "#82382F")
    try:
        with Image.open(img_path) as im:
            small = im.convert("RGB").resize((28, 42), Image.Resampling.BILINEAR)
            arr = np.asarray(small, dtype=np.float32).reshape(-1, 3)
    except Exception:
        return ("#2E2925", "#F5F1E8", "#82382F")

    # Quantize pixels into 5-bit bins to find real cover clusters
    bins = (arr // 24).astype(np.int32)
    keys = bins[:, 0] * 144 + bins[:, 1] * 12 + bins[:, 2]
    uniq, counts = np.unique(keys, return_counts=True)
    order = np.argsort(-counts)

    clusters: list[tuple[float, tuple[float, float, float], float]] = []
    total = float(len(arr))
    for idx in order[:16]:
        mask = keys == uniq[idx]
        mean_rgb = arr[mask].mean(axis=0)
        frac = counts[idx] / total
        h, s, v = colorsys.rgb_to_hsv(*(mean_rgb / 255.0))
        clusters.append((frac, (float(mean_rgb[0]), float(mean_rgb[1]), float(mean_rgb[2])), s))

    # Pick dominant body color: prefer chromatic or deep cover field over tiny white borders,
    # unless the cover itself is genuinely white/ivory paper (>=45% coverage).
    chosen_rgb = clusters[0][1]
    if clusters[0][0] < 0.48:
        best_score = -1.0
        for frac, rgb, sat in clusters[:10]:
            h, s, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb))
            is_pale_margin = v > 0.88 and s < 0.12
            weight = frac * (0.45 if is_pale_margin else (1.0 + 0.9 * s))
            if weight > best_score:
                best_score = weight
                chosen_rgb = rgb

    bg_rgb = _soften_cloth(*chosen_rgb)
    lum = _rel_luminance(bg_rgb)
    fg_hex = "#1C1B19" if lum > 0.36 else "#F2ECE0"

    # Secondary accent band: highest-saturation distinct cluster (falls back to oxblood/gold)
    band_rgb = None
    best_band = -1.0
    for frac, rgb, sat in clusters:
        if frac < 0.025:
            continue
        dist = sum((rgb[i] - bg_rgb[i]) ** 2 for i in range(3)) ** 0.5
        if dist < 55:
            continue
        score = sat * 1.4 + min(frac, 0.25)
        if score > best_band:
            best_band = score
            band_rgb = _soften_cloth(*rgb)

    band_hex = _hex(band_rgb) if band_rgb else ("#82382F" if lum > 0.36 else "#C89B7B")
    return (_hex(bg_rgb), fg_hex, band_hex)


def extract_library(vault_root: Path, out_root: Path, library_rel: str = "Arte/Libros/Library") -> dict[str, Any]:
    library_root = vault_root / library_rel
    authors_root = library_root / "Authors"
    attachments_root = library_root / "Attachments"

    if not authors_root.exists():
        raise FileNotFoundError(f"Library Authors folder not found: {authors_root}")

    assets_covers = out_root / "assets" / "covers"
    assets_authors = out_root / "assets" / "authors"
    assets_thumbs_covers = out_root / "assets" / "thumbs" / "covers"
    assets_thumbs_authors = out_root / "assets" / "thumbs" / "authors"

    att_index = {p.name.lower(): p for p in attachments_root.rglob("*") if p.is_file()}

    raw_authors: dict[str, dict[str, Any]] = {}
    raw_books: list[dict[str, Any]] = []

    for md_path in sorted(authors_root.rglob("*.md")):
        fm, body = parse_markdown(md_path)
        tags = fm.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        tags_norm = [str(t).strip().lower() for t in tags]

        if "author" in tags_norm:
            name = str(fm.get("name") or md_path.stem).strip()
            raw_country = strip_wikilink(fm.get("country") or "")
            norm_country = COUNTRY_NORMALIZE.get(raw_country, raw_country or "Unknown")
            bio_full, bio_short = extract_author_bio(body)
            raw_authors[md_path.stem] = {
                "name": name,
                "stem": md_path.stem,
                "country_raw": raw_country,
                "country": norm_country,
                "birth_year": parse_int(fm.get("birth_year")),
                "death_year": parse_int(fm.get("death_year")),
                "sex": str(fm.get("sex") or "").strip(),
                "bio": bio_full,
                "bio_short": bio_short,
                "cover_src": resolve_cover(fm.get("cover"), library_root, att_index),
            }

        if "book" in tags_norm:
            title = str(fm.get("title") or md_path.stem).strip()
            author_list = fm.get("author") or []
            if isinstance(author_list, str):
                author_list = [author_list]
            author_names = [strip_wikilink(a) for a in author_list if strip_wikilink(a)]

            translators = fm.get("translator") or []
            if isinstance(translators, str):
                translators = [translators]
            translators = [strip_wikilink(t) for t in translators if strip_wikilink(t)]

            shelves = fm.get("bookshelves") or []
            if isinstance(shelves, str):
                shelves = [shelves]
            shelves = [strip_wikilink(s) for s in shelves if strip_wikilink(s)]

            rereads = fm.get("reread_dates") or []
            if isinstance(rereads, str):
                rereads = [rereads]
            reread_dates: list[str] = []
            reread_spans: list[str] = []
            for r in rereads:
                rd, rspan = parse_reread_entry(r)
                if rd:
                    reread_dates.append(rd)
                    reread_spans.append(rspan)

            date_read = parse_iso_date(fm.get("date_read"))
            date_added = parse_iso_date(fm.get("date_added"))
            rating_val = parse_int(fm.get("rating"))

            raw_books.append(
                {
                    "title": title,
                    "short_title": make_short_title(title),
                    "authors": author_names,
                    "translators": translators,
                    "status": str(fm.get("status") or "").strip().lower(),
                    "rating": rating_val if rating_val and rating_val > 0 else None,
                    "read_count": parse_int(fm.get("read_count")),
                    "date_added": date_added,
                    "date_read": date_read,
                    "reread_dates": reread_dates,
                    "reread_spans": reread_spans,
                    "language": str(fm.get("language") or "Unknown").strip(),
                    "publisher": str(fm.get("publisher") or "").strip(),
                    "original_publish_year": parse_int(fm.get("original_publish_year")),
                    "pages": parse_int(fm.get("pages")) or 0,
                    "format": str(fm.get("format") or "unknown").strip().lower(),
                    "shelves": shelves,
                    "cover_src": resolve_cover(fm.get("cover"), library_root, att_index),
                }
            )

    # All read books with date_read (367/367 in Sapientia)
    read_raw = [b for b in raw_books if b["status"] == "read" and b["date_read"]]
    read_raw.sort(key=lambda b: (b["date_read"], b["date_added"], b["title"]))

    books: list[dict[str, Any]] = []
    used_slugs: set[str] = set()
    read_author_names: set[str] = set()

    for idx, b in enumerate(read_raw, start=1):
        base_slug = slugify(f"{idx:03d}-{b['short_title']}")
        slug = base_slug
        while slug in used_slugs:
            slug = f"{base_slug}-{idx}"
        used_slugs.add(slug)

        cover_rel = ""
        thumb_rel = ""
        cover_dst = assets_covers / f"{slug}.webp"
        if b["cover_src"]:
            optimize_cover(b["cover_src"], cover_dst, max_w=280, max_h=420, quality=78)
            optimize_cover(b["cover_src"], assets_thumbs_covers / f"{slug}.webp", max_w=110, max_h=165, quality=74)
            cover_rel = f"assets/covers/{slug}.webp"
            thumb_rel = f"assets/thumbs/covers/{slug}.webp"

        d_read = date.fromisoformat(b["date_read"])
        year = d_read.year
        month = d_read.month
        days_since_added = None
        if b["date_added"]:
            d_add = date.fromisoformat(b["date_added"])
            days_since_added = (d_read - d_add).days

        medium = classify_medium(b["shelves"])
        broad_medium = classify_broad_medium(medium)

        countries = []
        countries_raw = []
        for an in b["authors"]:
            read_author_names.add(an)
            am = raw_authors.get(an)
            if am:
                c = am["country"]
                if c and c != "Unknown" and c not in countries:
                    countries.append(c)
                rc = am["country_raw"]
                if rc and rc not in countries_raw:
                    countries_raw.append(rc)

        eff_read_count = max(1, b["read_count"] or 1, 1 + len(b["reread_dates"]))
        books.append(
            {
                "id": idx,
                "slug": slug,
                "title": b["title"],
                "short_title": b["short_title"],
                "authors": b["authors"],
                "translators": b["translators"],
                "rating": b["rating"],
                "read_count": eff_read_count,
                "reread_dates": b["reread_dates"],
                "reread_spans": b["reread_spans"],
                "date_added": b["date_added"],
                "date_read": b["date_read"],
                "year": year,
                "month": month,
                "weekday": d_read.strftime("%A"),
                "days_since_added": days_since_added,
                "added_same_year": bool(b["date_added"] and b["date_added"].startswith(f"{year}-")),
                "language": b["language"],
                "publisher": b["publisher"],
                "original_publish_year": b["original_publish_year"],
                "pages": b["pages"],
                "format": b["format"],
                "medium": medium,
                "broad_medium": broad_medium,
                "shelves": b["shelves"],
                "countries": countries,
                "countries_raw": countries_raw,
                "cover": cover_rel,
                "thumb": thumb_rel,
            }
        )

    # Authors who appear in at least one read book
    authors: list[dict[str, Any]] = []
    for an in sorted(read_author_names):
        am = raw_authors.get(an, {})
        aslug = slugify(an)
        portrait_rel = ""
        portrait_thumb_rel = ""
        if am.get("cover_src"):
            optimize_portrait(am["cover_src"], assets_authors / f"{aslug}.webp", size=160, quality=78)
            optimize_portrait(am["cover_src"], assets_thumbs_authors / f"{aslug}.webp", size=76, quality=74)
            portrait_rel = f"assets/authors/{aslug}.webp"
            portrait_thumb_rel = f"assets/thumbs/authors/{aslug}.webp"

        abooks = [bk for bk in books if an in bk["authors"]]
        first_year = min(bk["year"] for bk in abooks) if abooks else None
        all_years = sorted({bk["year"] for bk in abooks} | {int(rd[:4]) for bk in abooks for rd in bk["reread_dates"]})
        total_reads = sum(bk["read_count"] for bk in abooks)
        authors.append(
            {
                "name": an,
                "slug": aslug,
                "country": am.get("country") if am.get("country") != "Unknown" else "",
                "country_raw": am.get("country_raw") or "",
                "birth_year": am.get("birth_year"),
                "death_year": am.get("death_year"),
                "sex": am.get("sex") or "",
                "bio": am.get("bio") or "",
                "bio_short": am.get("bio_short") or "",
                "first_read_year": first_year,
                "years_read": all_years,
                "all_time_count": len(abooks),
                "all_time_reads": total_reads,
                "all_time_pages": sum(bk["pages"] for bk in abooks),
                "portrait": portrait_rel,
                "portrait_thumb": portrait_thumb_rel,
            }
        )
    authors.sort(key=lambda a: (-a["all_time_count"], -a["all_time_pages"], a["name"]))

    # Currently reading
    currently_reading: list[dict[str, Any]] = []
    for b in sorted([x for x in raw_books if x["status"] == "currently-reading"], key=lambda x: x["date_added"], reverse=True):
        slug = f"cr-{slugify(b['short_title'])}"
        cover_rel = ""
        thumb_rel = ""
        cover_dst = assets_covers / f"{slug}.webp"
        if b["cover_src"]:
            optimize_cover(b["cover_src"], cover_dst, max_w=280, max_h=420, quality=78)
            optimize_cover(b["cover_src"], assets_thumbs_covers / f"{slug}.webp", max_w=110, max_h=165, quality=74)
            cover_rel = f"assets/covers/{slug}.webp"
            thumb_rel = f"assets/thumbs/covers/{slug}.webp"
        currently_reading.append(
            {
                "title": b["title"],
                "short_title": b["short_title"],
                "authors": b["authors"],
                "date_added": b["date_added"],
                "pages": b["pages"],
                "language": b["language"],
                "format": b["format"],
                "cover": cover_rel,
                "thumb": thumb_rel,
            }
        )

    years_available = sorted(
        {b["year"] for b in books} | {int(rd[:4]) for b in books for rd in b["reread_dates"]},
        reverse=True,
    )
    total_reads_count = sum(b["read_count"] for b in books)
    reread_books_count = sum(1 for b in books if b["read_count"] > 1)

    # Country coordinate lookup restricted to countries present in read books
    used_countries = {c for b in books for c in b["countries"]}
    countries_geo = {c: COUNTRY_COORDS[c] for c in sorted(used_countries) if c in COUNTRY_COORDS}
    missing_geo = sorted(used_countries - set(countries_geo.keys()))

    payload = {
        "meta": {
            "generated_on": date.today().isoformat(),
            "as_of": max([b["date_read"] for b in books] + [rd for b in books for rd in b["reread_dates"]]) if books else "",
            "vault_total_books": len(raw_books),
            "vault_total_authors": len(raw_authors),
            "read_books_count": len(books),
            "total_reads_count": total_reads_count,
            "reread_books_count": reread_books_count,
            "to_read_count": sum(1 for b in raw_books if b["status"] == "to-read"),
            "currently_reading_count": len(currently_reading),
            "years": years_available,
            "missing_geo_countries": missing_geo,
        },
        "countries_geo": countries_geo,
        "books": books,
        "authors": authors,
        "currently_reading": currently_reading,
    }

    data_out = out_root / "wrapped_all_time.json"
    data_out.parent.mkdir(parents=True, exist_ok=True)
    data_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    cov_mb = sum(p.stat().st_size for p in assets_covers.glob("*.webp")) / (1024 * 1024)
    auth_mb = sum(p.stat().st_size for p in assets_authors.glob("*.webp")) / (1024 * 1024)
    thumb_mb = sum(p.stat().st_size for p in (out_root / "assets" / "thumbs").rglob("*.webp")) / (1024 * 1024)
    print(f"Wrote {data_out}")
    print(
        f"Extracted {len(books)} read books across {len(years_available)} years ({years_available[-1]}–{years_available[0]}) | "
        f"{len(authors)} read authors | {len(countries_geo)} countries"
    )
    print(
        f"Covers: {sum(1 for b in books if b['cover'])}/{len(books)} ({cov_mb:.2f} MB) | "
        f"Portraits: {sum(1 for a in authors if a['portrait'])}/{len(authors)} ({auth_mb:.2f} MB) | "
        f"Thumbs: {thumb_mb:.2f} MB | Missing geo: {missing_geo}"
    )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract all-time Obsidian library reading data.")
    parser.add_argument("--vault", required=True, type=Path, help="Path to Obsidian vault root (read-only).")
    parser.add_argument("--out", required=True, type=Path, help="External output directory for derived JSON & assets.")
    args = parser.parse_args()
    extract_library(args.vault.resolve(), args.out.resolve())


if __name__ == "__main__":
    main()
