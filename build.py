"""
Unified one-command CLI builder for Sapientia Reading Wrapped.

Reads an Obsidian library strictly read-only, writes derived JSON + optimized
cover/portrait thumbnails + standalone offline HTML (index.html) and T3 inline
HTML (inline_preview.html) into an external output directory.

Example:
  python build.py --vault C:\\Users\\eduar\\Desktop\\sapientia --out ..\\..\\data\\site
"""

from __future__ import annotations

import argparse
from pathlib import Path

from build_app import render_standalone_html
from build_inline import render_inline_html
from extract_data import extract_library


def main() -> None:
    parser = argparse.ArgumentParser(description="Build multi-year & all-time Reading Wrapped from an Obsidian library.")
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
    args = parser.parse_args()

    vault_root = args.vault.resolve()
    out_root = args.out.resolve()

    print("1/3 Extracting all-time reading archive & optimizing covers/portraits...")
    data = extract_library(vault_root, out_root, library_rel=args.library_rel)

    print("2/3 Building standalone multi-year 3-theme app (index.html)...")
    standalone_html = render_standalone_html(data, out_root)
    standalone_path = out_root / "index.html"
    standalone_path.write_text(standalone_html, encoding="utf-8")
    print(f"Wrote {standalone_path} ({standalone_path.stat().st_size / 1024:.1f} KB)")

    print("3/3 Building T3 inline multi-year 3-theme preview (inline_preview.html)...")
    inline_html = render_inline_html(data, out_root)
    inline_path = out_root / "inline_preview.html"
    inline_path.write_text(inline_html, encoding="utf-8")
    print(f"Wrote {inline_path} ({inline_path.stat().st_size / 1024:.1f} KB)")

    print("Done.")


if __name__ == "__main__":
    main()
