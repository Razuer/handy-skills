---
name: rozi-remote
description: >-
  Work on remote machines through `rozi` without raw `ssh` subshells: control remote sessions
  (`--remote <host> --session <name>`), manage remote Git worktrees, forward remote ports onto
  `127.0.0.1`, and collaborate with agents across hosts via `--peer` and `--attach`. Use when
  building, debugging, forwarding services, or delegating to agents on another machine with
  `rozi`. Load the `rozi` skill too for command syntax.
---

# Remote Development & Peer Agents with rozi

Drive remote sessions, worktrees, tunnels, and agents directly through `rozi` instead of wrapping
one-shot `ssh` commands (which drop PTYs, background servers, and login `PATH`). Command syntax is
in the `rozi` skill; this covers cross-machine patterns and traps.

## 1. Control remote sessions directly

Always pair `--remote <host>` with `--session <name>` for control commands (`--remote` without
`--session` is refused because control commands never address the far host's UI):

```bash
rozi sessions list --remote workbox --format json
rozi sessions new build --detach --no-resurrect --remote workbox --cwd '~/src/app'
rozi --remote workbox --session build split --cwd '~/src/app' --argv cargo test
rozi --remote workbox --session build capture-pane --target 1 --scrollback 200
```

- Rozi shares one SSH connection per host and loads the remote login shell's `PATH`.
- **Quote `~` and relative paths** (`'~/src/app'`) so your local shell does not expand them; paths
  resolve on the remote host.
- Kill disposable remote sessions when done: `rozi sessions kill build --remote workbox`.

## 2. Manage remote Git worktrees

Put `--remote <host>` before `worktrees`, and quote remote paths:

```bash
rozi --remote workbox worktrees list --cwd '~/src/app' --format json
rozi --remote workbox worktrees create feat/fix --base origin/main --cwd '~/src/app' --format json
rozi --remote workbox worktrees remove feat/fix --cwd '~/src/app' --delete-branch local
```

`worktrees remove` refuses locked checkouts (even stale locks); inspect `lock` in `list` JSON and
run `rozi --remote workbox worktrees unlock <checkout> --cwd '~/src/app'` for stale locks first.

## 3. Forward remote services to `127.0.0.1`

After starting a web app, API, or debugger on the remote host, expose it locally through the
running UI's SSH tunnel instead of opening a separate `ssh -L`:

```bash
rozi ports forward 3000 --remote workbox                   # reuses 3000 when free
rozi ports forward 8080 --remote workbox --local-port 9080 # explicit local port
rozi ports list --format json
rozi ports close 3000 --remote workbox
```

Forwards belong to the client for that host, survive session switches, and close on disconnect.

## 4. Talk to agents across machines

- **One-way (over SSH):**
  `rozi --remote workbox --session dev agents ask --target codex-1 --wait --timeout 30m --format text --attach /local/log.txt -- 'Diagnose the failure in the attached log.'`
- **Bidirectional / behind NAT (trusted peer or reverse peer bridge):**
  `rozi --peer laptop --session dev agents ask --target claude-1 --wait --timeout 30m --format text -- 'Tests passed on workbox.'`
  Requires `[remote] identity` and `[remote.peers.*]` (manageable from **Agent peers…**). The
  reverse bridge allows only agent discovery and `ask`/`await`/`request`/`cancel`/`--attach`.
- **Never paste local file paths into remote prompts**—they do not exist on the other host. Send
  files with `--attach <file>` (uploaded automatically, up to 16 files of 16 MiB) or pipe long text
  with `--stdin` (up to 64 KiB).

## 5. What crosses SSH (and what does not)

- **Crosses SSH:** `rozi --here split` and layout writes from a remote pane relay to the
  controlling window on your laptop; `--attach` uploads files; OSC 52 writes to local clipboard.
- **Does not cross SSH:** input-lock authority (blocked sends return `unsupported`), local file
  paths, and UI-only commands (`focus`, `capture-ui`, `pick`, `prompt`, `ports`).
