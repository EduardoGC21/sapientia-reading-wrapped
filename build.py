"""
Unified one-command CLI builder for Sapientia Reading Wrapped (Babel edition).

Reads an Obsidian library strictly read-only, writes derived JSON + optimized
cover/portrait thumbnails + ambient Piranesi background etchings + standalone
offline HTML (index.html) and T3 inline HTML (inline_preview.html) into an
external output directory.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from PIL import Image

from build_app import render_standalone_html
from build_inline import render_inline_html
from extract_data import extract_library

REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_PLATES_DIR = REPO_ROOT / "static" / "babel-plates"

PLATE_SPEC = [
    ("chasm", "plate-1-chasm.webp", "plate-1-chasm.jpg", (1247, 671)),
    ("stair_mirror", "plate-2-stair-mirror.webp", "plate-2-stair-mirror.jpg", (647, 920)),
    ("horizon", "plate-3-horizon.webp", "plate-3-horizon.jpg", (1247, 671)),
    ("observatory", "plate-4-observatory.webp", "plate-4-observatory.jpg", (1344, 756)),
    ("bridges", "plate-5-bridges.webp", "plate-5-bridges.jpg", (1344, 756)),
    ("atrium", "plate-6-atrium.webp", "plate-6-atrium.jpg", (1344, 756)),
]


def prepare_babel_plates(plates_src: Path, out_root: Path) -> dict[str, dict[str, str]]:
    """Copy full-res borderless WebP plates and emit crisp native-res JPEG inline copies into <out>/assets/plates/."""
    dst_plates = out_root / "assets" / "plates"
    dst_inline = dst_plates / "inline"
    dst_plates.mkdir(parents=True, exist_ok=True)
    dst_inline.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, dict[str, str]] = {}
    for key, webp_name, jpg_name, inline_max in PLATE_SPEC:
        src = plates_src / webp_name
        if not src.exists():
            continue
        dst_webp = dst_plates / webp_name
        if not dst_webp.exists() or dst_webp.stat().st_mtime < src.stat().st_mtime:
            with Image.open(src) as im:
                im.convert("RGB").save(dst_webp, format="WEBP", quality=82, method=5)
        dst_jpg = dst_inline / jpg_name
        if not dst_jpg.exists() or dst_jpg.stat().st_mtime < src.stat().st_mtime:
            with Image.open(src) as im:
                im = im.convert("RGB")
                im.thumbnail(inline_max, Image.Resampling.LANCZOS)
                im.save(dst_jpg, format="JPEG", quality=84, optimize=True, progressive=True)
        manifest[key] = {
            "full": f"assets/plates/{webp_name}",
            "inline": f"assets/plates/inline/{jpg_name}",
        }
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Babel multi-year & all-time Reading Wrapped from an Obsidian library.")
    parser.add_argument("--vault", required=True, type=Path, help="Path to Obsidian vault root (read-only).")
    parser.add_argument(
        "--out",
        default=Path("../data/site"),
        type=Path,
        help="External output directory for JSON, optimized assets, and HTML (default: ../data/site).",
    )
    parser.add_argument(
        "--library-rel",
        default="Arte/Libros/Library",
        help="Vault-relative path to Library folder containing Authors/ and Attachments/.",
    )
    parser.add_argument(
        "--plates",
        default=DEFAULT_PLATES_DIR,
        type=Path,
        help="Directory containing Babel Piranesi WebP plates (default: static/babel-plates).",
    )
    args = parser.parse_args()

    vault_root = args.vault.resolve()
    out_root = args.out.resolve()

    print("1/4 Extracting all-time reading archive & optimizing covers/portraits...")
    data = extract_library(vault_root, out_root, library_rel=args.library_rel)

    print("2/4 Preparing ambient Babel Piranesi etchings...")
    plates_manifest = prepare_babel_plates(args.plates.resolve(), out_root)
    data = {**data, "babel_plates": plates_manifest}
    (out_root / "wrapped_all_time.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Prepared {len(plates_manifest)} Babel plates under {out_root / 'assets' / 'plates'}")

    print("3/4 Building standalone Babel Reading Archive (index.html)...")
    standalone_html = render_standalone_html(data, out_root)
    standalone_path = out_root / "index.html"
    standalone_path.write_text(standalone_html, encoding="utf-8")
    (out_root / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {standalone_path} ({standalone_path.stat().st_size / 1024:.1f} KB)")

    print("4/4 Building T3 inline explorer (inline_preview.html)...")
    inline_html = render_inline_html(data, out_root)
    inline_path = out_root / "inline_preview.html"
    inline_path.write_text(inline_html, encoding="utf-8")
    print(f"Wrote {inline_path} ({inline_path.stat().st_size / 1024:.1f} KB)")

    print("Done.")


if __name__ == "__main__":
    main()
