# <project> agent guide

<One paragraph: what the project is, what it builds on, and what owns what.>

## How we work

- **Build the finished thing.** No MVPs, stubs or "good enough for now". Pick the best available
  design, even when it is more work. Size is not a reason to cut a corner: with agents, large work
  is cheap.
- **Breaking changes are welcome.** There is no backward compatibility to keep. Rename, reshape and
  delete freely; never leave aliases, shims or deprecated paths.
- **Fix what you touch.** If you notice related work that would improve the repository (a bad
  name, a duplicated helper, a stale doc, a missing abstraction), do it now, in its own commit.
- **Fix upstream, not here.** If tui-lipan (or rozi) is missing something worth having in a
  framework, or has a bug, change it there. Never write a local workaround. Rules:
  [framework.md](.agents/instructions/framework.md).
- **Never duplicate UI code.** Screens compose the configured widgets in the app's `ui` kit; a
  widget configuration used twice belongs there.
- **Commit every checkpoint.** A checkpoint is a coherent, green step. Rules:
  [git.md](.agents/instructions/git.md).
- **Show visual changes.** Any change a user can see is captured with rozi and attached to the PR or
  the hand-off. Use the `<project>-capture` skill.
- **Drive terminals with rozi.** Use rozi for manual tests, visual checks, previews and recordings.
  Do not use tmux, screen or ad-hoc PTY scripts.
- **Cover meaningful test gaps.** Name a realistic production defect worth fixing and add the
  smallest test or assertion that would catch it if existing coverage falls short.
  See [testing.md](.agents/instructions/testing.md).
- **Document every feature, briefly.** A change users can see or configure ships with its user docs
  in the same commit. Keep them short and skip the obvious. Rules:
  [documentation.md](.agents/instructions/documentation.md).

These are defaults. When one fights the task, say so and ask before breaking it.

## Ways to hurt yourself

1. **Touching live data.** <The developer's real config, state, sessions or server.> Tests and
   probes use isolated dirs; copy data in, never point at it.
2. **Overwriting others' work.** Preserve changes you did not make; stage explicit paths only.
3. **Concurrent builds.** <Toolchain and version.> Never run two build commands at once.
4. <Project hazard, why it bites here, and the safe alternative.>

## Hit every surface

The most common defect is a change that works on the path you tested and nowhere else. Before
calling work done, say which of these applied:

- **Entry points.** <Keys, commands, menus, CLI flags, config.>
- **<Platforms, modes or clients.>** <Where each lives.>
- **Docs.** The user page for the area, per [documentation.md](.agents/instructions/documentation.md).

## Definition of done

A change is done when all of these hold, in the same commit:

1. It works end to end, and `scripts/check` passes.
2. Tests cover meaningful regression risks ([testing.md](.agents/instructions/testing.md)).
3. **User docs** (`README.md`, `docs/`) describe any behavior, key, setting or flag users can see.
4. Agent docs and skills reflect anything the next agent needs to know.
5. Visible changes are captured with rozi.
6. `dev/roadmap.md` shows the new status when a roadmap item is finished.

Report the checks you ran and their results, and name anything you could not verify.

## Checks

`scripts/check` runs everything CI runs. Run it before every commit. While editing, use the
narrowest command (`<one-test command>`). Use `scripts/fmt` to format.

## Read before editing

Before editing a file, read every `AGENTS.md` between the repository root and that file: each
crate's carries its invariants.

| Work | Read |
| --- | --- |
| Layers, ownership, data flow and why | [dev/architecture.md](dev/architecture.md) |
| Tests and fixtures | [testing.md](.agents/instructions/testing.md) |
| Docs | [documentation.md](.agents/instructions/documentation.md) |
| Framework changes, dependencies | [framework.md](.agents/instructions/framework.md) |
| Commits, PRs, releases | [git.md](.agents/instructions/git.md) |
| This guide, instructions or skills | [agent-docs.md](.agents/instructions/agent-docs.md) |
| What to build next | [dev/roadmap.md](dev/roadmap.md) |

## Skills

| When | Use |
| --- | --- |
| Running the app, screenshots and recordings | `<project>-capture` |
| Components, state, messages, props, focus, async commands | `tui-lipan-app-builder` |
| Headless renders and snapshot debugging | `tui-lipan-visual` |
| <Condition touching the upstream contract> | `<domain skill>` |

Without native skill support, read `.agents/skills/<skill>/SKILL.md`. When you learn something the
next agent would otherwise rediscover, add it to the matching skill in the same commit. The
`tui-lipan-*` skills are synced copies: improve them in `../tui-lipan`, then run
`scripts/sync-tui-lipan-skills`.
