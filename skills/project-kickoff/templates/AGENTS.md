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
  widget configuration used twice belongs there. Rules: [ui.md](.agents/instructions/ui.md).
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

## Definition of done

A change is done when all of these hold, in the same commit:

1. It works end to end, and `scripts/check` passes.
2. Tests cover meaningful regression risks ([testing.md](.agents/instructions/testing.md)).
3. **User docs** (`README.md`, `docs/`) describe any behavior, key, setting or flag users can see.
4. Agent docs and skills reflect anything the next agent needs to know.
5. Visible changes are captured with rozi.
6. `dev/roadmap.md` shows the new status when a roadmap item is finished.

## Always

- <Toolchain and version.> Do not run build commands concurrently.
- Preserve changes you did not make. Never discard or overwrite someone else's work.
- Never touch the developer's live data, config or sessions; tests and probes use isolated dirs.
- Follow the boundaries in [architecture.md](.agents/instructions/architecture.md).
- <Two to five project-wide hazards. Nothing area-specific.>

## Checks

`scripts/check` runs everything CI runs. Run it before every commit. While editing, use the
narrowest command. Use `scripts/fmt` to format.

## Read before editing

| Work | Read |
| --- | --- |
| Boundaries, state, data flow | [architecture.md](.agents/instructions/architecture.md) |
| Screens, widgets, theme, keys | [ui.md](.agents/instructions/ui.md) |
| Tests and fixtures | [testing.md](.agents/instructions/testing.md) |
| Docs | [documentation.md](.agents/instructions/documentation.md) |
| Framework changes, dependencies | [framework.md](.agents/instructions/framework.md) |
| Commits, PRs, releases | [git.md](.agents/instructions/git.md) |
| This guide, instructions or skills | [agent-docs.md](.agents/instructions/agent-docs.md) |
| What to build next | [dev/roadmap.md](dev/roadmap.md) |

## Skills

Skills in `.agents/skills/` hold reusable know-how. Load the matching one before starting, and do
not rediscover what a skill already records.

| Skill | Use for |
| --- | --- |
| `<project>-capture` | Running the app in rozi, screenshots and recordings for PRs and hand-offs |
| `tui-lipan-app-builder` | Components, state, messages, props, focus, async commands |
| `tui-lipan-visual` | Headless renders and snapshot debugging |
| `<domain skill>` | <Upstream contract, source map, procedures> |

**Skills are maintained like code.** When you learn something another agent would otherwise have
to rediscover (a workflow, a gotcha, a source location, a command), add it to the skill it
belongs to in the same commit. If a skill is wrong or stale, fix it. The `tui-lipan-*` skills are
synced copies: improve them in `../tui-lipan`, then run `scripts/sync-tui-lipan-skills`.
