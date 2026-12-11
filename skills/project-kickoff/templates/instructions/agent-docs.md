# Agent docs

`AGENTS.md` files, `.agents/instructions/` and `.agents/skills/` are how one agent's knowledge
reaches the next. Agents follow every line, so each line costs time on every task: keep them
accurate, short and current. Stale guidance is worse than none.

## What goes where

| Knowledge | Home |
| --- | --- |
| Rule for every change: how we work, hazards, surfaces, checks, routing | Root `AGENTS.md`, under 100 lines |
| Invariant of one crate or directory, and how to verify changes there | That directory's `AGENTS.md`, under 60 lines |
| Policy spanning unrelated directories | `.agents/instructions/<topic>.md`, routed from the root |
| Recurring procedure, source map, verified facts, scripts | Skill in `.agents/skills/<name>/` |
| How the system works and why | `dev/` (maintainer docs) |
| A rule a tool can check | The check: types, lint, test, `scripts/check`, hook |

`CLAUDE.md` contains only `@AGENTS.md`; `.claude/skills` links to `../.agents/skills`.

## Keeping them current

- Update them in the same commit as the change that makes them wrong.
- Before adding a rule, ask whether an agent would get it wrong without it, and whether a check
  could enforce it instead. A rule missed twice becomes a check.
- When you solve something the next agent would otherwise rediscover (where a thing lives
  upstream, how to drive a flow in rozi, a pitfall), add it to the matching skill. If no skill
  fits and the task will recur, create one and route to it from `AGENTS.md`.
- When something proves wrong, fix or delete it. Do not add a correction next to the stale text.
- Record facts you verified. Mark anything inferred but unchecked, and check it when you can.

## Writing them

- Concise and imperative. One rule once; link instead of repeating. Name the command, path or
  identifier: vague rules do nothing.
- No overviews, file catalogs, generic advice, history or dates (except skill facts tied to a
  pinned revision).
- A skill's `description` says what it does and exactly when to load it. Keep `SKILL.md` under 500
  lines; detail goes to `references/`.
- `tui-lipan-*` skills are synced copies from `../tui-lipan`: change them there, then run
  `scripts/sync-tui-lipan-skills`. `scripts/check` rejects local edits.
