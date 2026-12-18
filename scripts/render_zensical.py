import re
from pathlib import Path

HEADER = """\
# ==============================================================================
# WARNING: AUTO-GENERATED FILE
# This file is synced from template/zensical.toml.jinja via `uv run poe sync`.
# DO NOT MODIFY THIS FILE DIRECTLY!
# Any changes made here will be overwritten. Make your changes in the template.
# ==============================================================================

"""

# PyMaxQ's own site keeps the AI Sweden identity that the template parametrizes/omits.
REPLACEMENTS = {
    r'^site_name = ".*?"$': 'site_name = "PyMaxQ"',
    r'^site_author = ".*?"$': 'site_author = "AI Sweden"',
    r'^site_description = ".*?"$': 'site_description = "A Copier template for max-quality Python projects."',
    r'^site_url = ".*?"$': 'site_url = "https://aidotse.github.io/pymaxq/"',
    r'^repo_url = ".*?"$': 'repo_url = "https://github.com/aidotse/pymaxq"',
    r'^copyright = ".*?"$': 'copyright = "Copyright © 2026 AI Sweden"',
    # The root site dogfoods the template's theme + mkdocstrings overrides in place (no copies to drift).
    r'^custom_dir = "overrides/': 'custom_dir = "template/overrides/',
    r'^custom_templates = "overrides/': 'custom_templates = "template/overrides/',
    # AI Sweden logo + favicon (docs/assets/) in place of the template's placeholder mark (whole line, so the
    # template's "replace with your own mark" comment doesn't carry over).
    r'^(logo|favicon) = "assets/logo\.svg".*$': r'\1 = "assets/dark_blue.svg"',
    # Root-only CSS (docs/assets/pymaxq.css) layered after the shipped stylesheet.
    r'^extra_css = \["stylesheets/site\.css"\]': 'extra_css = ["stylesheets/site.css", "assets/pymaxq.css"]',
}

# PyMaxQ's navigation, spliced in over the template's. With `navigation.tabs`, each top-level entry is a tab
# and its children fill the left pane, so pages are grouped into a few tabs rather than listed flat.
# NB: "Generated project guide" surfaces the shipped docs/user-guide.md on PyMaxQ's own site (labelled so it's
# clear it documents a *generated project*, not the template) -- it's the single, self-contained source for
# end-user setup, so getting-started.md links to it instead of duplicating the per-platform steps.
PYMAXQ_NAV = """nav = [
  { "Guide" = [
    { "Home" = "index.md" },
    { "Getting started" = "getting-started.md" },
    { "Generated project guide" = "user-guide.md" },
    { "Design & philosophy" = "design.md" },
    { "FAQ" = "faq.md" },
    { "License" = "license.md" },
  ] },
  { "Contributing" = [
    { "Developing the template" = "developing.md" },
    { "Contributing" = "process.md" },
  ] },
  { "Tooling" = [
    { "CI" = "ci.md" },
    { "Coding agents" = "coding-agents.md" },
    { "Copier" = "copier.md" },
    { "Deptry" = "deptry.md" },
    { "Hydra" = "hydra.md" },
    { "Linting" = "linting.md" },
    { "Poe" = "poe.md" },
    { "Pre-commit" = "precommit.md" },
    { "pyproject.toml" = "pyproject.md" },
    { "Renovate" = "renovate.md" },
    { "Security" = "security.md" },
    { "Testing" = "testing.md" },
    { "uv" = "uv.md" },
    { "Versioning" = "versioning.md" },
    { "Zensical" = "zensical.md" },
  ] },
  { "Tests" = "exported/pytest.html" },
]
"""

# Re-add the AI Sweden social links for PyMaxQ's own site (the template omits them so generated
# projects don't inherit AI Sweden's socials). Array-of-tables extends the template's [project.extra].
SOCIAL = """
[[project.extra.social]]
icon = "simple/github"
link = "https://github.com/aidotse"

[[project.extra.social]]
icon = "fontawesome/brands/linkedin"
link = "https://www.linkedin.com/company/aisweden"

[[project.extra.social]]
icon = "fontawesome/solid/newspaper"
link = "https://www.ai.se/en/newsletter"

[[project.extra.social]]
icon = "simple/youtube"
link = "https://www.youtube.com/channel/UC9tI59qEGKS_v1PMfWyGY1Q"

[[project.extra.social]]
icon = "simple/spotify"
link = "https://open.spotify.com/show/7z6xGzWQosx3346tpscfQc"
"""

# A TOML table header line, e.g. `[project.plugins.api-autonav]` or `[[project.theme.palette]]`.
_TABLE = r"^\[\[?[A-Za-z0-9_.-]+\]\]?$"


def render_zensical(template_text: str) -> str:
    """Splice PyMaxQ's own site config into the template zensical.toml.

    Pure transform (string in, string out) so it can be unit-tested without touching the
    filesystem; :func:`main` supplies the read/write. Substitutes PyMaxQ's metadata and theme
    paths, replaces the template's ``nav = [...]`` array (the splice relies on the array's closing
    ``]`` sitting alone at column 0), drops the api-autonav table (the template repo has no package
    to document), appends the AI Sweden social links, and normalizes to exactly one trailing
    newline so re-running sync doesn't drift against the committed file.
    """
    content = template_text

    # 1. Replace Jinja template variables / paths with PyMaxQ's values.
    for pattern, replacement in REPLACEMENTS.items():
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE)

    # 2. Splice out the template's nav array and inject PyMaxQ's.
    content = re.sub(r"^nav = \[\n.*?^\]\n", PYMAXQ_NAV, content, flags=re.MULTILINE | re.DOTALL)

    # 3. Drop the api-autonav table: from its header up to (not including) the next table header.
    content = re.sub(
        rf"^\[project\.plugins\.api-autonav\]\n.*?(?={_TABLE})",
        "",
        content,
        flags=re.MULTILINE | re.DOTALL,
    )

    # 4. Re-add the AI Sweden social links.
    content = content.rstrip("\n") + "\n" + SOCIAL

    # 5. Prefix the auto-generated warning and normalize to one trailing newline.
    return (HEADER + content).rstrip("\n") + "\n"


def main() -> None:
    """Read the template zensical.toml, render PyMaxQ's site config, and write it to the root."""
    template_text = Path("template/zensical.toml.jinja").read_text()
    Path("zensical.toml").write_text(render_zensical(template_text))
    print("Successfully rendered zensical.toml from template/zensical.toml.jinja!")


if __name__ == "__main__":
    main()
