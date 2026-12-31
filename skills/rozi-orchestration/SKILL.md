---
name: rozi-orchestration
description: >-
  Run a job with several agents at once: your own sub-agents plus `codex`, `claude` and `agy` in
  `rozi` panes, each in its own Git worktree, sharing the hardware, with one fresh review before
  each PR. Use when the user asks to orchestrate, delegate or parallelize implementation work. Not
  for a read-only opinion (`rozi-second-opinion`) or one quick ask (`rozi`).
---

# Orchestrating agents

You plan, delegate, judge the results and open the PRs. Agents do the building. Command details
and error handling are in the `rozi` skill. Helper scripts are in `scripts/` next to this file;
use their absolute path.

## 1. Split

- Cut the work into pieces that touch different files and run those in parallel. Run a piece that
  needs another's result after it. If it doesn't split well, use one agent.
- Settle shared names, types and formats yourself before anyone starts.
- Pick who does what:
  - **Your own sub-agents**: research and small, self-contained edits.
  - **`codex`, `claude`, `agy` in panes**: whole features, long work, or another model's strengths.
    Spread work across them, since each kind shares one usage limit. At most 2–3 `agy` at once,
    and tell them not to use sub-agents.
- Every agent that edits gets its own worktree and branch, sub-agents included. Leave build output
  inside the worktree, so it is deleted along with it.

## 2. Start

Before starting a worker or reviewer, run `rozi --here agents available --format json`. For
another host or session, use the same `--remote <host> --session <name>` or `--session <name>`
for discovery and spawn. Follow the user's explicit agent and model request. Otherwise prefer
a clearly configured choice for the job. Ask when the intended launcher is ambiguous.

Pass the exact `id` from `data.agents` as `$launcher`, including any `custom:` prefix. The
session host supplies the saved arguments. Never evaluate the listed command yourself.

```bash
scripts/orchestrate.py spawn --workstream parser --branch feat/parser --base origin/main \
  --cwd <repo> --roster ~/.local/state/orchestration/<task>.json --launcher "$launcher"
```

This creates the worktree, opens the agent beside you in your session, switches your workspace to
`master` with you on the left, and prints the agent's handle. The roster file lets you pick up
again after your context is compacted. Run `git fetch` first.

- Too many panes for one workspace: add `--workspace <N>` with an empty one. It gets `grid`.
- For an explicit command or an older endpoint without `agent-launch`, replace `--launcher "$launcher"`
  with `-- <cli> <args...>`. If the requested launcher fails, ask before switching.
- Keep permissions within the user's authorization. For replies, Claude may need
  `Bash(rozi agents:*)`, agy `--mode auto`, and sandboxed Codex
  `-c sandbox_workspace_write.network_access=true`. Never add these automatically.
- Exit 2 means a startup prompt. Accept folder trust for your own worktree; leave hooks, plugins,
  MCP servers and sign-ins to the user.

Send the brief as a background command, one per agent, then carry on or end your turn:

```bash
rozi --here agents ask --target <handle> --wait --require-reply --timeout 30m --format text --stdin
```

A brief says: the goal and why, the worktree path, which files are theirs and what others are
changing, the agreed contracts, what "done" means (checks pass, docs updated, work committed), the
hardware rule below, and "don't push or open a PR; reply with what changed, what you checked and
what you're unsure about".

If the wait times out, `rozi --here agents await <request id>`; never ask twice. Exit 4 means the
agent has a question for you: answer it, then await again.

## 3. Share the hardware

Reading, editing and quick single-threaded commands need no coordination. Everything heavy goes
through one script, by every agent and by you:

```bash
scripts/heavy build <command>   # builds, test suites: may run beside other builds
scripts/heavy bench <command>   # benchmarks, profiling, timing: waits, then runs alone
```

Put its absolute path in every brief. It may wait for its turn, so run it in the background or
with a long timeout. Build before a bench, not inside it. With several agents building, limit each
one's threads (`-j`), and run only the tests that matter until the final check.

## 4. Review once, then open the PR

When a branch is finished and its checks pass, start one **fresh** agent as reviewer. Prefer the
user's configured reviewer, then a different model from the author. Dependent PRs share one review.
Use `spawn --workstream review-parser --worktree <path> --launcher "$reviewer"` and send:

```text
Review <branch> against <base> in <worktree>. Read only: don't edit, commit or push.

Goal: <what this should do and why>
Already decided: <choices and contracts not to reopen>
Already checked: <commands that passed>

Report only problems that would really hurt: the goal isn't met, wrong behaviour in normal use,
regressions, data loss, security holes. Skip style, "could also" ideas and edge cases that won't
happen in real life. Finding nothing is a good result.

For each problem, worst first:
- Where: file:line
- Problem: what goes wrong, and the realistic steps that cause it
- Proof: the code path you followed or the command you ran
- Fix: the smallest change that solves it

End with "ready" or "fix first", and anything you could not check.
```

Send the findings to the branch's author. They confirm each one against the code, fix the real
ones, say why they rejected the rest, and rerun the checks. **Don't start another review round**:
look over the fix diff yourself, then push and open the PR (text with `write-like-me`). Base a
dependent PR on the branch it needs. Never merge unless the user asks.

## 5. Clean up as you go

- Close a reviewer once its findings are settled: `rozi --here pane close --target <pane>`.
- Once a PR is open and everything is pushed, close the author's pane and remove its worktree and
  build files:
  `scripts/orchestrate.py cleanup --roster <file> --workstream parser --close-pane --cwd <repo>`.
  If it refuses because of uncommitted or ignored files, look at them
  (`git status --short --ignored`), then use `--force` if they are only build output.
- For later CI failures or PR comments, `git fetch`, then `spawn` again with the same `--branch`,
  `--base origin/<branch>` (without it you get an empty branch), and the author's own session from
  the roster's `native_session`: `claude --resume <id>`, `codex resume <id>` or
  `agy --conversation <id>`.
- When everything is done, put your workspace back with
  `rozi --here layout set --workspace <N> dwindle` and delete the roster. Close only panes you
  opened.

Finish by telling the user, briefly: the PR links, what the review found and what was fixed,
anything not checked, and decisions left for them.
