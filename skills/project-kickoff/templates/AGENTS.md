# <project> agent guide

<What this project delivers, who uses it and which boundaries matter.>

## Working preferences

- **Build the finished thing.** No MVPs or stubs. Choose the best design. Size alone is no
  reason to cut scope.
- **Breaking changes are welcome.** Remove obsolete paths, aliases and shims unless the project
  explicitly guarantees compatibility.
- **Fix what you touch.** Make related improvements in their own checkpoint.
- **Fix upstream.** Address shared defects where they originate. Keep project-specific policy here.
- **Commit every checkpoint.** Each step is coherent, green, conventional and signed off.
- **Document every feature, briefly.** Ship user-facing changes with their docs in the same commit.

These are defaults. If one conflicts with the task, say so and ask before departing from it.

## Protect the project

- <Name a concrete hazard and its safe alternative, such as a disposable data store.>
- Preserve unrelated changes and stage explicit paths only.

## Verify the change

Before substantial implementation, identify the intended behavior, affected contracts and how
to verify them. Reproduce regressions first when practical. Add tests only for meaningful gaps.

- <Name the entry points and environments that share behavior and how to verify each.>
- Run `scripts/check` before committing. <Give a focused command and any CI-only checks.>
- Update affected instructions, skills and references in the same commit as the change.
- Report which checks ran, what they demonstrated and what remains unverified.

## Read before editing

Before editing a file, read every `AGENTS.md` between the repository root and that file.

| Work | Read |
| --- | --- |
| Boundaries, ownership and data flow | [dev/architecture.md](dev/architecture.md) |
| Behavior changes, verification, tests or fixtures | [testing.md](.agents/instructions/testing.md) |
| Docs | [documentation.md](.agents/instructions/documentation.md) |
| Dependencies and upstream changes | [framework.md](.agents/instructions/framework.md) |
| Commits, PRs, releases | [git.md](.agents/instructions/git.md) |
| This guide, instructions or skills | [agent-docs.md](.agents/instructions/agent-docs.md) |
| What to build next | [dev/roadmap.md](dev/roadmap.md) |

## Skills

| When | Use |
| --- | --- |
| <Task that requires project-specific knowledge> | `<skill-name>` |

Without native skill support, read `.agents/skills/<skill>/SKILL.md`.
