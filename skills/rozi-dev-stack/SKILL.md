---
name: rozi-dev-stack
description: >-
  Run and supervise multi-service dev stacks (API, frontend, database, watchers, live previews) in
  titled `rozi` panes with deterministic readiness gates, crash detection, and targeted log triage
  instead of opaque background shells. Use when developing full-stack apps, keeping servers or
  watchers running beside work, or showing live previews. Load the `rozi` skill too for command
  syntax.
---

# Live Dev Stacks & Log Triage with rozi

Keep long-running servers, watchers, and previews in visible, titled `rozi` panes instead of
hidden background shell calls so both you and the user can inspect and interact with them. Command
syntax is in the `rozi` skill; this covers the supervision pattern.

## 1. Pick where the stack lives

- **User should see or use it:** open titled panes on a dedicated workspace in your verified
  session with `--here`:
  ```bash
  api=$(rozi --here split --workspace 3 --title API --keep-open --cwd /abs/app \
    --format json --argv npm run dev:api | jq -r '.data.id')
  web=$(rozi --here split --workspace 3 --title Web --keep-open --cwd /abs/app \
    --format json --argv npm run dev:web | jq -r '.data.id')
  ```
- **Only you need it (e.g. for an integration test run):** start a detached session
  (`rozi sessions new stack-<task> --detach --no-resurrect`), split with `--session stack-<task>`,
  and `rozi sessions kill stack-<task>` when done.
- Always pass `--argv` (keeps shell history clean) and `--keep-open` (preserves crash output if a
  service exits immediately).

## 2. Gate on real readiness before testing

Never `sleep` after starting a service. Wait for its startup log line before sending HTTP requests
or launching tests:

```bash
rozi --here capture-pane --target "$api" --wait-for 'Listening on' --timeout 1m
rozi --here capture-pane --target "$web" --wait-for 'Local:' --timeout 1m
```

If a command runs inside a shell pane, use `send-keys --target "$id" '<cmd>' Enter --wait-for
'<ready>' --timeout 1m` (matches only new output). On `timeout` or `pane-not-running`, read the
returned screen before retrying.

## 3. Triage logs and restart cleanly

- Read only what you need: `capture-pane --target "$api" --last-output` or `--scrollback 200`
  (avoid dumping full scrollback into context).
- To restart a service launched with `--argv`, close and re-`split` (`pane close --target "$api"`).
  For a shell pane, send `send-keys --target "$api" C-c --settle 500ms --timeout 10s` before
  restarting.
- Check health across all panes at once with `rozi --here list-panes --format json` (exited panes
  report `exited (<code >)`).

## 4. Supervise without polling

- Watch crashes in the background: `rozi --here subscribe pane-exited` streams NDJSON events as
  panes exit.
- Keep your own pane's status clear during long runs:
  `rozi status working --reason 'running e2e against stack'` and `rozi status --clear` when done.
- Raise `rozi notify 'API crashed (exit 1)' --title Stack --level error` only for failures the user
  cannot already see on screen.

## 5. Show live previews politely

Never steal focus (`split --focus`) unless the user asked. In a Scrollable workspace, bring a
preview into view without moving focus via `rozi --here pane reveal --target "$web"`. For a single
preview beside the user's current pane, omit `--workspace` so it splits next to them.
