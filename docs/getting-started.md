# Getting Started

## Generate a project

Install [Copier](https://copier.readthedocs.io) once, then generate from the template's git URL (or a local checkout):

```bash
uv tool install copier
copier copy --trust https://github.com/aidotse/pymaxq path/to/my-project
```

> **Note:** Generation requires a POSIX shell (Linux, macOS, or WSL/Git Bash on Windows) — `copier.yml`'s
> post-generation tasks run raw shell commands (`cp`, `mkdir -p`) that don't work in a native Windows shell. Because
> these tasks are unsafe, `copier copy` will also prompt to trust the template (or fail without `--trust` in
> non-interactive use).

Copier asks a short set of questions and renders the template accordingly:

| Prompt                  | Meaning                                                                                                                                                                               |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `project_name`          | Project slug (lowercase, hyphens), e.g. `my-awesome-project`. Used in repo/docs URLs.                                                                                                 |
| `package_name`          | Importable package name (defaults to the slug with underscores).                                                                                                                      |
| `description`           | One-line description.                                                                                                                                                                 |
| `author` / `email`      | Author name and email.                                                                                                                                                                |
| `group`                 | The namespace the repo lives under — GitHub owner/org **or** GitLab group.                                                                                                            |
| `ci_platform`           | `github` (default), `gitlab`, or `both`.                                                                                                                                              |
| `gitlab_host`           | GitLab instance host (self-hosted or `gitlab.com`); only asked for GitLab-only projects.                                                                                              |
| `repo_url` / `docs_url` | Repository and docs-site (Pages) base URLs. Default to `<host>/<group>/<project_name>`; press Enter to accept, or **override if the remote repo path differs from the project name**. |

**GitHub is the primary host.** With `github` or `both`, the generated repo/docs URLs and the CI-status badge point at
GitHub; a GitLab-only project uses the GitLab equivalents. For `both`, GitHub is canonical and the GitLab pipeline runs
as a mirror.

> **Match the remote path.** `repo_url`/`docs_url` default to `<host>/<group>/<project_name>`, so they only resolve
> correctly when your **remote repository's path** is `group/project_name`. If you create the remote under a different
> name, either rename its path to match or override `repo_url`/`docs_url` at these prompts — otherwise every generated
> URL (badges, links, `pyproject` metadata, `zensical.toml`) silently points at another project.

## Set it up

The first-time setup takes three steps: commit the scaffold, push it and apply the repository settings, then start
working on a branch. You need [uv](https://docs.astral.sh/uv/) and git, and on GitHub also the
[GitHub CLI](https://cli.github.com/) (`gh`), logged in with `gh auth login` as an admin of the repository.

### 1. Make the first commit

```bash
cd path/to/my-project
uv sync                      # create the virtualenv + install dependencies
git init && git add -A       # start tracking the generated files
uv run poe lint              # auto-format the freshly rendered files (re-run + re-add if it reports changes)
git add -A
git commit -m "chore: initial project scaffold"   # chore: releases nothing yet, so step 2 has no deadline
uv run pre-commit install    # enable the git hooks for subsequent commits (incl. commit-msg validation)
```

`uv run poe lint` runs the auto-fixing hooks (mdformat, `end-of-file-fixer`, `ruff-format`) over the freshly rendered
files before you commit. It reports `Failed - files were modified` on that first pass, which is expected: `git add -A`
and continue. Install the hooks *after* the initial commit: once installed, `no-commit-to-branch` blocks committing on
`main`.

The first commit is a `chore:` so that its push releases nothing. The release needs the repository settings from step 2
to be in place, and this way there's no hurry to apply them.

### 2. Push, then apply the repository settings

#### On GitHub

```bash
gh repo create my-org/my-project --public --source . --push   # or create it on github.com, then git push -u origin main
uv run poe setup-github      # apply .github/repo-settings.toml: lists the changes, asks, applies them
gh workflow run ci.yml --ref main -f redeploy_docs=true        # publish the docs site for the first time
```

The push comes first: `setup-github` needs the repository to exist, and once its ruleset is active, `main` only takes
changes through pull requests. The push's pipeline goes green and releases nothing.

`setup-github` applies the shipped `.github/repo-settings.toml` with
[configure-gh-repo](https://github.com/aidotse/configure-gh-repo): a ruleset protecting `main` with the CI checks it
requires, a deploy key so the release push gets past that ruleset, Pages for the docs site, and the security and Actions
settings. `uv run poe check-github` compares the repository with the file at any time, changing nothing.

The last command publishes the docs before your first release, which also makes the README's test and coverage badges
work. In the browser, it's **Actions → CI/CD → Run workflow**, with *Rebuild and redeploy the docs site* ticked.

#### On GitLab

```bash
git remote add origin https://gitlab.example.com/my-group/my-project.git
git push -u origin main
```

The push's pipeline goes green and releases nothing. Before your first release, create a `CI_REPO_ACCESS` project access
token and add it as a CI/CD variable: the pipeline pushes the release with it (steps in
[Repository settings → If On GitLab...](user-guide.md#if-on-gitlab)).

> **On GitLab, the docs site appears with your first release.** GitLab's pipeline publishes the docs only when it
> releases, and has no manual "redeploy the docs" run. Until your first `feat:` or `fix:` merge request is merged, the
> docs site doesn't exist, so its link in the README (and the coverage badge's link) goes nowhere.

With `ci_platform: both`, follow the GitHub steps; the GitLab mirror also needs its `CI_REPO_ACCESS` token. The full
per-platform settings and the *why* behind each are in the
[Generated Project Guide → Repository settings](user-guide.md#repository-settings).

### 3. Work on a branch

```bash
git checkout -b feat/first-feature   # main is protected: by no-commit-to-branch locally, by the ruleset on GitHub
```

Open a pull request as usual. The first merged `feat:` or `fix:` commit releases `v0.1.0`.

From there, everything is a [poe](https://github.com/nat-n/poethepoet) task — `uv run poe lint`, `uv run poe test`,
`uv run poe test-all`, `uv run poe docs`, and so on. The generated project ships its own starter documentation.

## Repository settings

After the first push, a handful of one-time settings get you to a green first pipeline and keep `main` protected: merge
and Actions settings, a ruleset on the default branch with the CI checks it requires, a release-push credential,
security features, GitHub Pages, and (optionally) package/Docker publishing. On GitHub, `uv run poe setup-github`
applies all but the publishing from the shipped `.github/repo-settings.toml`; on GitLab they're done by hand. Because
the generated project ships these instructions itself, they live in **one place** — the
[Generated Project Guide → Repository settings](user-guide.md#repository-settings) — rather than being duplicated here.

## Stay up to date

Because the project is *generated* (not copied once), pull in later template improvements without losing your own
changes:

```bash
copier update     # run from inside the generated project, on a clean git tree
```

Copier reads the template + version you last used from `.copier-answers.yml`, re-renders against the newest template
release, and applies the diff — conflicts surface like a `git merge`. Don't delete or hand-edit `.copier-answers.yml`;
it's what makes updates work.

## The Contribution Lifecycle

PyMaxQ establishes a strict, predictable development loop. Once your project is generated, here is the standard
lifecycle for contributing code:

- **Local Development:** Write your code and tests.
- **Pre-commit Execution:** When you run `git commit`, the pre-commit hooks intercept the action. They format code
    (Ruff), check types (Mypy), scan for secrets (Gitleaks), and ensure your commit message follows the Conventional
    Commits standard.
- **Manual Fixes:** If a hook fails (e.g., Mypy finds a type error), the commit is aborted. You fix the issue and commit
    again.
- **Pull Requests:** Direct commits to the main branch are blocked by default. You push your feature branch and open a
    PR.
- **CI Quality Gate:** The PR triggers the CI pipeline, which runs the exact same tooling (`poe lint`, `poe test`,
    `poe audit`) in a clean environment to ensure no local anomalies slip through.
- **Release & Versioning:** Once merged to the main branch, the CI pipeline reads your Conventional Commit messages,
    automatically calculates the next semantic version, generates a changelog, and tags the release.

For deeper insights into how the template itself is built and maintained, refer to the
[Developing the template](developing.md) guide.
