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
- **Fresh transient reviewer (default):** run `rozi --here agents available --format json`.
  Honor the user's requested agent and model. Otherwise prefer their configured reviewer. Ask if
  the choice is ambiguous. Set `$reviewer` to the exact `id` from `data.agents` (including
  `custom:` when present). Let rozi apply the configured arguments without evaluating a command.
- Open it beside your pane with `--target "$ROZI_PANE"` so it stays in your workspace. Use
  `--workspace <N>` instead only when asked. Wait for startup and record its **handle**.
  ```bash
  pane=$(rozi --here agents launch "$reviewer" --target "$ROZI_PANE" --cwd /abs/repo \
    --title Review --format json | jq -er '.data.id') &&
  rozi --here agents wait --target "$pane" --until quiescent --timeout 30s &&
  handle=$(rozi --here agents get --target "$pane" --format json | jq -er '.data.handle')
  ```
- For an explicit command or an older endpoint without `agent-launch`, use `rozi --here split`
  with the same placement flags and `--argv <cli> <args...>`. If the requested launcher fails, ask
  before switching. Only use the following reply permissions when the user allows them.
  - **Codex:** `-c sandbox_workspace_write.network_access=true` (never `C-c` twice).
  - **Claude Code:** `Bash(rozi agents:*)` allowed.
  - **Antigravity (`agy`):** `--mode auto` (and instruct: no sub-agents).
- If `wait` fails with `agent-blocked`, capture the screen and approve only a folder-trust prompt
  for the repo the user asked you to work in (never hooks, plugins, MCP servers, or sign-ins).

## 2. Ask with focused artifacts (read-only)

Ship diffs, logs, or screenshots with `--attach` (or pipe long context with `--stdin`, up to
64 KiB) so the prompt stays concise and works across `--remote`/`--peer` too:

```bash
diff=$(mktemp --suffix .diff) && git diff > "$diff"   # add the base branch to include its commits
rozi --here agents ask --target "$handle" --wait --require-reply --timeout 15m --format text \
  --attach "$diff" --stdin <<'EOT'
Read-only review of the attached diff: don't edit files or git state.
Goal: <what the change should do and why>
Report only problems that would really hurt: the goal isn't met, wrong behaviour in normal use,
regressions, data loss, security holes. Skip style, "could also" ideas and edge cases that won't
happen in real life. Finding nothing is a good result.
For each problem, worst first: file:line, what goes wrong and when, your proof, the smallest fix.
EOT
```

For a plan, log or bug hunt, keep the same shape and change what you ask for. Check each finding
against the code before acting on it, and don't ask for a second round just to be sure.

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
