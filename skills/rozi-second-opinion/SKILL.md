---
name: rozi-second-opinion
description: >-
  Get a fast, read-only code review, plan critique, or debugging second opinion from another coding
  agent in `rozi` without creating Git worktrees. Use when you want another model to challenge a
  diff, log, or design in Agent conversations—not for parallel editing workstreams
  (`rozi-orchestration`).
---

# Cross-Agent Second Opinion with rozi

Use another coding agent in `rozi` for a fast adversarial review, design check, or bug hunt in the
current checkout—no worktrees, no brief files on disk, no merging. Switch to `rozi-orchestration`
if the other agent needs to edit files in parallel. Command syntax is in the `rozi` skill.

## 1. Pick or spawn a read-only reviewer

- **Existing agent:** inspect `rozi --here agents list --format json` (or `rozi agents list --all
  --format json` across sessions/hosts). Prompt an agent the user is already running **only** when
  the user explicitly asked to reuse it.
- **Fresh transient reviewer (default):** spawn in the current checkout beside your own pane with
  `--here` and `--target "$ROZI_PANE"`, wait for startup, and record its **handle**. Without
  `--target` the pane can open in whichever workspace the user is looking at. Use another
  `--workspace <N>` (instead of `--target`) only when the user asks:
  ```bash
  pane=$(rozi --here split --target "$ROZI_PANE" --cwd /abs/repo --title Review \
    --format json --argv codex -c sandbox_workspace_write.network_access=true | jq -r '.data.id')
  rozi --here agents wait --target "$pane" --until quiescent --timeout 30s
  handle=$(rozi --here agents get --target "$pane" --format json | jq -r '.data.handle')
  ```
- Startup flags so `rozi agents reply` does not block:
  - **Codex:** `-c sandbox_workspace_write.network_access=true` (never `C-c` twice).
  - **Claude Code:** `Bash(rozi agents:*)` allowed.
  - **Antigravity (`agy`):** `--mode auto` (and instruct: no sub-agents).
- If `wait` fails with `agent-blocked`, capture the screen and approve only a folder-trust prompt
  for the repo the user asked you to work in (never hooks, plugins, MCP servers, or sign-ins).

## 2. Ask with focused artifacts (read-only)

Ship diffs, logs, or screenshots with `--attach` (or pipe long context with `--stdin`, up to
64 KiB) so the prompt stays concise and works across `--remote`/`--peer` too:

```bash
git diff > /tmp/review.diff
rozi --here agents ask --target "$handle" --wait --require-reply --timeout 15m --format text \
  --attach /tmp/review.diff -- \
  'Read-only review: do not edit files or git state. Inspect the attached diff for bugs, edge cases, and regressions, and reply with concrete file:line findings.'
```

- Run `ask --wait` as a background command so you can keep working or end your turn cleanly.
- If the reviewer asks a question (exit 4), read with `agents request <id>`, answer with
  `agents reply <id> --format text --stdin`, and `agents await <orig-id> --require-reply --timeout 15m`.
- On exit 3 (`--require-reply`), check `agents read --target "$handle" --scrollback 200` before
  treating the turn as answered.

## 3. Iterate in one thread, then close

- Follow up by asking the same `<handle>` again—Rozi keeps the exchange in one **Agent
  conversations** thread (pass `--follows <id>` across sessions or hosts).
- When reporting back to the user, name the reviewer as `rozi:<handle>` and cite the `rq_…` ID so
  they can Ctrl+click directly to **Agent conversations**.
- Close any transient reviewer pane you spawned once the review is done:
  `rozi --here pane close --target "$pane"`.
