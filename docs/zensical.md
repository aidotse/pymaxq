# Documentation

This template ships a documentation site built with [Zensical](https://zensical.org), the successor to Material for
MkDocs from the same team (Material for MkDocs reaches end of life in May 2027). It is configured in `zensical.toml`.
You write pages as Markdown under `docs/`, and `zensical build` renders them into a static site in well under a second.
Navigation is defined under the `nav` key in `zensical.toml`: top-level entries become tabs, and the pages under each
tab fill the left-hand pane, so when you add a page, add it there too. Preview locally with live reload:

```bash
uv run zensical serve
```

## Look and feel

The theme is Zensical's `modern` variant, restyled in a single stylesheet, `docs/stylesheets/site.css`. Every colour and
font is a CSS custom property in one token block at the top of that file, so re-branding a project means editing only
that block, plus replacing the placeholder `docs/assets/logo.svg` (used as both header logo and favicon). Fonts
(Instrument Sans and Commit Mono, both OFL) are self-hosted from `docs/fonts/`, and the site adds no JavaScript of its
own: MathJax loads only on pages that contain math, and Mermaid only on pages with a diagram. Small Jinja overrides live
in `overrides/theme/` (font preload, home page, math) and `overrides/mkdocstrings/` (parameter tables).

## API reference from docstrings (mkdocstrings)

In addition to hand-written pages, [mkdocstrings](https://mkdocstrings.github.io/) generates API documentation directly
from your source code's Google-style docstrings. Zensical's `api-autonav` plugin gives every module of your package its
own page under the *API reference* tab, with no per-module setup. To embed a single object on any other page, use a
one-line directive:

```markdown
::: your_package.your_module.YourClass
```

so your reference docs stay in sync with the code for free — as long as you keep writing docstrings, which
[ruff](https://docs.astral.sh/ruff/) helps enforce.

## Building and deploying

Build the site locally with:

```bash
uv run poe docs            # add --strict to fail on warnings such as broken links
```

(run `uv run poe test` first, since the site embeds the coverage and test-result artifacts under `exported/`).

The site is **single-version**: each release rebuilds and *replaces* the published site — there is no per-version
archive to navigate. Deployment is automated as part of a release: when a new version is tagged on the default branch,
the docs are rebuilt and published. See [CI/CD](ci.md) for the pipeline details. Both hosting platforms are supported
out of the box:

- **On GitHub**, the release workflow builds the site and deploys it with the official GitHub Pages Actions
    (`actions/upload-pages-artifact` + `actions/deploy-pages`) straight from the workflow run — there is **no `gh-pages`
    branch** to manage. Set **Settings → Pages → Source** to **GitHub Actions** (see
    [Getting Started](getting-started.md)).
- **On GitLab**, the pipeline deploys the built site to GitLab Pages via the reserved `pages` job, which serves the
    generated `public/` directory.

Your documentation is then served from your project's Pages URL (linked from the badges in your `README`, and shown in
your repository's Pages settings).
