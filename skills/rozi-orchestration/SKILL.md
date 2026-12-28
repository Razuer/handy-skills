---
name: rozi-orchestration
description: >-
  Build a large change in parallel with multiple coding agents in `rozi` using separate Git
  worktrees: splitting a plan into workstreams, writing briefs, tracking a roster, managing master
  layout, and reviewing/merging branches. Use only for multi-agent parallel implementation—not for
  read-only reviews (`rozi-second-opinion`) or a single quick ask (`rozi`).
---

# Orchestrating agents with rozi

You plan, brief, review and merge. The agents build. Command syntax, startup prompts, usage-limit
states and request details are in the `rozi` skill; this one covers running a team.

Your own context is the scarcest resource: every screen you read and every poll you make costs
tokens. Wait on background commands, read replies and hand-off files, and look at a screen only
when something fails.

## Plan

1. Split the work into **workstreams** that touch different files. Order them by dependency, not by
   importance; foundations (types, contracts) land first.
2. **Pin the contracts** between parallel workstreams up front: names of shared types and traits,
   file formats, who owns which files. Write them into the briefs.
3. Give every workstream its own **git worktree** cut from a fresh base, never a branch switch in
   the shared checkout (other agents may be using it):
   `git fetch && rozi worktrees create <branch> --base origin/<main> --format json`.
   If an in-repo worktree directory reports `unignored`, run `rozi worktrees exclude` so `git add`
   never picks up sibling checkouts. Sibling repositories are at different relative paths, so use
   **absolute paths** in briefs.
4. Give every worktree its **own build output** when the toolchain shares a mutable artifact
   directory (for example `CARGO_TARGET_DIR` for Cargo). Worktrees that share one overwrite each
   other's test binaries, and tests then quietly run another worktree's code.
5. Match the agent to the work and spread it across accounts: the strongest model for design,
   tricky code and review; a cheaper one (such as Codex) for well-scoped implementation. Agents of
   one kind share one account's usage limit.
6. Choose **where workers run**:
   - **Panes beside yours, in your own workspace** (default): launch with
     `rozi --here split --target "$ROZI_PANE"`, with that workspace in **`master`** layout so you stay
     large on the left while workers stack in columns on the right. Your workspace is the one
     holding your pane, not the one the user is looking at: without `--target`, `split` can open
     workers there, among unrelated panes. Use another `--workspace <N>` only when the user asks.
     Handles, pane marks (`Codex 2 →2 ←1`),
     hand-off light, and **Agent conversations** stay in one view.
   - **Other sessions or remote hosts**: target them with `--session <name>`,
     `--remote <host> --session <name>`, or `--peer <peer> --session <name>` (trusted peers /
     reverse peer bridges behind NAT). Outgoing conversations still appear in your session's
     **Agent conversations** view.

## Brief

Keep briefs, hand-off files, and a **`roster.json`** in one **shared orchestration directory
outside the worktrees** (not untracked inside each worktree, so workers never commit them and
`rozi worktrees remove` stays clean). The roster maps each workstream to its branch, worktree,
pane, handle, `ref`, `native_session`, and active `request_id`, so coordination survives
`/compact`, restarts, or hand-offs. Keep one shared brief for rules every agent follows, plus one
short file per workstream.

- For **local** workers, send the brief file path in the request.
- For **remote or peer** workers, local paths do not exist on their host: send briefs with
  `agents ask --stdin` (up to 64 KiB; over 4 KiB arrives as first line + `rozi agents request <ID>`)
  or `--attach <file>` (up to 16 files of 16 MiB, copied to the remote host automatically).

Include in every brief:

- Where to work (worktree path, build dir) and what not to touch (main checkout, other worktrees,
  shared files).
- The goal, the contracts it must honor, and what other agents are doing at the same time.
- What "done" means: tests, **docs and captures/screenshots when UI or user-facing behavior
  changes**, project checks green, rebased on main.
- **Reply with a self-contained summary** via `rozi agents reply` (it renders as Markdown in
  **Agent conversations** and is what your `ask --wait` receives), and write the detailed hand-off
  to `<orchestration-dir>/handoffs/<workstream>.md` (durable across session restarts).
- Never push, tag, release or touch the user's live data or rozi session. Test in a detached
  session it creates (`rozi sessions new <name> --detach --no-resurrect`).
- How to reach you mid-task: for same-session workers,
  `rozi --here agents ask --target <your handle> --wait --timeout 15m --format text -- '<question>'`.
  For cross-session or peer asks, Rozi already embeds the exact write-back command (`from_address`)
  in the delivered message.
- Mention other agents as `rozi:<handle>` (such as `rozi:codex-2`) so panes link them directly.
- For Antigravity (`agy`): **no sub-agents**. Each agy pane otherwise fans out into 4–6 of them
  and drains the shared Gemini quota in minutes. Run at most 2–3 agy panes at once.

## Delegate

Use `scripts/orchestrate.py` (relative to this skill directory) to collapse the repetitive
worktree + launch + startup-wait + roster-record steps into one call, or run the `rozi` commands
directly:

```bash
python3 scripts/orchestrate.py spawn \
  --workstream parser --branch feat/parser --base origin/main \
  --roster <orch-dir>/roster.json \
  -- codex -c sandbox_workspace_write.network_access=true
```

`spawn` creates the worktree (pass `--worktree <path>` to reuse one, `--exclude-unignored` to add
an in-repo worktree dir to `.git/info/exclude`), switches your workspace to **`master`** and
promotes your pane to master (`order: 0`), since workers open beside your pane by default (pass
`--keep-layout` to opt out, or `--workspace <N>` to put workers elsewhere), launches the CLI with
`rozi --here split --target <your pane>` (or `--session` / `--remote`), waits up to `--timeout` (`30s`) for `quiescent`,
records `pane`, `handle`, `ref`, and `native_session` in `roster.json`, and returns JSON. On
`agent-blocked` (exit 2), it also prints the captured screen so you can inspect a trust prompt
immediately.

When launching manually:
- Find your own workspace, the one listing your pane (`$ROZI_PANE`) in
  `rozi --here layout get --format json`, and switch it to **`master`** first
  (`rozi --here layout set --workspace <N> master`) and, if your pane is not already the first
  tiled pane (`order: 0` in `rozi --here layout get --format json`), promote it with
  `rozi --here pane swap --target <your-pane> --with <first-pane>`. That keeps the orchestrator
  wide on the left while workers stack cleanly on the right instead of shrinking into tiny Dwindle
  splits.
- **Launch** each local worker in its own pane, inside its worktree, with no shell in between:
  `rozi --here split --target "$ROZI_PANE" --cwd <worktree> --title <workstream> --argv <cli> <args...>`.
  Then check in `layout get` that the new pane is in your workspace before saying where it is.
  Always pass `--here` so splits target your verified session even if the user switched sessions in
  the UI; `--here` also recovers from a restarted UI, prefers the local layout controller, and
  relays splits to a remote controller over SSH. Never type the launch command into a shell pane
  with `send-keys` (it lands in shell history). Treat `not-controller` as final (a follower, guest
  or read-only controller, or older rozi holds control).

Start each CLI so it can answer requests without stopping on approvals:

| Agent | Flags and setup |
| --- | --- |
| Codex | Start it in the worktree; a Codex started elsewhere cannot write there. Its `workspace-write` sandbox blocks `rozi agents reply` (the socket counts as network): pass `-c sandbox_workspace_write.network_access=true`, or `--dangerously-bypass-approvals-and-sandbox` when the user allows it. Never press Ctrl-C twice: the second one exits Codex. (Rozi automatically strips `CODEX_CI`/`NO_COLOR` overrides when a Codex pane spawns workers.) |
| Claude Code | Needs `Bash(rozi agents:*)` allowed, or every reply waits on an approval. |
| agy | Pass `--mode auto` (when allowed) so `rozi agents reply` runs without pausing for shell approval; see the sub-agent quota rule in [Brief](#brief). |

- **One fresh agent session per workstream.** Reusing a long session for new work burns usage.
  Reuse it only for follow-ups on its own just-finished work.
- **Check startup prompts and record handles.** A new agent in a new worktree may open on a trust
  or sign-in prompt. Check each new pane one at a time with a short wait:
  `rozi --here agents wait --target <pane> --until quiescent --timeout 30s`, and handle prompts as
  the `rozi` skill says (approve folder trust only for the worktree you created; never approve
  hooks, plugins, MCP servers or sign-ins; note Claude defaults to `No, exit` and Codex's `Trust
  all and continue` runs hooks unsandboxed).
- Once ready, read each worker's **`handle`** and **`ref`** via
  `rozi --here agents get --target <pane> --format json` (or `agents list --format json`). Address
  workers by **handle** (`--target codex-2`) or `--ref '<json>'` from then on—never raw pane IDs,
  which silently hit replacement agents if one exits. Use `--ref` when a pane hosts multiple
  published conversations (`claude-rozi-sessions`, `codex-rozi-sessions`, OpenCode).
- **If you were triggered by an `agents ask`**, run
  `rozi agents reply <incoming-id> --format text --later` before ending your turn to wait on
  workers, or ending your turn will answer your caller with your terminal. If you owe more than one
  request, pass `--for <incoming-id>` on each worker ask.
- Send each workstream as **one background request** and end your turn:
  `rozi --here agents ask --target <handle> --wait --require-reply --timeout 30m --format text -- 'Read <brief> and implement it. Write your hand-off to <file> and reply with its path and a summary.'`
  Record the printed request ID with
  `python3 scripts/orchestrate.py roster update <orch-dir>/roster.json <workstream> --request-id <id> --status dispatched`.
  Use moderate timeouts (`30m`) and re-await on timeout with
  `rozi --here agents await <id> --require-reply --timeout 30m`; never ask twice. Lost IDs:
  `rozi --here agents requests --outgoing`.
- An `ask --wait` that fails with `agent-blocked` leaves the request queued: resolve a safe trust
  prompt (or wait for a usage-limit reset), then `await <id>`.

## While they work

- **Exit 4** from `ask --wait` or `await`: the worker asked you something. Read it with
  `rozi --here agents request <id>`, answer with `rozi --here agents reply <id> --format text --stdin`,
  then `rozi --here agents await <original id> --require-reply --timeout 30m` again.
- **Exit 3** (`--require-reply`): the turn ended without `agents reply`, so stdout is only its last
  message or terminal/alternate-screen capture. Read its hand-off file or
  `rozi --here agents read --target <handle> --scrollback 200` before deciding it is done.
- **Queued is normal:** requests reach a busy agent once it stops; check the screen before
  cancelling. Refresh live states into your roster with
  `python3 scripts/orchestrate.py roster refresh <orch-dir>/roster.json`, or use
  `rozi agents list --all --format json` to inspect agents across sessions and connected hosts.
- **Restarts:** an agent restart in the same pane keeps an active request open when its native
  conversation is known—resuming lets it reply to the original ID. Only a **session server
  restart** (or exit without a known conversation) drops requests; then watch with
  `rozi --here agents wait --target <pane> --until quiescent --timeout 30m`, inspect the hand-off
  or branch, and send a fresh request if needed.
- **Usage limits:** `wait`, `ask --wait` and `await` fail fast with `agent-blocked` naming the
  reset time. Rozi lifts the limit automatically at reset and delivers **queued** requests; only an
  **active** request that hit the limit mid-turn needs a follow-up ask or `agents prompt` after
  reset—or reassign the work to an agent on another account.
- **Broadcasts and steering:** send non-blocking updates ("main moved, rebase") with
  `ask --no-reply`; Rozi batches waiting messages into one turn and auto-delivers them mid-turn
  after five minutes on agents with `follow_ups` (Claude Code, Codex, Antigravity). Add `--now` to
  steer immediately mid-turn (refused with `agent-blocked` during a dialog, or `conflict` while
  typing or after four mid-turn requests). Send logs or screenshots with `--attach <file>`, long
  text with `--stdin`, and cross-session follow-ups with `--follows <id>`.

## Review and merge

For each hand-off, before merging:

1. Branch is based on current main, worktree clean, the project's full check passes **in an
   isolated build directory** (when the toolchain shares mutable build state).
2. Read the diff for rule breaks the agent may have missed (dependency placement, module
   boundaries, stale versions, stubs).
3. **Read the docs diff** against the project's documentation rules, not only the code.
4. **Inspect visual captures/screenshots yourself** when UI or user-facing output changed. Ask for
   live checks where automated tests cannot reach.
5. Fast-forward merge to keep main linear and green. Land small foundation commits early
   (cherry-pick) when others depend on them.
6. Send follow-up fixes back to the same agent (same handle/conversation); give new work to a fresh
   session. Hand a large review to a fresh reviewer agent rather than reading every line yourself.

## Keep or close panes

The author of a piece of work is the cheapest agent to fix it: it knows the code and its own
choices. Review findings, CI failures, conflicts and PR comments come back after the hand-off, so
keep its pane until the work has **merged** (or been dropped). A reviewer that may recheck stays
too.

- Close a pane only when its work merged or was abandoned and nothing it built is under review.
- If a pane must go earlier, record its `native_session` first via
  `rozi --here agents get --target <handle> --format json`, and resume it in the same worktree
  later instead of briefing a fresh agent from scratch:
  - Claude Code: `claude --resume <session>` (or `claude attach <short_session>` if still running
    in the background)
  - Codex: `codex resume <session>` (or `codex resume --no-daemon <session>` when relying on
    startup hooks)
  - Antigravity: `agy --conversation <session>`

Before removing a merged worktree, save anything uncommitted worth keeping and remove any leftover
untracked files inside the worktree (`rozi worktrees remove` skips standard build/cache dirs like
`target/` and `node_modules/`, not custom files). Then run:

```bash
python3 scripts/orchestrate.py cleanup --roster <orch-dir>/roster.json --workstream parser --close-pane
```

`cleanup` automatically unlocks **stale** locks (and refuses live locks unless `--unlock-live` is
passed), optionally closes the recorded pane, removes the worktree with `--delete-branch local`,
and marks the roster entry `cleaned`. If cleaning up manually, inspect `lock` in
`rozi worktrees list --format json`, run `rozi worktrees unlock <checkout>` for stale/unused locks
first (`rozi worktrees remove` refuses every locked checkout), then run
`rozi worktrees remove <branch> --delete-branch local`.

Leave releases, pushes and PRs to the user unless they ask.

## Report

Mention agents as `rozi:<handle>` and cite key request IDs (`rq_…`) so the user can Ctrl+click
straight to panes or **Agent conversations**. Report what landed, what is running, what was not
verified, and which decisions are theirs. Keep a running list of polish items for a final
integration pass by a fresh agent.
