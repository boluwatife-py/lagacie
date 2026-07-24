# Static Site Builder

A tiny Jinja2-based static site generator. Write pages once against a shared
`base.html` (header, footer, `<head>`, meta tags), run one script, get plain
HTML files with clean folder-style URLs.

## Setup

```bash
pip install -r requirements.txt
```

## Build

```bash
python build.py
```

## Build + preview locally

```bash
python build.py --serve
# open http://localhost:8000
```

## Build + auto-rebuild on save

```bash
python build.py --watch
```

## How routing works

Everything in `pages/` becomes a route:

| Source file                  | Output file                     | URL             |
|-------------------------------|----------------------------------|-----------------|
| `pages/index.html`            | `dist/index.html`                | `/`             |
| `pages/about.html`            | `dist/about/index.html`          | `/about/`       |
| `pages/settings.html`         | `dist/settings/index.html`       | `/settings/`    |
| `pages/blog/index.html`       | `dist/blog/index.html`           | `/blog/`        |
| `pages/blog/post-1.html`      | `dist/blog/post-1/index.html`    | `/blog/post-1/` |

Nest folders inside `pages/` as deep as you like — the router follows.

## Adding a new page

1. Create `pages/whatever.html`.
2. Start it with:
   ```html
   {% extends "base.html" %}

   {% block title %}Whatever — {{ site.name }}{% endblock %}
   {% block meta_description %}...{% endblock %}

   {% block content %}
     <h1>Whatever</h1>
   {% endblock %}
   ```
3. Add a nav link in `templates/partials/header.html` if you want it in the menu.
4. Run `python build.py`.

## Shared layout

- `templates/base.html` — the one place with `<head>`, meta tags, `<script>` tags, etc.
- `templates/partials/header.html` / `footer.html` — included by `base.html`, shared by every page automatically.
- Every page only needs to fill in the blocks it cares about (`title`, `meta_description`, `content`, plus optional `extra_head` / `extra_scripts` / `og_title` / `og_description`).

## Site-wide variables

Edit the `SITE` dict at the top of `build.py`:

```python
SITE = {
    "name": "My Site",
    "base_url": "",   # e.g. "/my-repo" if deployed under a subpath (GitHub Pages project sites)
}
```

Available in any template as `{{ site.name }}`, `{{ site.base_url }}`.

## Static assets

Anything in `static/` (CSS, JS, images) is copied as-is into `dist/static/` on every build.

## Turning this into a package later

If it's worth it down the line, the natural next steps are:
- Move `build.py`'s logic into a `sitebuilder/` package with a `pyproject.toml`.
- Add a `sitebuilder new <project>` CLI command to scaffold this same folder structure.
- Add optional Markdown support for blog-style pages (via `markdown` or `mistune`), so posts can be `.md` with YAML front matter instead of full Jinja templates.

None of that is required to use it as-is — this works today as a plain script.
