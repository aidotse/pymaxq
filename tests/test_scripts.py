"""Unit tests for the root-only template->root sync scripts (scripts/render_*.py) and the
release-state decision in scripts/bump.py.

CI's `enforce-sync` job already guarantees *no drift* (committed root files == what the
scripts regenerate). It cannot catch a *wrong* transform: bad logic regenerates a
wrong-but-stable file and stays green. These tests pin the transform behavior itself,
feeding the real committed template files through the pure render functions."""

import tomllib
from pathlib import Path
from typing import Any

import pytest

from scripts.bump import release_decision, resolve_push_refspec
from scripts.render_gitignore import render_gitignore
from scripts.render_precommit import render_precommit
from scripts.render_zensical import render_zensical

TEMPLATE = Path("template")


def _one_trailing_newline(text: str) -> bool:
    """The committed files end in exactly one newline (pre-commit's end-of-file-fixer)."""
    return text.endswith("\n") and not text.endswith("\n\n")


# --- render_precommit -------------------------------------------------------


def test_render_precommit_renders_github_variant() -> None:
    """The root config is the 'github' render, so GitHub-specific hooks appear and the
    GitLab-only ones do not — this is what `enforce-sync` cannot verify on its own."""
    out = render_precommit((TEMPLATE / ".pre-commit-config.yaml.jinja").read_text())

    assert "check-github-workflows" in out
    assert "check-gitlab-ci" not in out


def test_render_precommit_adds_root_scaffolding() -> None:
    """The root-only exclusion and warning header must be present, with no leftover Jinja."""
    out = render_precommit((TEMPLATE / ".pre-commit-config.yaml.jinja").read_text())

    assert "exclude: '^template/'" in out
    assert "WARNING: AUTO-GENERATED FILE" in out
    assert "{{" not in out and "{%" not in out
    assert _one_trailing_newline(out)


# --- render_zensical --------------------------------------------------------


def _render_root_config() -> dict[str, Any]:
    """Render the real template config and parse it: proves the output is valid TOML."""
    return tomllib.loads(render_zensical((TEMPLATE / "zensical.toml.jinja").read_text()))


def test_render_zensical_substitutes_pymaxq_identity() -> None:
    """PyMaxQ's own site keeps the AI Sweden identity that the template parametrizes/omits —
    the inverse of the generated-project test_docs_not_branded_with_template_owner."""
    text = render_zensical((TEMPLATE / "zensical.toml.jinja").read_text())
    project = tomllib.loads(text)["project"]

    assert project["site_name"] == "PyMaxQ"
    assert project["site_author"] == "AI Sweden"
    assert project["repo_url"] == "https://github.com/aidotse/pymaxq"
    # AI Sweden logo/favicon replace the template's placeholder, plus a root-only stylesheet.
    assert project["theme"]["logo"] == project["theme"]["favicon"] == "assets/dark_blue.svg"
    assert project["extra_css"] == ["stylesheets/site.css", "assets/pymaxq.css"]
    # The AI Sweden social links are re-added (the template omits them).
    links = [s["link"] for s in project["extra"]["social"]]
    assert "https://www.linkedin.com/company/aisweden" in links
    assert "{{" not in text and "{%" not in text
    assert "WARNING: AUTO-GENERATED FILE" in text
    assert _one_trailing_newline(text)


def test_render_zensical_dogfoods_template_overrides() -> None:
    """The root site uses the template's theme + mkdocstrings overrides in place, and drops
    api-autonav (the template repo has no package of its own to document)."""
    project = _render_root_config()["project"]

    assert project["theme"]["custom_dir"] == "template/overrides/theme"
    assert project["plugins"]["mkdocstrings"]["custom_templates"] == "template/overrides/mkdocstrings"
    assert "api-autonav" not in project["plugins"]
    # The tables after the removed one survive intact.
    assert project["extra"]["generator"] is False
    assert project["markdown_extensions"]["toc"]["permalink"] is True


def test_render_zensical_nav_splice_actually_happens() -> None:
    """Regression guard for the `^nav = [ ... ^]` splice, which silently no-ops if the template's
    nav array stops closing with a column-0 `]`. Assert PyMaxQ's nav replaced the template's."""
    pages: dict[str, str] = {}
    for tab in _render_root_config()["project"]["nav"]:
        for label, value in tab.items():
            if isinstance(value, str):  # a tab that is itself a page, e.g. "Tests"
                pages[label] = value
            else:  # a tab grouping pages: [{title: target}, ...]
                for entry in value:
                    pages.update(entry)

    # PyMaxQ-only nav entries are present...
    assert pages["Design & philosophy"] == "design.md"
    assert pages["Developing the template"] == "developing.md"
    # ...and the template's placeholder nav entries were spliced out.
    assert "reference.md" not in pages.values()
    assert "exported/coverage/index.html" not in pages.values()
    # user-guide.md is intentionally re-surfaced under PyMaxQ's own label (documents a generated
    # project; getting-started.md links here instead of duplicating the exhaustive setup steps).
    assert pages["Generated project guide"] == "user-guide.md"


def test_render_zensical_nav_splice_noop_is_detectable() -> None:
    """Document the failure mode directly: if the nav array's closing `]` is indented, the splice
    cannot match, so PyMaxQ's nav is NOT injected. This is the scenario the regression test above
    protects the real template against."""
    indented_close = 'site_name = "x"\nnav = [\n  { "Home" = "index.md" },\n  ]\n'
    out = render_zensical(indented_close)

    assert "design.md" not in out  # splice did not fire
    assert 'site_name = "PyMaxQ"' in out  # non-nav substitutions still work


# --- render_gitignore -------------------------------------------------------


def test_render_gitignore_layers_pymaxq_exclusions() -> None:
    """The root .gitignore is the shipped template one plus PyMaxQ's dev-only exclusions."""
    base = (TEMPLATE / ".gitignore").read_text()
    out = render_gitignore(base)

    assert ".dogfood-site/" in out  # PyMaxQ-only exclusion
    assert "CLAUDE.local.md" in out  # agent-local state is ignored at the root only...
    assert "CLAUDE.local.md" not in base  # ...never in the agent-neutral template
    assert "WARNING: AUTO-GENERATED FILE" in out
    # A representative line from the shipped base is preserved.
    assert "__pycache__/" in out
    assert "__pycache__/" in base  # sanity: the marker really comes from the template
    assert _one_trailing_newline(out)


# --- bump.release_decision --------------------------------------------------


@pytest.mark.parametrize(
    ("rc", "expected"),
    [
        (0, "bump"),
        (3, "skip"),  # cz NoneIncrementExit
        (21, "skip"),  # cz NoCommitsFoundError
        (1, "fail"),
        (2, "fail"),
        (127, "fail"),
    ],
)
def test_release_decision(rc: int, expected: str) -> None:
    """The cz-exit-code contract: 0 bumps, the no-eligible-commits codes skip cleanly, and
    every other code is a hard failure that must abort the release pipeline."""
    assert release_decision(rc) == expected


# --- bump.resolve_push_refspec ----------------------------------------------


@pytest.mark.parametrize(
    ("env", "expected"),
    [
        # GitLab: detached HEAD -> CI_COMMIT_BRANCH gives the branch (the bug this fixes).
        ({"CI_COMMIT_BRANCH": "main", "CI_DEFAULT_BRANCH": "main"}, "HEAD:refs/heads/main"),
        # GitLab where only the default branch is exposed.
        ({"CI_DEFAULT_BRANCH": "trunk"}, "HEAD:refs/heads/trunk"),
        # GitHub: the workflow exports BRANCH, which takes precedence.
        ({"BRANCH": "main", "CI_COMMIT_BRANCH": "ignored"}, "HEAD:refs/heads/main"),
        # No branch anywhere (e.g. local run) -> bare HEAD fallback.
        ({}, "HEAD"),
        # Empty values must not win the `or` chain (they are falsy).
        ({"BRANCH": "", "CI_COMMIT_BRANCH": "release"}, "HEAD:refs/heads/release"),
    ],
)
def test_resolve_push_refspec(env: dict[str, str], expected: str) -> None:
    """Resolve an explicit push refspec from CI env vars so a detached HEAD (GitLab always,
    GitHub for some events) doesn't fail with 'not a full refname'. Precedence:
    BRANCH (GitHub) > CI_COMMIT_BRANCH > CI_DEFAULT_BRANCH (GitLab), else bare HEAD."""
    assert resolve_push_refspec(env) == expected
