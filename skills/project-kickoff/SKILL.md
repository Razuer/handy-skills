---
name: project-kickoff
description: >-
  Start a new project or repository the user's way: research first, a layered architecture
  enforced by the build, AGENTS.md with .agents/instructions and project skills, a single check
  script mirroring CI, git hooks with DCO sign-off, checkpoint commits, slim tests, short docs, rozi
  for terminal work, and fixes upstream in tui-lipan or rozi instead of local workarounds. Use when
  starting any new project, app or repo from scratch, preparing a repo before implementation,
  setting up AGENTS.md, agent instructions or project skills, or when asked how the user's projects
  are organized. Ships copy-ready templates for Rust and tui-lipan projects.
---

# Project kickoff

Set a project up so every agent follows the same rules from the first commit. The worked example
is `~/Projects/t3-tui` (fresh); `~/Projects/rozi` is the mature version of the same layout. When
this skill and a project's own `AGENTS.md` disagree, the project wins.

## The user's rules

These go into every project's `AGENTS.md` under "How we work" (the template has them verbatim):

1. **No MVPs.** Build the finished thing, pick the best design, never cut a corner for size. With
   agents, large work is cheap: do not quote human-scale estimates or shrink scope for effort.
2. **Breaking changes are welcome.** No backward compatibility, aliases or shims. Chase perfection.
3. **Fix what you touch.** Related improvements happen now, in their own commit.
4. **Fix upstream.** A gap or bug in tui-lipan or rozi is fixed there, never worked around locally.
5. **No duplicated UI code.** Apps compose a `ui` kit of configured tui-lipan widgets.
6. **Commit every checkpoint**, signed off, conventional, green.
7. **Show visual changes.** Capture with rozi and attach to the PR or hand-off.
8. **rozi drives terminals**: manual tests, visual checks, recordings. Never tmux.
9. **Cover meaningful test gaps.** Name a realistic production defect worth fixing before adding
   a test. Use the existing coverage first. Adapt the testing template to the project's contracts.
10. **Document every feature, briefly.** User docs ship with the feature in the same commit:
    simple, modern, maintainable, nothing obvious. Short means few words, never none.
11. **Maintain agent docs.** Concise `AGENTS.md` plus `.agents/instructions/`. Project skills hold
    reusable know-how and are updated whenever something new is learned.

PRs come later. Early on, work lands on `main` in checkpoint commits.

## Workflow

1. **Research before structure.** Read the upstream code and docs the project builds on (clone into
   a scratch dir). Verify each fact you will rely on: run the CLI's `--help`, read the source. Note
   what stays unverified. The findings seed the project's domain skill.
2. **Design the architecture.** Choose layers by responsibility and make the build enforce them
   (one crate per layer, with dependencies pointing one way). Write it down in
   `.agents/instructions/architecture.md` as rules: who owns what, the data flow, state rules.
3. **Create the repo.**
   - `git init -b main`, then `git config core.hooksPath .githooks`.
   - Use the identity of the sibling projects (`git -C ../rozi log -1 --format='%an <%ae>'`).
     For tui-lipan ecosystem repos it is `adam@tui-lipan.dev`, not the global email.
   - Never invent a remote or repository URL.
4. **Copy and fill templates** from `templates/` (layout below). Replace every `<placeholder>`,
   delete rules that do not apply, and verify every command and flag you write down.
5. **Write project-specific files**: `architecture.md`, `ui.md` (the `ui` kit, theme tokens, the
   action and keymap model), domain instructions, and `dev/roadmap.md` (milestones ordered by
   dependency, a status table with each milestone's user-docs page, open decisions, risks; no
   MVP phase).
6. **Seed the user docs.** Write `README.md` plus one `docs/` page per planned feature area, each
   with its opening sentences. Map areas to pages in `documentation.md`. With no pages, "update
   the docs the change affects" matches nothing, and agents skip docs.
7. **Write project skills**:
   - The capture skill (`templates/skills/capture-SKILL.md`).
   - A domain skill: the upstream contract, a source map, verified facts with unverified ones
     marked, and working scripts. Test every script before committing it.
8. **Sync framework skills.** Run `scripts/sync-tui-lipan-skills` (copies `tui-lipan-app-builder`
   and `tui-lipan-visual` from `../tui-lipan` and stamps their hashes). Then link Claude to the
   skills: `ln -s ../.agents/skills .claude/skills`.
9. **Gate.** Build, then run `scripts/check` until it is green.
10. **Commit in checkpoints**, staging explicit paths:
    - `build: set up the workspace and crate boundaries`
    - `ci: add hooks, check scripts and CI`
    - `docs: add the agent guide, user docs, skills and roadmap`
11. **Report open decisions** (name, license, policies) instead of blocking on them. Pick a
    sensible default and record it in the roadmap.

## Layout

```
AGENTS.md                      how we work, always-rules, checks, routing tables
README.md                      short: what it is, install, quick start, docs index, license
docs/                          user docs, one page per feature area
.agents/instructions/          one file per area, rules only
  architecture.md ui.md testing.md documentation.md framework.md git.md agent-docs.md
.agents/skills/                project skills + synced tui-lipan-* skills and their stamp
.claude/skills -> ../.agents/skills
.githooks/                     prepare-commit-msg (DCO), pre-commit (lockfile sources),
                               commit-msg (warns on undocumented feat/fix)
.github/                       workflows/ci.yml, workflows/dco.yml, PULL_REQUEST_TEMPLATE.md
scripts/                       check, fmt, sync-tui-lipan-skills
dev/roadmap.md                 status table, milestones, open decisions, risks
crates/<layer>/                one crate per layer (Rust)
Cargo.toml clippy.toml deny.toml .gitignore .gitattributes
```

| Template | Becomes |
| --- | --- |
| `templates/AGENTS.md` | `AGENTS.md` |
| `templates/instructions/*.md` | `.agents/instructions/` (add `architecture.md`, `ui.md` per project) |
| `templates/skills/capture-SKILL.md` | `.agents/skills/<project>-capture/SKILL.md` |
| `templates/scripts/*` | `scripts/` (keep executable) |
| `templates/githooks/*` | `.githooks/` (set `<crate-prefix>` in `pre-commit`) |
| `templates/github/` | `.github/` |
| `templates/rust/*` | repo root (`gitignore` becomes `.gitignore`) |

## Not Rust or not tui-lipan

Keep the rules, the layout and the agent docs. Then:

- Rewrite `scripts/check`, `scripts/fmt` and CI for the toolchain.
- Drop the lockfile-source hook, the skill sync script and the tui-lipan rules when they do not
  apply.
- Keep "fix upstream" for whatever the project builds on.

## Writing agent docs

- `AGENTS.md` stays short: how we work, always-rules, checks, routing tables. Area rules go to
  `.agents/instructions/`. Procedures, source maps and gotchas go to skills.
- Imperative rules, each said once, with links instead of repetition. No history, no dates, no
  diary.
- A skill's `description` names what it does and exactly when to load it.
- Synced skills are never edited in the consuming repo.

## Pitfalls

- **Agents skip docs when the rules only limit them.** In t3-tui, 31 of 39 feat/fix commits
  shipped without user docs, because every rule said how little to write and no page existed.
  Keep the definition of done, the "when to write" rule, the seeded pages, and the hook together.

- **Verify flags before documenting them.** The t3 CLI uses `--base-dir`; the dev runner's
  `--home-dir` was wrong for it.
- **Pin to stable releases** of fast-moving upstreams; nightlies are previews.
- **`git diff --check` skips staged changes.** The check script also runs `--cached`.
- **cargo-deny warns about allowlisted licenses that no crate uses yet.** The template sets
  `unused-allowed-license = "allow"`.
- **Never point probes or tests at live data** (for example `~/.t3`). Use a scratch dir and copy
  data into it.
- **Never document a tool that does not exist yet.** Add it to the skill when it lands.
- **Delegating to subagents:** tell them which docs to read, what they may change, which check
  proves done, and how to report.

## After kickoff

Save a project memory that points at the repo, and keep the skill current: when a kickoff teaches
something new, update this skill and its templates.
