# Templates

Replace every `<placeholder>` and verify commands and links. For a single tool, keep the relevant
hazard, commands and completion criteria. Omit routing tables without destinations.

## Root AGENTS.md

````markdown
# <Project>

<One or two sentences: what it is, who uses it.>

## Never compromise

- <Property consumers depend on and how to verify it, e.g. "An invalid input leaves
  existing data unchanged. Compare the stored values before and after the operation.">

## Ways to hurt yourself

1. **<Action>.** <Why it is dangerous here.> <The safe alternative, concretely.>

## Hit every surface

The most common defect here is a change that works on the path you tested and nowhere else. Before
calling work done, say which of these applied:

- **<Surface>.** <Where it lives.>

## Commands

- `<local check command>` covers <checks shared with CI>. <Name any CI-only checks.>
- `<focused check command>` verifies <one behavior or artifact>.
- Do not <expensive or conflicting command>.

## Read before editing

Before editing a file, read every `AGENTS.md` between the repository root and that file.

| When you touch | Read |
| --- | --- |
| Behavior changes, verification, tests or fixtures | [Testing](.agents/instructions/testing.md) |
| <area or kind of change> | [<file>](<path>) |

## Skills

| When | Use |
| --- | --- |
| <condition> | `<skill>` |

Without native skill support, read `.agents/skills/<skill>/SKILL.md`.

## Done

Check whether your change makes any agent instructions, project skills or their references
inaccurate. Update affected guidance in the same commit. Remove obsolete rules and link to
one canonical source for each rule.

Report which checks ran, what they demonstrated and what remains unverified. If a rule conflicts
with the task, say so and ask before departing from it.
````

## CLAUDE.md

```markdown
@AGENTS.md
```

## Nested AGENTS.md

````markdown
# <path>

## Invariants

- <What must stay true, and the observable failure when it does not.>

## Verify

- `<command>` checks <observable outcome, e.g. splitting input across reads preserves output>.

See <maintainer doc> for the design.
````

## Cross-cutting instruction file

````markdown
# <Topic>

Applies when <condition the root routes on>.

- <Imperative rule naming the command, path or identifier.>
````

## Skill

````markdown
---
name: <dir-name>
description: >-
  <What it does.> Use when <exact triggers: tasks, file types, words the user says>.
---

# <Title>

<When this applies, in one or two sentences.>

## Steps

1. <Concrete step with the real command.>

## Facts

- <Verified fact, with its source path.> Mark anything unverified.

## Pitfalls

- <What went wrong before, and the fix.>
````

## Path-scoped Claude rule (only for a cross-cutting rule that must load automatically)

````markdown
---
paths:
  - "<glob>"
---

Read `<instruction file>` before changing <what>.
````
