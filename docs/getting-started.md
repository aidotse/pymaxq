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

After generating, a few one-time steps remain: commit the scaffold, push it, apply the repository settings (on GitHub,
`uv run poe setup-github` does that from the shipped `.github/repo-settings.toml`), and publish the docs. Copier prints
a short version when it finishes. The full steps live in **one place**, the generated project's own guide, rather than
being duplicated here:

- [Starting a new project](user-guide.md#starting-a-new-project): the steps, in order.
- [Repository settings](user-guide.md#repository-settings): what each setting does and why, and how to set it by hand.

From there, everything is a [poe](https://github.com/nat-n/poethepoet) task — `uv run poe lint`, `uv run poe test`,
`uv run poe test-all`, `uv run poe docs`, and so on.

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
