# Working with coding agents

A coding agent is part of the development toolchain now, and PyMaxQ projects are set up to be worked on with one. What
the template ships is deliberately *agent-neutral*: a single [`AGENTS.md`](https://agents.md), which most coding agents
read, and nothing tied to a particular agent. Integrating a specific agent is left to each project. This page covers
that split, how this repo itself is set up (with Claude Code), and the practices that matter whichever agent you use.

## Where agent configuration belongs

Agent configuration lives at three levels, and only the first one belongs in a project template:

| Level       | What it covers                                                                        | Where it lives                                                                                              |
| ----------- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **Project** | How to build, test and contribute to *this* repo. Shared by everyone who clones it.   | `AGENTS.md`, shipped by this template                                                                       |
| **Machine** | Your personal setup: model and effort, status line, hooks, token-compression tooling. | Your user config, e.g. `~/.claude/`. For Claude Code, see [dotclaude](https://github.com/aidotse/dotclaude) |
| **Session** | What you ask for and how you steer.                                                   | The practices [below](#the-practices-that-matter-most)                                                      |

Machine-level choices differ per person and per agent, so committing them to a repo either pushes one person's setup on
everyone or goes stale. PyMaxQ therefore ships no status line, hooks, MCP servers or agent-specific dependencies.

Even at the project level, the template only ships the agent-neutral part. Agent-specific project files (a `CLAUDE.md`,
`.gemini/settings.json`, `.aider.conf.yml`, …) are a choice each project makes for itself. The generated project's user
guide shows how common agents pick up `AGENTS.md`, and that's where PyMaxQ's scope ends.

## What the template ships

- **`AGENTS.md`**: the project's instructions for agents. It names the `poe` tasks as the way to verify work, the
    Conventional Commits rule, the protected `main` branch, and where code, tests, config and docs live. Humans can read
    it as a one-page contributor cheat sheet too. It's a starting point that each project adapts.
- **A "Working with coding agents" section** in the shipped user guide: how to keep `AGENTS.md` useful, a table of how
    common agents (Codex, GitHub Copilot, Claude Code, Gemini CLI, Aider) pick it up, and a warning that an
    agent-specific instructions file can hide `AGENTS.md`.

Nothing else: no `CLAUDE.md`, no `.claude/` directory, no agent-specific `.gitignore` entries.
`test_ships_agent_instructions` checks this.

## How this repo is set up

This repo is developed with Claude Code, so it's *not* agent-neutral itself. Its own
[`AGENTS.md`](https://github.com/aidotse/pymaxq/blob/main/AGENTS.md) holds the instructions for agents working on the
template, and `CLAUDE.md` is a single `@AGENTS.md` line, so Claude Code loads the same file. (Claude Code also reads a
bare `AGENTS.md` when there's no `CLAUDE.md`, but not in every session type, so the import is the form that always
works.) Claude's local-state paths are ignored through the root-only list in `scripts/render_gitignore.py`, so they
never reach `template/.gitignore`.

## Maintaining AGENTS.md

`AGENTS.md` is an operational manual for *how to build, run and contribute to* the project, not a map of the code.
Agents find files, functions and tests on their own.

- **Don't update it** when you add source files, tests or features. Agents discover those.
- **Do update it** when your `poe` tasks change, you switch tools, or you set a new rule for the team ("never edit
    generated files under `docs/exported/`").
- **Keep it short.** Every line costs context in every session. Prefer tripwires (things that fail silently or
    surprisingly) over things the agent would get right anyway.
- **One source of truth.** If an agent offers to generate its own instructions file (Claude Code's `/init`, for
    example), point it at the existing `AGENTS.md` instead and review what it changes.

## The practices that matter most

Adapted from Anthropic's [best-practices guide](https://code.claude.com/docs/en/best-practices). They apply to any
agent. In rough priority order:

1. **Give the agent a way to verify its work.** The single highest-leverage habit. This project's gates,
    `uv run poe lint` and `uv run poe test`, are the feedback loop. Ask the agent to run them and act on the output. A
    feedback loop beats one-shot generation every time.
1. **Explore, then plan, then code.** For anything non-trivial, have the agent investigate and propose a plan you
    approve *before* it edits. Skip this for typos and one-line fixes. (Claude Code: *Plan Mode*, `Shift+Tab` to cycle
    modes.)
1. **Be specific and give context.** Point at the relevant files, paste the actual error, state the constraint. Rich
    context beats a vague ask.
1. **Configure the environment once.** A good `AGENTS.md` and sensible permission rules pay off every session.
1. **Manage the session.** Interrupt a wrong approach *early* rather than letting it run. Start a fresh session between
    unrelated tasks, and compact or restart before the context window fills up.

## Claude Code specifics (how this repo is developed)

### Setup

```bash
curl -fsSL https://claude.ai/install.sh | bash   # macOS / Linux / WSL
# or: npm install -g @anthropic-ai/claude-code
```

Launch `claude` from the repo root. `CLAUDE.md` and, through it, `AGENTS.md` load automatically.

### Permissions

By default Claude prompts before running commands that could modify state. Use `/permissions` to auto-approve
high-frequency, safe commands. A project-level `.claude/settings.json` is the place for rules the whole team wants, and
it's fine to commit:

```json
{ "permissions": { "allow": ["Bash(uv run poe test *)", "Bash(uv run poe lint *)"] } }
```

Personal overrides go in `.claude/settings.local.json`, which this repo's `.gitignore` already excludes. To keep Claude
*out* of sensitive paths, use **deny** rules:

```json
{ "permissions": { "deny": ["Read(./.env)", "Read(./secrets/**)"] } }
```

The `@`-file picker already respects `.gitignore`, so build directories and `.venv` stay out of autocomplete. Community
tips sometimes suggest a `.claudeignore` file, but Claude Code doesn't read one: `permissions.deny` and `.gitignore` are
the documented mechanisms. See [settings](https://code.claude.com/docs/en/settings) and
[permissions](https://code.claude.com/docs/en/permissions).

### Watch your context window

Check usage with `/context`. A simple traffic-light rule:

- 🟢 **0–60%**: work normally.
- 🟡 **60–80%**: `/compact` to summarize the conversation and reclaim space.
- 🔴 **80%+**: `/clear` if the current task is done, to start clean and avoid drift.

A status line that shows this permanently is a machine-level setting, see below.

## Machine-level setup

Personal Claude Code configuration (global instructions, model and effort settings, a status line with context usage,
rate limits and billing target, and the [RTK](https://github.com/rtk-ai/rtk) output-compression hook) is maintained in
[aidotse/dotclaude](https://github.com/aidotse/dotclaude). It is a set of starting templates for `~/.claude/` with a
consistency checker, meant for provisioning a new machine or VM. It's independent of PyMaxQ and works the same in every
repo.

[Headroom AI](https://pypi.org/project/headroom-ai/) is another optional, third-party tool some maintainers use: a local
proxy that compresses the payload sent to the model API and keeps the prompt prefix stable so provider-side caching
keeps hitting. Like RTK, it's a per-machine choice, so install it as a tool rather than as a project dependency:

```bash
uv tool install "headroom-ai[proxy,code]"
headroom wrap claude
```
