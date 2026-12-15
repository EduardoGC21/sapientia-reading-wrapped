"""
Deploy a built Reading Wrapped static site directory (<site>/index.html + assets/)
to the orphan `gh-pages` branch of this same GitHub repository without polluting
`main` with personal generated assets.

Only publishes index.html, .nojekyll, and assets/ (excludes wrapped_all_time.json
and inline_preview.html from the public Pages tree).

Example:
  python deploy_pages.py --site ..\\data\\site
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> str:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True)
    return res.stdout.strip()


def deploy_to_gh_pages(repo_dir: Path, site_dir: Path, branch: str = "gh-pages", remote: str = "origin") -> None:
    index_html = site_dir / "index.html"
    assets_dir = site_dir / "assets"
    if not index_html.exists() or not assets_dir.exists():
        raise FileNotFoundError(f"Expected built site with index.html and assets/ in {site_dir}")

    remote_url = run(["git", "remote", "get-url", remote], cwd=repo_dir)
    head_short = run(["git", "rev-parse", "--short", "HEAD"], cwd=repo_dir)

    with tempfile.TemporaryDirectory(prefix="gh-pages-deploy-") as tmp:
        stage = Path(tmp) / "site"
        stage.mkdir(parents=True)

        shutil.copy2(index_html, stage / "index.html")
        (stage / ".nojekyll").write_text("", encoding="utf-8")

        # Copy public web assets (skip inline-only files & file://-only poster base64 bundle)
        dst_assets = stage / "assets"
        dst_assets.mkdir(parents=True, exist_ok=True)
        for js_name in ("author_bios.js",):
            js_src = assets_dir / js_name
            if js_src.exists():
                shutil.copy2(js_src, dst_assets / js_name)
        for sub in ("covers", "authors", "thumbs", "plates"):
            src_sub = assets_dir / sub
            if src_sub.exists():
                shutil.copytree(
                    src_sub,
                    dst_assets / sub,
                    ignore=shutil.ignore_patterns("inline") if sub == "plates" else None,
                )

        run(["git", "init", "-b", branch], cwd=stage)
        run(["git", "add", "."], cwd=stage)
        run(["git", "commit", "-m", f"deploy: publish Reading Wrapped site from {head_short}"], cwd=stage)
        run(["git", "remote", "add", remote, remote_url], cwd=stage)
        run(["git", "push", "--force", remote, f"{branch}:{branch}"], cwd=stage)
        print(f"Published {site_dir} -> {remote_url} ({branch})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish built static site to gh-pages branch.")
    parser.add_argument("--site", required=True, type=Path, help="Built site directory containing index.html and assets/.")
    parser.add_argument("--repo", default=Path(__file__).resolve().parent, type=Path, help="Git repository checkout path.")
    parser.add_argument("--branch", default="gh-pages", help="Target Pages branch (default: gh-pages).")
    args = parser.parse_args()
    deploy_to_gh_pages(args.repo.resolve(), args.site.resolve(), branch=args.branch)


if __name__ == "__main__":
    main()
