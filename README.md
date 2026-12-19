# PyMaxQ

[![CI](https://github.com/aidotse/pymaxq/actions/workflows/ci.yml/badge.svg)](https://github.com/aidotse/pymaxq/actions/workflows/ci.yml)
[![Tests](https://aidotse.github.io/pymaxq/exported/tests.svg)](https://aidotse.github.io/pymaxq/exported/pytest.html)
[![Docs](https://img.shields.io/badge/docs-pymaxq-blue)](https://aidotse.github.io/pymaxq/)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/license/mit)
[![Code style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://docs.astral.sh/ruff/)

A [Copier](https://copier.readthedocs.io) template for **max-quality** Python projects — batteries-included tooling and
Github/Gitlab CI/CD that put a project under maximum quality pressure from day one. Generate once, then pull in future
template improvements with `copier update`. The name nods to *Max Q*, the moment of peak aerodynamic pressure during a
rocket launch.

📖 **Full documentation: <https://aidotse.github.io/pymaxq/>**

## Generate A Project

```bash
uv tool install copier
copier copy --trust https://github.com/aidotse/pymaxq my-project   # --trust: post-gen tasks run shell commands
cd my-project

# 1. Commit the scaffold
uv sync
git init && git add -A
uv run poe lint                                  # auto-format the freshly rendered files (re-add if it changes any)
git add -A && git commit -m "chore: initial project scaffold"   # chore: releases nothing yet
uv run pre-commit install                        # enable hooks *after* the first commit

# 2. Push, then apply the repository settings (GitHub; needs the GitHub CLI, logged in as a repo admin)
gh repo create my-org/my-project --public --source . --push
uv run poe setup-github                          # ruleset, release deploy key, Pages, security settings
gh workflow run ci.yml --ref main -f redeploy_docs=true   # publish the docs site for the first time

# 3. Work on branches: the first merged feat: or fix: releases v0.1.0
git checkout -b feat/first-feature
```

> **The order matters.** The repository has to exist before `setup-github` can configure it, and once its ruleset is
> active, `main` only takes pull requests. A `chore:` first commit releases nothing, so there's no hurry between the
> push and `setup-github`. `setup-github` applies the shipped `.github/repo-settings.toml` with
> [configure-gh-repo](https://github.com/aidotse/configure-gh-repo). On **GitLab**, step 2 is a push plus a
> `CI_REPO_ACCESS` token before your first release, and the docs site appears with that first release: GitLab has no
> manual docs redeploy. Full per-platform steps:
> [Getting Started → Set it up](https://aidotse.github.io/pymaxq/getting-started/#set-it-up).

Copier prompts for the project name, package name, description, author, namespace, and`ci_platform` (`github` default /
`gitlab` / `both`), then renders accordingly. See [Getting Started](https://aidotse.github.io/pymaxq/getting-started/)
for details.

## What You Get

A project wired for quality from the first commit:

- **[pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)**, for modern project
    configuration
- **[uv](https://docs.astral.sh/uv/)** modern and fast deps/env/build
- **[pre-commit](https://pre-commit.com/)** for client-side, gated commits
- **[ruff](https://docs.astral.sh/ruff/)** lint+format
- **[mypy](https://mypy-lang.org/)** types
- **[pytest](https://docs.pytest.org/)** + coverage, live-wired to the docs via CI
- **[nox](https://nox.thea.codes/)** across Python 3.11–3.13
- **[deptry](https://github.com/fpgmaas/deptry)** for dependency hygiene
- **[renovate](https://docs.renovatebot.com/)** for automatic dependency updates
- **[hydra](https://hydra.cc/)** for flexible experiment configuration
- **[poethepoet](https://github.com/nat-n/poethepoet)**, a task runner for running custom tasks specified in your
    `pyproject.toml`
- **[Zensical](https://zensical.org)** for fast, modern docs, with API documentation generated directly from your source
    code's Google-style docstrings
- Security baked in: **[gitleaks](https://github.com/gitleaks/gitleaks)**, **[zizmor](https://docs.zizmor.sh/)**,
    `uv audit`, ruff's bandit rules, SHA-pinned actions
- Automatic versioning from [Conventional Commits](https://www.conventionalcommits.org/),
    (**[commitizen](https://commitizen-tools.github.io/commitizen/)**) + changelog, and automated code releases based on
    tags.
- Automatic **[Docker](https://www.docker.com/)** image build and deployment
- GitHub-first, platform-agnostic CI/CD (GitHub Actions and/or GitLab CI)
- An agent-neutral **[AGENTS.md](https://agents.md)**, so whichever coding agent you use knows how to verify its work
    with the project's `poe` gates (see [Coding agents](https://aidotse.github.io/pymaxq/coding-agents/))

> PyMaxQ is built with the same toolchain it ships — for example, this documentation is produced by the very Zensical
> setup it gives you. This template's CI generates and validates a throwaway project from the template on every push.

## License

[MIT](https://github.com/aidotse/pymaxq/blob/main/LICENSE) © AI Sweden.
