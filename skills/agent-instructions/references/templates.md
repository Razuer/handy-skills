# Templates

Replace every `<placeholder>`, delete sections that do not apply, and verify every command.

## Root AGENTS.md

````markdown
# <Project>

<One or two sentences: what it is, who uses it.>

## Never compromise

- <Property users depend on, e.g. "Sessions survive a client crash.">

## Ways to hurt yourself

1. **<Action>.** <Why it is dangerous here.> <The safe alternative, concretely.>

## Hit every surface

The most common defect here is a change that works on the path you tested and nowhere else. Before
calling work done, say which of these applied:

- **<Surface>.** <Where it lives.>

## Commands

- `scripts/check`: everything CI runs. Run it before handing off.
- `<one-test command>`: iterate on one test.
- Do not <expensive or conflicting command>.

## Read before editing

Before editing a file, read every `AGENTS.md` between the repository root and that file.

| When you touch | Read |
| --- | --- |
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

Report the checks you ran and their results, and name anything you could not verify. These rules
are defaults: when one fights the task, say so and ask before breaking it.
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

- `<command>` covers this directory. <What a change here must add, e.g. a split-input case.>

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
