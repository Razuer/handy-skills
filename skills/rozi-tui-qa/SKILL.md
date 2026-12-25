---
name: rozi-tui-qa
description: >-
  Headlessly test, verify, screenshot, or record any TUI, REPL, or interactive CLI inside an
  isolated `rozi` session using deterministic waits, `--render spans`, `--render png`, and
  `record` exports. Use when testing terminal UIs, checking colors/layout/cursor, reproducing
  interactive bugs, or capturing terminal PNGs, videos, or casts for PRs. Load the `rozi` skill
  too for command syntax.
---

# TUI & CLI Visual QA with rozi

Use a detached `rozi` session as a reproducible terminal lab for any TUI or interactive CLI.
Command syntax is in the `rozi` skill; this covers the verification workflow.

## 1. Isolate in a detached session

Never test inside the user's workspaces. Start a disposable session with `--no-resurrect` and an
explicit `--size` so geometry never depends on the user's window:

```bash
rozi sessions new qa-<task> --detach --no-resurrect
pane=$(rozi --session qa-<task> split --size 120x36 --cwd /abs/project \
  --format json --argv /abs/project/target/debug/app | jq -r '.data.id')
```

Always kill the session when finished (`rozi sessions kill qa-<task>`), including on failure
(`trap`). To test a different viewport size, open another pane with `--size` rather than resizing
a live UI.

## 2. Drive deterministically (never `sleep`)

Wait on real terminal output or settle instead of sleeping between inputs:

```bash
rozi --session qa-<task> capture-pane --target "$pane" --wait-for 'Ready' --timeout 30s
rozi --session qa-<task> send-keys --target "$pane" Down Enter --wait-for 'Selected' --timeout 10s
rozi --session qa-<task> send-mouse --target "$pane" click 12 4 --button left --settle 400ms --timeout 10s
```

- `send-keys` / `send-mouse` waits match **only new output** after the input; `capture-pane
  --wait-for` also accepts text already on screen.
- Prefer `--wait-for` with a concrete string the app draws; use `--settle` when none exists.
- On timeout or exit, read the returned screen before retrying.

## 3. Pick the cheapest render that answers the question

| Need | Command |
| --- | --- |
| Text content or menu items | `capture-pane --target "$pane" --format text` |
| Exact colors, bold/underline, selection, cursor position/shape | `capture-pane --target "$pane" --render spans --format text` (compact JSON, no image tokens) |
| Visual layout, borders, themes, inline graphics, or PR evidence | `capture-pane --target "$pane" --render png --scale 2 --output /abs/shot.png` |

Use `--scale 1` for quick self-checks and `--scale 2` for human/PR screenshots. Inspect every PNG
yourself before reporting it, and scrub personal paths or hostnames before attaching to a PR.

## 4. Record multi-step flows and animations

Record when timing, transitions, or a sequence of interactions matters:

```bash
rec=$(rozi --session qa-<task> record start --target "$pane" --max-fps 60 --format json | jq -r '.data.path')
rozi --session qa-<task> record mark "open-dialog" --target "$pane"
# ... send-keys / send-mouse steps ...
rozi --session qa-<task> record stop --target "$pane"

# Playable asciinema cast:
rozi record export "$rec" --to cast /abs/demo.cast

# Fixed-canvas PNG frames + variable-duration video:
rozi record export "$rec" --to video-frames /abs/frames --scale 2
ffmpeg -y -f concat -safe 0 -i /abs/frames/frames.ffconcat -pix_fmt yuv420p /abs/demo.mp4
```

Use `--to video-frames` (not `png-frames`) for video: it pads frames to a fixed canvas across
resizes and writes `frames.ffconcat` with exact frame durations—never assume a constant FPS.
