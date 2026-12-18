# AGENTS.md

Instructions for coding agents working on this repo. `CLAUDE.md` is a one-line `@AGENTS.md` import, so Claude Code loads
this same file; edit this file, not `CLAUDE.md`.

**PyMaxQ is a [Copier](https://copier.readthedocs.io) template for "max quality" Python projects.** Its value is the
shipped toolchain/CI/scaffolding, *not* runtime code — `template/{{ package_name }}/pipeline.py` is throwaway demo
payload a generated project replaces. Rationale → `docs/design.md`. Full contributor guide → `docs/developing.md`
(source of truth for the mechanics below — read before non-trivial changes; this file is tripwires only).

## Two concerns — don't conflate them

- **Repo root** = *developing the template itself*: dogfooded toolchain (root `pyproject.toml`,
    `.pre-commit-config.yaml`, `renovate.json`, `.github/workflows/`), `copier.yml`, generation `tests/`, this repo's
    own `docs/` site. **None of it ships** — Copier renders only `template/`.
- **`template/`** = *what becomes the user's project* (`_subdirectory: template`). `.jinja` files render (suffix
    stripped); everything else copies verbatim. `template/{{ package_name }}/` is renamed to the user's package. Don't
    delete `template/{{ _copier_conf.answers_file }}.jinja` (enables `copier update`).
- Same root-vs-`template/` split applies to `pyproject.toml`, `.pre-commit-config.yaml`, `zensical.toml`, `.gitignore` —
    editing the wrong one is a silent no-op. Only `.pre-commit-config.yaml`/`zensical.toml`/`.gitignore` **auto-sync**
    (template → root via `poe sync`, CI-enforced by `enforce-sync`). **`pyproject.toml` does NOT** — root and
    `template/pyproject.toml.jinja` are independent, hand-maintained files, so a change meant for both must be made in
    both. Which direction each syncs → "Configuration Synchronization" in `docs/developing.md`. The docs site's look
    (`template/docs/stylesheets/`, `fonts/`, `template/overrides/`) is used by the root site in place — restyle only in
    `template/`.

## Docs: two audiences

Root `docs/*.md` (`ci.md`, `versioning.md`, `security.md`, `coding-agents.md`, `hydra.md`, `uv.md`, `linting.md`,
`pyproject.md`, `deptry.md`, `renovate.md`, `poe.md`, `zensical.md`, `testing.md`, …) is this repo's **own** Zensical
site — dogfooded-tooling reference for template contributors, never shipped. The generated project instead gets one
self-contained `docs/user-guide.md` (copied verbatim from root via a `copier.yml` `_tasks` entry) plus
`template/docs/reference.md.jinja` (mkdocstrings API reference). Changing generated-project-facing behavior? Update
`user-guide.md`, not a root deep-dive page.

## Before you touch anything (silent-failure tripwires)

- **edit → commit → test.** `copier`/`tests/` read **committed HEAD, not the working tree** (`vcs_ref="HEAD"`). Commit
    template changes before generating/testing, or you validate stale state.
- **`main` is protected** (`no-commit-to-branch`) — branch + PR. `ci.yml`'s `core-pipeline` job (calling
    `reusable-pipeline.yml`) runs `cz bump` on push to main, so write **Conventional Commits**
    (`feat:`/`fix:`/`BREAKING CHANGE`). There is no separate `release.yml`.
- **`.jinja` docs**: wrap literal Jinja / GH-Actions `${{ … }}` in `{% raw %}…{% endraw %}` or generation breaks
    (`test_no_unrendered_jinja`). Prefer plain `.md` for heavy template-syntax examples.
- **poe tasks are the CI contract** — CI files just call them; put logic in poe tasks, not CI YAML.
- **Agent files**: root `AGENTS.md` (this file) is for agents working on the *template*; `template/AGENTS.md.jinja` is
    what agents read in a *generated project* — keep it in step when poe tasks or conventions change. Generated projects
    stay **agent-neutral**: no `CLAUDE.md`, no `.claude/`, no agent-specific files, ignores or wording under `template/`
    (`test_ships_agent_instructions` guards this). Root-only agent bits (this repo's `CLAUDE.md` shim, `.claude/`
    ignores in `scripts/render_gitignore.py`) are fine. Machine-level agent setup belongs in
    [dotclaude](https://github.com/aidotse/dotclaude), not here.
- **Tests**: the **hyphenated fixture** (`my-cool-project` → `my_cool_project`) is the meaningful one — exercises
    package rename + `project_name`-vs-`package_name` URL handling. `pymaxq` fixture is degenerate; keep the hyphenated
    assertions.

## Working on the template (via poe)

```bash
uv sync                    # dev env from root pyproject (copier, pytest, ruff, …)
uv run pre-commit install  # hooks (incl. commit-msg → Conventional Commits)
uv run poe lint            # ruff, mypy, gitleaks, zizmor, workflow checks, deptry, mdformat, hygiene
uv run poe test            # generation tests (tests/)
uv run poe sync            # regen root zensical.toml/.pre-commit-config.yaml/.gitignore from template/ (CI-enforced clean)
uv run poe docs            # build this repo's own docs site
uv run poe generate        # render a sample from HEAD into .dogfood-site/ to inspect
uv run poe check-github    # compare this repo's GitHub settings with .github/repo-settings.toml (read-only)
```

`poe lint`/`poe test` skip `template/` (unrendered Jinja — validated in generated projects and by `tests/`).

## The generated project (everything under `template/`)

Same poe-is-the-CI-contract model, dogfooding root's own tools (ruff/mypy/deptry/pytest/nox/commitizen/pre-commit).
Tasks in `template/pyproject.toml.jinja`: `lint`, `deps-check`, `audit`, `test [cpus] [path]`, `test-all` (nox
3.11–3.13; `noxfile.py` is the version SoT), `build`, `check-wheel`, `bump`, `docs`, plus `check-github`/`setup-github`
on GitHub (apply `.github/repo-settings.toml` with configure-gh-repo; never run `setup-github` yourself) — all covered
end-to-end in the shipped `docs/user-guide.md` (CI/CD, versioning, security, coding agents, Hydra entrypoint, tooling
conventions).

`ci_platform` (`gitlab`/`github`/`both`, default `github`) selects which CI files render. URLs use `project_name`, never
`package_name`; reference `repo_url`/`docs_url` from `copier.yml`, never hardcode hosts (`both` resolves to the GitHub
host).
