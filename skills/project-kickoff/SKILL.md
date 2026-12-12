---
name: project-kickoff
description: >-
  Start a project or repository in any language. Research dependencies, define contracts and
  verification, enforce architectural boundaries, and set up CI, signed-off checkpoints, docs,
  AGENTS.md and project skills. Use when starting a library, service, CLI, website, desktop or
  terminal app, automation or other project, preparing a repo before implementation, or
  explaining how the user's projects are organized. Includes optional Rust,
  tui-lipan and terminal capture templates.
---

# Project kickoff

Start with the deliverable and its users. Follow the repository's own instructions where they
differ from this skill. Use `agent-instructions` for the placement and maintenance of agent docs.

## Choose the scope

For a single-purpose project, start with the implementation, a README, one check command and
the root template through `## Verify the change`. Include the Claude adapter when applicable.
Keep contracts next to their checks. A small project still needs verification for serious risks.

Add structure when it solves a specific problem.

| Need | Add |
| --- | --- |
| Separate responsibilities with enforceable dependencies | Modules or packages and a check for forbidden dependencies |
| Ownership or data flow is hard to infer | `dev/architecture.md` |
| Multiple feature areas or planned milestones | Linked docs by area or `dev/roadmap.md` for the plan |
| A rule applies across directories or differs in one subsystem | A routed topic guide or a nested `AGENTS.md`, respectively |
| Repeated work needs project-specific knowledge | A skill with a concrete trigger |

These are engineering choices. The root template's **Working preferences** are the user's
defaults for new projects. Preserve them across stacks and respect existing team policies.

## Choose verification by deliverable

Choose language, runtime, interface and hosting independently. Combine the rows that apply.
A Rust service can use the Rust templates alone. A Python CLI can use terminal capture without
any Rust tooling. A windowed tui-lipan app needs a window capture.

| Deliverable | What to verify | Example evidence |
| --- | --- | --- |
| Library or SDK | Public API, errors, compatibility | Build and run a small consumer |
| Service or API | Requests, authorization, persistence, recovery | Exercise real endpoints against isolated storage |
| CLI or automation | Arguments, streams, exit status, side effects | Run the command in a temporary directory |
| Website or GUI | Interactions, accessibility, supported layouts | Drive the browser or host app and inspect captures |
| Terminal UI | Input, resize, rendering, process lifecycle | Drive an isolated session and inspect a PNG |
| Data pipeline | Schema, reruns, partial failures | Replay representative fixtures and compare results |

## Workflow

1. **Research first.** Read the relevant upstream source and docs. Verify the supported versions,
   APIs, commands and flags you will rely on. Use scratch data and mark assumptions still unverified.
2. **Define correctness early.** Before substantial implementation, identify observable behavior,
   affected contracts and how to verify them. If using `testing.md`, pair each important contract
   with a check or fixture. Reproduce regressions first when practical. Keep test order flexible and
   add coverage only for meaningful gaps.
3. **Design for the finished product.** Choose boundaries by responsibility. Enforce dependency
   direction with the toolchain's visibility or lint rules. Verify restrictions with a forbidden
   dependency where applicable.
4. **Create the repo.** For a new Git repository use `git init -b main`. Verify the local author
   identity for this project. Never invent a remote or repository URL. Install the selected hooks
   and run `git config core.hooksPath .githooks` in the new repo.
5. **Adapt the templates below.** Replace placeholders, remove irrelevant rules and routes, and
   verify every command and link. Keep the root guide under 100 lines. Name concrete hazards,
   safe alternatives and affected surfaces. Add nested guides only where invariants differ.
6. **Seed docs.** Put setup and first use in the README. Link any feature pages and map them in
   `documentation.md` when present. If a roadmap is useful, include dependencies, status, docs
   links, risks and open decisions.
7. **For project skills**, capture verified upstream contracts, source locations and tested
   procedures. Route them from the root. For Claude discovery, create `.claude/`
   and link `ln -s ../.agents/skills .claude/skills` if absent. Keep one canonical copy.
8. **Set up checks.** Write `scripts/check` in the project's toolchain or use the Rust template.
   If a native task is more appropriate, substitute it throughout the guides and CI. Include the
   formatter, lint, build, tests and dependency checks as applicable. Include `git diff --check`
   and `git diff --cached --check`. Have CI run the same checks. State any platform or CI-only
   differences. Test every script and hook you ship.
9. **Verify and commit.** Run the build where applicable, the local checks and
   `python3 ~/.agents/skills/agent-instructions/scripts/audit .`. Resolve applicable findings. Stage explicit
   paths and commit coherent checkpoints. A small project can ship in one. Report actual results,
   unverified behavior and open decisions.

## Common templates

Paths are relative to `templates/`. Copy only the files that apply. Keep executable bits.
Include only routes to files you create. Keep the nested guide's architecture link only if used.

| Source | Destination and adaptation |
| --- | --- |
| `AGENTS.md`, `CLAUDE.md` | Repository root |
| `nested-AGENTS.md` | `<subsystem>/AGENTS.md` |
| `instructions/*.md` | `.agents/instructions/` with real contracts, dependencies and doc paths |
| `githooks/` | `.githooks/` for DCO sign-off and a documentation reminder |
| `github/` | `.github/` for GitHub projects. Set up the toolchain before running the local check. |

## Optional templates

### Rust

- Use `rust/Cargo.toml`, `rust/clippy.toml`, `rust/deny.toml`, `rust/.gitattributes` and
  `rust/gitignore` (rename to `.gitignore`). Adapt the workspace members, lint inheritance,
  license and supported Rust version. Use `crates/<layer>/` for separate crates when warranted.
- Copy `rust/scripts/check` to `scripts/check`. Use `cargo fmt --all` for formatting. On GitHub
  use `rust/github/workflows/ci.yml` in place of the common CI workflow. Match the toolchain
  and supported platforms. For registry-only dependencies install `rust/githooks/pre-commit`
  with `<crate-prefix>` set to the workspace prefix.
- **Enforce layers beyond Cargo's arrows.** `[bans] deny` with `wrappers` in `deny.toml` limits which
  crate may depend on wgpu, winit, ratatui and the like. Add a forbidden edge once and see it fail.
- **cargo-deny warns about allowlisted licenses that no crate uses yet.** The template sets
  `unused-allowed-license = "allow"`.

### Visual changes and terminal work

- For visual interfaces, share configured components and document the capture procedure. Attach
  inspected images or a short recording to the PR or hand-off. Use neutral demo data.
- **Windowed projects:** the rozi capture template does not apply. Write a window capture skill, and
  leave out commands for tools that have not landed.
- Use the project's browser tooling for web pages. For terminal projects put the rule to use
  rozi for manual terminal work, never tmux, in the generated guide.
  For terminal captures adapt `skills/capture-SKILL.md` to the build and launch commands and
  install as `.agents/skills/<project>-capture/SKILL.md`. Ignore `/captures/` and `*.rozirec`.

### tui-lipan

- For the user's tui-lipan ecosystem repos verify the sibling Git identity (`adam@tui-lipan.dev`).
  See `~/Projects/t3-tui` and `~/Projects/rozi` for examples. Set the verified stable tui-lipan
  version in workspace dependencies. Use `tui-lipan/framework.md` as the project's `framework.md`.
- Compose a shared UI kit. Put theme tokens, actions and keymap rules in its nested guide.
  Route components to `tui-lipan-app-builder` and headless rendering to `tui-lipan-visual`.
- Copy `tui-lipan/scripts/` into `scripts/`. Run `scripts/sync-tui-lipan-skills` from the project
  root to sync from `../tui-lipan`. Add `scripts/sync-tui-lipan-skills --check` to local checks
  and CI. Use `scripts/fmt --check` for formatting checks with `ui-fmt` installed.

## Pitfalls

- Point the documentation reminder at the actual user docs. The README alone can suffice.
- **Script a domain skill's source map.** A check that greps every named location catches wrong and
  stale anchors (see `tui-lipan-host` in `~/Projects/tui-lipan-desktop`). Warn, do not fail, in
  `scripts/check`: siblings move on their own.
- Pin stable upstream releases. Verify flags before documenting them. Never point probes at live
  data or document a tool that does not exist yet.
- When delegating, specify the docs to read, editable paths, checks and hand-off.

## After kickoff

Save a project memory pointing at the repo when available. For recurring kickoff problems,
use the evaluation cases in `agent-instructions` before expanding these templates.
