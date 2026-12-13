---
name: rozi-orchestration
description: >-
  Orchestrate several coding agents in rozi panes to build a large piece of work in parallel:
  splitting it into workstreams, worktrees, briefs, delegating with `rozi agents ask`, handling
  questions and hand-offs, reviewing and merging. Use when the user asks you to coordinate, delegate
  to, or run other agents (Claude Code, Codex, Antigravity...) in rozi, or to implement a plan or
  roadmap with several agents. Load the `rozi` skill too for command syntax.
---

# Orchestrating agents with rozi

You plan, brief, review and merge. The agents build. Command syntax, startup prompts, usage-limit
states and request details are in the `rozi` skill; this one covers running a team.

Your own context is the scarcest resource: every screen you read and every poll you make costs
tokens. Wait on background commands, read hand-off files, and look at a screen only when something
fails.

## Plan

1. Split the work into **workstreams** that touch different files. Order them by dependency, not by
   importance; foundations (types, contracts) land first.
2. **Pin the contracts** between parallel workstreams up front: names of shared types and traits,
   file formats, who owns which files. Write them into the briefs.
3. Give every workstream its own **git worktree** cut from a fresh base, never a branch switch in
   the shared checkout (other agents may be using it):
   `git fetch && rozi worktrees create <branch> --base origin/<main> --format json`.
   Sibling repositories are then at different relative paths, so use **absolute paths** in briefs.
4. Give every worktree its **own build output** (for Cargo, its own `CARGO_TARGET_DIR`). Worktrees
   that share one overwrite each other's test binaries, and tests then quietly run another
   worktree's code.
5. Match the agent to the work and spread it across accounts: the strongest model for design,
   tricky code and review; a cheaper one (such as Codex) for well-scoped implementation. Agents of
   one kind share one account's usage limit.

## Brief

Write briefs to files and send the agent the path. Keep one shared brief for the rules every agent
follows, plus one short file per workstream:

- Where to work (worktree path, build dir) and what not to touch (main checkout, other worktrees,
  shared files).
- The goal, the contracts it must honor, and what other agents are doing at the same time.
- What "done" means: tests, **docs and committed screenshots**, checks green, rebased on main.
- Write the **hand-off to a file** (`<worktree>/HANDOFF.md`, uncommitted) and reply with its path
  and a summary. A screen scrolls away and `agents response` is often empty; a file survives.
- Never push, tag, release or touch the user's live data or rozi session. Test in a detached
  session it creates (`--no-resurrect`).
- How to reach you: `rozi agents ask --target <your pane> --format text -- '<question>'`, and to
  answer with `rozi agents reply`.
- For Antigravity (`agy`): **no sub-agents**. Each agy pane otherwise fans out into 4-6 of them
  and drains the shared Gemini quota in minutes. Run at most 2-3 agy panes at once.

## Delegate

**Launch** each agent in its own pane, inside its worktree, with no shell in between:
`rozi split --cwd <worktree> --argv <cli> <args...>`. Never type the launch command into a shell
pane with `send-keys`: it lands in the user's shell history. If `split` says not-controller, your
`ROZI_SOCKET` may be stale after a UI restart: pass `--socket` with the live UI socket.

Start each CLI so it can answer requests without stopping on approvals:

| Agent | Flags and setup |
| --- | --- |
| Codex | Start it in the worktree; a Codex started elsewhere cannot write there. Its `workspace-write` sandbox blocks `rozi agents reply` (the socket counts as network): pass `-c sandbox_workspace_write.network_access=true`, or `--dangerously-bypass-approvals-and-sandbox` when the user allows it. Never press Ctrl-C twice: the second one exits Codex. |
| Claude Code | Needs `Bash(rozi agents:*)` allowed, or every reply waits on an approval. |
| agy | See the sub-agent rule in [Brief](#brief). |

- **One fresh agent session per workstream.** Reusing a long session for new work burns usage. Reuse
  it only for follow-ups on its own just-finished work. Prefer a fresh agent with a written brief
  over resuming an old one whose context is not really needed.
- A new agent, most often in a new worktree, may open on a trust or sign-in prompt. **Check each new
  pane** with a short wait, one at a time: `rozi agents wait --target <pane> --until quiescent
  --timeout 30s`, and handle a prompt as the `rozi` skill says. Accept only trust in the worktree
  you created; leave sign-ins and reviews of hooks, plugins or MCP servers to the user.
- Send each workstream as **one background request** and end your turn:
  `rozi agents ask --target <pane> --wait --require-reply --timeout 120m --format text -- 'Read <brief> and do it. Write your hand-off to <file> and reply with its path and a summary.'`
  On timeout, `rozi agents await <id> --timeout 120m` again; never ask twice. Lost ids:
  `rozi agents requests --outgoing`.
- An `ask --wait` that fails with `agent-blocked` is still queued: answer the prompt, then `await`
  its id.

## While they work

- **Exit 4** from a background `ask --wait` or `await`: the agent asked you something. Read it with
  `rozi agents request <id>`, answer with `rozi agents reply <id> --format text --stdin`, then
  `rozi agents await <original id>` again.
- **Exit 3** (`--require-reply`): the turn ended without a reply, so stdout is only its last
  message or screen. Read its hand-off file or `rozi agents read --target <pane> --scrollback 200`
  before deciding it is done.
- Requests reach a busy agent only when it stops; `queued` with "the agent is working" is normal.
  **Do not cancel** a request just because it looks stuck: check the agent's screen first.
- If a request is lost (agent restarted), watch the pane instead:
  `rozi agents wait --target <pane> --until quiescent --timeout 120m`, then read its hand-off,
  screen or branch, and ask for the reply as a new request.
- **Usage limits** keep the agent's context and its queued request. When the limit resets, send
  "the limit has reset, continue where you left off" (`agents prompt --allow-working` if needed),
  or give the work to another agent if it cannot wait.
- **Broadcast** news that affects others ("main moved, rebase") with `ask --no-reply`; it needs no
  answer and waits for the agent's turn to end. Add `--now` for an addendum the agent must see
  mid-turn. Send logs or screenshots with `--attach <file>`, long text with `--stdin`.

## Review and merge

For each hand-off, before merging:

1. Branch is based on current main, worktree clean, the project's full check passes **in a build
   dir no other worktree uses**.
2. Read the diff for rule breaks the agent may have missed (dependency placement, layer
   boundaries, stale versions, stubs).
3. **Read the docs diff** against the project's documentation rules, not only the code.
4. **Look at the screenshots yourself.** Ask for live checks where tests cannot reach.
5. Fast-forward merge to keep main linear and green. Land small foundation commits early
   (cherry-pick) when others depend on them.
6. Send follow-up fixes back to the same agent; give new work to a fresh session. Hand a large
   review to a fresh reviewer agent rather than reading every line yourself.

## Keep or close panes

The author of a piece of work is the cheapest agent to fix it: it knows the code and its own
choices. Review findings, CI failures, conflicts and PR comments come back after the hand-off, so
keep its pane until the work has **merged** (or been dropped). A reviewer that may recheck stays too.

- Close a pane only when its work merged or was abandoned and nothing it built is under review.
- If a pane must go earlier, record its conversation first: `rozi agents get --target <pane>
  --format json` gives `native_session`. Resume it in the same worktree, such as `rozi split
  --cwd <worktree> --argv claude --resume <session>` or `codex resume <session>`, instead of
  briefing a fresh agent from scratch.

Before removing a merged worktree (`rozi worktrees remove <branch> --delete-branch local`), keep
anything worth having that is not committed, such as the hand-off and ignored captures. Leave
releases, pushes and PRs to the user unless they ask.

## Report

Tell the user what landed, what is running, what was not verified, and which decisions are theirs.
Keep a running list of polish items for a final integration pass by a fresh agent.
