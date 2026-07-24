#!/usr/bin/env python3
"""
Tiny static site builder using Jinja2.

Folder layout:
  pages/        one .html file per ROUTE (can be nested in folders)
  templates/    base.html + partials/*.html — shared layout, NOT routes
  static/       css, js, images — copied into dist/static as-is
  public/       favicon, robots.txt, etc. — copied into dist/public as-is
  dist/         generated output (deleted and rebuilt every run)

Routing rule:
  pages/index.html        -> dist/index.html
  pages/about.html        -> dist/about/index.html
  pages/settings.html     -> dist/settings/index.html
  pages/blog/index.html   -> dist/blog/index.html
  pages/blog/post-1.html  -> dist/blog/post-1/index.html

Special error pages:
  pages/400.html           -> dist/400.html
  pages/500.html           -> dist/500.html

Usage:
  python build.py              build once
  python build.py --serve      build, then serve dist/ at http://localhost:8000
  python build.py --watch      build, then rebuild automatically on file changes
"""

import shutil
import sys
import time
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape


ROOT = Path(__file__).parent.resolve()
PAGES_DIR = ROOT / "pages"
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
PUBLIC_DIR = ROOT / "public"
DIST_DIR = ROOT / "dist"


# Anything you want available in every template as `{{ site.xxx }}`
SITE = {
    "name": "My Site",
    "base_url": "/lagacie",  # e.g. "/my-repo" for GitHub Pages project sites
}


# Pages that should be output directly as .html files
# instead of being converted to /page/index.html
DIRECT_HTML_PAGES = {
    "404.html",
    "500.html",
}


def build():
    env = Environment(
        # pages/ AND templates/ are both loaders, so pages can:
        # {% extends "base.html" %}
        # and base.html can:
        # {% include "partials/header.html" %}
        loader=FileSystemLoader(
            [
                str(PAGES_DIR),
                str(TEMPLATES_DIR),
            ]
        ),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    env.globals["site"] = SITE

    # Clean and recreate dist/
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)

    DIST_DIR.mkdir(parents=True)

    pages = sorted(PAGES_DIR.rglob("*.html"))

    if not pages:
        print("No pages found in pages/.")
        return

    print(f"Building {len(pages)} page(s):")

    for page_path in pages:
        rel = page_path.relative_to(PAGES_DIR)

        # Jinja expects forward slashes
        template_name = str(rel).replace("\\", "/")

        template = env.get_template(template_name)

        html = template.render(
            current_page=template_name
        )

        # ---------------------------------------------------------
        # Routing
        # ---------------------------------------------------------

        # Special pages:
        # pages/400.html -> dist/400.html
        # pages/500.html -> dist/500.html
        if template_name in DIRECT_HTML_PAGES:
            out_path = DIST_DIR / rel

        # index.html stays at the current directory level:
        # pages/index.html -> dist/index.html
        # pages/blog/index.html -> dist/blog/index.html
        elif rel.stem == "index":
            out_path = DIST_DIR / rel.parent / "index.html"

        # Normal pages:
        # pages/about.html -> dist/about/index.html
        # pages/settings.html -> dist/settings/index.html
        # pages/blog/post-1.html -> dist/blog/post-1/index.html
        else:
            out_path = (
                DIST_DIR
                / rel.parent
                / rel.stem
                / "index.html"
            )

        out_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        out_path.write_text(
            html,
            encoding="utf-8",
        )

        print(
            f"  pages/{template_name}"
            f"  ->  dist/{out_path.relative_to(DIST_DIR)}"
        )

    # Copy static files
    if STATIC_DIR.exists():
        shutil.copytree(
            STATIC_DIR,
            DIST_DIR / "static",
            dirs_exist_ok=True,
        )

        print("  static/  ->  dist/static/")

    # Copy public files
    if PUBLIC_DIR.exists():
        shutil.copytree(
            PUBLIC_DIR,
            DIST_DIR / "public",
            dirs_exist_ok=True,
        )

        print("  public/  ->  dist/public/")

    print(f"\nDone. Output in {DIST_DIR}/")


def serve():
    import functools
    import http.server
    import socketserver

    PORT = 8000

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(DIST_DIR),
    )

    with socketserver.TCPServer(
        ("", PORT),
        handler,
    ) as httpd:
        print(
            f"\nServing dist/ at "
            f"http://localhost:{PORT} "
            f"(Ctrl+C to stop)"
        )

        httpd.serve_forever()


def watch():
    print(
        "Watching pages/, templates/, static/, public/"
        " for changes... (Ctrl+C to stop)\n"
    )

    watched_dirs = [
        PAGES_DIR,
        TEMPLATES_DIR,
        STATIC_DIR,
        PUBLIC_DIR,
    ]

    def snapshot():
        mtimes = {}

        for directory in watched_dirs:
            if directory.exists():
                for file in directory.rglob("*"):
                    if file.is_file():
                        mtimes[file] = file.stat().st_mtime

        return mtimes

    last = snapshot()

    while True:
        time.sleep(0.75)

        current = snapshot()

        if current != last:
            print("Change detected, rebuilding...")

            try:
                build()

            except Exception as e:
                print(f"Build error: {e}")

            last = current


if __name__ == "__main__":
    build()

    if "--serve" in sys.argv:
        serve()

    elif "--watch" in sys.argv:
        watch()