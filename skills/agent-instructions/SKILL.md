---
name: agent-instructions
description: >-
  Create, restructure, audit and maintain how a repository steers coding agents: root and nested
  AGENTS.md, the CLAUDE.md adapter, .agents/instructions, project skills (SKILL.md), and the checks
  that replace prose rules. Use when writing or reviewing AGENTS.md, CLAUDE.md or a skill, when an
  agent repeated a mistake and a new rule seems needed, when agent docs grow long, drift, conflict
  or get ignored, or when asked how to make a repository agent-friendly.
---

# Agent instructions

Give the agent the right fact at the moment it acts, not the most facts. What the evidence says
(details and sources in `references/evidence.md`):

- Instruction files rarely raise task success, and they raise cost by about 20%, because agents
  obey every line: each mentioned tool gets run, each mentioned check gets done.
- Overviews and file catalogs do not help. A rule that names a command, path or identifier does.
- Content loaded on demand keeps about half the effect of content always in context. Skills that
  trigger themselves are unreliable; a routing line ("when X, use skill Y") works.
- Instructions that duplicate other docs drift: one in six paired sections disagree.

So: keep the always-loaded part short and specific, put everything else where it loads when
relevant, and move every rule that can be checked into a check.

## Where each piece goes

| Knowledge | Home |
| --- | --- |
| Repository-wide constraint the agent could get wrong | Root `AGENTS.md` |
| Invariant of one subsystem | Nested `AGENTS.md` in that directory |
| Policy spanning unrelated directories (git, docs, compatibility) | `.agents/instructions/<topic>.md`, routed from the root |
| Repo-specific procedure, source map, verified facts, scripts | Skill in `.agents/skills/<name>/` |
| How the system works and why | Maintainer docs (`docs/`, `dev/`), shared with humans |
| A rule that can be checked | Type system, lint, test, check script, hook or CI |
| Reproducible operation | Script in `scripts/` |
| Plan, status, research notes | Issue or PR, never committed agent docs |
| Personal preference | User-level config (`~/.claude/CLAUDE.md`, `CLAUDE.local.md`) |

Generic advice ("write clean code", "think carefully", "you are an expert") goes nowhere: delete it.

## Root AGENTS.md

Aim for 50-100 lines, never over 200 (Claude Code warns past that). In this order:

1. **What it is and what never to compromise on**: two to five lines.
2. **Ways to hurt yourself**: destructive actions specific to this repo (the user's live server or
   data, real config and sockets, killing processes by name), each with the safe alternative.
3. **Hit every surface**: the checklist for the repo's most common defect, a change that works on
   the tested path only (entry points, platforms, clients, modes, docs). Ask the agent to say which
   entries applied.
4. **Commands**: the one check script that mirrors CI, how to run one test, what not to run.
5. **Knowledge map**: a table of "when you touch X, read Y".
6. **Workflow routing**: a table of "when X, use skill Y", plus "without native skills, read
   `.agents/skills/<name>/SKILL.md`".
7. **Scoped files**: "Before editing a file, read every `AGENTS.md` between the root and it."
8. **Completion criteria** include the same-commit rule from [Maintain](#maintain) so it applies
   even when this skill is absent. Ask agents to report check results and verification gaps.

Hold every line to two questions: would an agent get this wrong in this repo without it, and could
it learn it by reading code it would actually read? Keep a line only for yes, then no. Name the
check next to an enforced rule ("`t3code/no-low-value-comments` enforces this") instead of
restating it. Say rules are defaults: when one fights the task, the agent says so and asks.

## Nested AGENTS.md

Add one only where behavior changes: a subsystem with its own invariants, its own test command,
or generated code. Never one per folder. Keep it under 60 lines: invariants, how to verify changes
there, links to the deeper docs. Do not repeat the root. Codex started at the root and Claude both
miss some nested files, which is why the root carries the "read every AGENTS.md on the path" line.

## Cross-cutting instructions

`.agents/instructions/` is a convention, not a standard: no harness loads it. Use it only for
policies that span unrelated directories, keep few files, and route each one from the root with a
"when" line. Architecture and design reasons belong in maintainer docs, which humans and review
bots read too.

## Skills

- Write skills for knowledge the model cannot have: this repo's procedures, source maps, verified
  facts about upstreams, working scripts. Skip generic workflows (fix a bug, verify a change,
  review a PR): models already do them, and benchmarks show such skills add nothing.
- Spec: `name` equals the directory, lowercase with hyphens, at most 64 characters. `description`
  (at most 1024 characters) says what the skill does and exactly when to load it: it is the
  trigger. `SKILL.md` under 500 lines; aim for 30-150 and move detail to `references/`, one level
  deep. Test every script before committing it.
- One canonical copy. A repository that consumes another project's skill syncs it with a script
  that stamps its hash, and never edits the copy; local additions go in a local skill.
- Revise skills like code: when a run goes wrong, add the rule that names the missing command or
  path.

## Enforce instead of instruct

Every rule moved from prose into a check stops depending on the model. Prefer, in order:

1. Types, visibility, crate or package boundaries (`deny.toml` bans for forbidden edges).
2. Lint configuration (`clippy.toml` `disallowed-methods`, custom lint rules).
3. A test, or a test-support guard that fails loudly (for example on writes to real user dirs).
4. A grep rule in the check script (forbidden files, stale names, generated-file drift).
5. Git hooks (sign-off, lockfile sources) and agent hooks (a Claude `PreToolUse` hook to block a
   command outright).
6. Path-scoped review in CI (review bot rules mapping file globs to the doc they must follow).
7. Prose, last. If a line keeps getting missed despite emphasis, it belongs higher on this list.

## Cross-harness setup

- Canonical: `AGENTS.md`, nested `AGENTS.md`, `.agents/skills/`.
- `CLAUDE.md` containing only `@AGENTS.md`. Claude Code skips `AGENTS.md` whenever a `CLAUDE.md`
  or `CLAUDE.local.md` exists, so the adapter keeps one personal file from hiding the team guide.
- `.claude/skills -> ../.agents/skills` so Claude discovers the skills. Claude's Edit and Write do
  not write through symlinks and Windows checkouts may break them: edit through `.agents/`.
- Tool-specific notes live in that tool's own file (`.cursor/rules/*.mdc`, `CLAUDE.local.md`), never
  in `AGENTS.md`.
- Loading rules per harness: `references/harnesses.md`.

## Maintain

| Observed problem | Fix |
| --- | --- |
| One-off mistake | Fix the code |
| Repeatable regression | A test |
| Repeated rule violation that is checkable | A check (see above) |
| Repeated misunderstanding of a design | Maintainer docs |
| Repeated violation of a subsystem invariant | That subsystem's nested `AGENTS.md` |
| A workflow keeps going wrong | Improve its skill |
| Missing repository-wide constraint | Root `AGENTS.md` |
| Stale path, conflict, duplicate, generic line | Fix or delete it |

- Never append "lessons learned" after each task. Find the narrowest scope, change it, delete
  what the change makes obsolete.
- Update stale instructions, skills and references in the same commit as the change that invalidates them.
- Say each rule once and link to it elsewhere. No history, dates or diary.

## Audit an existing repository

1. Run `python3 scripts/audit <repo>` from this skill's directory: sizes, the CLAUDE.md adapter,
   broken links and paths, skill metadata, unrouted instruction files, skill copies that drifted.
2. Read the root file and every file it routes to. Classify each paragraph with the placement
   table; mark lines that fail the two-question test.
3. List duplicates and conflicts between files, and rules a check could enforce.
4. Verify every command, flag and path still works before keeping it.
5. Make the moves in small commits; report line counts before and after.

## Evaluate

Measure only where wording matters a lot (text a product ships to models, a heavily used skill).
Replay real past tasks at their pre-fix commit in a fresh worktree, same model and harness, several
samples per variant, with and without the change. A case must fail on the old text and pass on the
new one; add controls where the right action is ordinary work.

Templates for every file: `references/templates.md`.
