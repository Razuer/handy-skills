---
name: chatgpt-pr-review
description: Have ChatGPT review GitHub pull requests in the user's real browser through the browse extension - one chat per PR inside a pinned ChatGPT project, wait for every answer, report one list of findings and verdicts, keep tabs with findings open and re-review them in the same chat after fixes. Use when the user asks to review PRs with ChatGPT, "send PRs to ChatGPT", review all open PRs, or ask ChatGPT to re-review after fixes.
---

# chatgpt-pr-review

ChatGPT (chatgpt.com, the user's logged-in Chromium) reviews PRs; you drive it with
the `browse` MCP tools (`mcp__browse__execute`, `mcp__browse__tabs`, `mcp__browse__status`).
Not terminal-browser: that is the `chatgpt-browser` skill.

## Projects

| Repo | ChatGPT project | Project URL |
| --- | --- | --- |
| tui-lipan/tui-lipan | TUI-lipan | https://chatgpt.com/g/g-p-69a2f3e15f848191b7bc7a9baa326ba5/project |

For another repo, find the project in the sidebar's pinned list (`snapshot({within: "nav", find: "<name>"})`),
open it, and add its `/g/g-p-…/project` URL here.

## UI facts (Polish UI)

- Composer: `[contenteditable=true][role=textbox]` (`#prompt-textarea` does not exist). Its label is
  "Nowy czat w projekcie <name>" on the project page, "Zapytaj ChatGPT" in a chat.
- Send: `button[aria-label='Wyślij']`. After sending, the URL becomes `…/c/<id>`; it starts as
  `c/local-chatgpt%3A…` and becomes the real id a few seconds later. Read the URL after the answer.
- Answers start after the text `ChatGPT powiedział:` in `main.innerText`; take the last one.
  Strip the trailing `ChatGPT może popełniać błędy…` and feedback prompts ("Czy podoba Ci się…").
- **Done = the stop button in the composer is hidden AND the newest answer is unchanged across
  3 polls 5 s apart.** `button[aria-label*="Zatrzymaj"]` stays in the DOM after the answer; only
  `offsetParent !== null` tells it is visible. Never wait on `[data-testid=stop-button]`,
  `[data-message-author-role]` or `<article>`: this UI has none of them.
- On a follow-up, the answer must also differ from the answer read before sending.
- A sidebar "new chat in project" button is hover-only; open the project URL instead.
- Reviews take 15 s to several minutes. Long polling in one `execute` gets moved to the
  background; give it `timeoutMs: 0` and wait for the notification.

## Prompts

Review:

```
Please review https://github.com/<repo>/pull/<n>

Focus only on real issues that would plausibly happen in practice, not unlikely edge cases.
Start your reply with a line `FINDINGS: <count>`. For each finding give severity (P1-P3), file and
line, what goes wrong, and a suggested fix. If there are no real issues, say so plainly. End with
a one-line verdict: merge, merge after fixes, or needs rework.
```

Re-review (same chat, after fixes are pushed):

```
I pushed fixes to https://github.com/<repo>/pull/<n> (<short sha>):
- <finding 1>: <what changed, where, test added>
- <finding 2>: <...>
Please re-review the updated PR: confirm each finding is resolved and look for new real issues.
Same format: `FINDINGS: <count>` first, verdict last.
```

## Workflow

1. `mcp__browse__status`. If not connected, give the user `nextStep` and stop.
2. List PRs: `gh pr list --repo <repo> --state open --json number,title,isDraft`. Review all open
   PRs unless the user names some; mark drafts in the report.
3. Send every PR in one `execute` (script below). Each tab gets id `<repo-name>-pr-<n>`,
   group `pr-review`, `keepOpen: true` so idle cleanup can't drop a tab with findings.
4. Wait for all with the wait script. Check each answer names its own PR number.
5. Classify: no findings = `FINDINGS: 0` and verdict `merge`. Close those tabs.
   Keep every other tab open (findings of any severity, or verdict not plain merge).
6. Record each PR's chat URL in `~/.local/state/chatgpt-pr-review/<repo-name>.json`
   (`{"<n>": {"url": "...", "tab": "<repo-name>-pr-<n>", "verdict": "...", "findings": n}}`), so a
   later session can reopen the chat if the tab is gone.
7. Report one list grouped by verdict: PR number, title and chat link; for each finding the
   severity, file:line, problem and fix. Then one line per clear PR. Say the reviews were static.

Re-review: the PR's tab id is `<repo-name>-pr-<n>` (`mcp__browse__tabs` list). If it is gone, open the
recorded chat URL with `browse.tabs({action: "new", id, url, keepOpen: true, group: "pr-review"})`.
Send the re-review prompt with the follow-up wait (previous answer as `before`), then apply step 5.

Never merge or comment on PRs from this skill; the user decides.

## Scripts

Send (one `mcp__browse__execute`, no `tab`):

```js
const repo = "tui-lipan/tui-lipan", name = "tui-lipan";
const project = "https://chatgpt.com/g/g-p-69a2f3e15f848191b7bc7a9baa326ba5/project";
const prs = [650, 649];                       // fill in
const prompt = n => `Please review https://github.com/${repo}/pull/${n}\n\n…`; // full prompt above
const out = {};
for (const n of prs) {
  const id = `${name}-pr-${n}`;
  try {
    await browse.tabs({action: "new", id, url: project, keepOpen: true, group: "pr-review"});
    await browse.fill({tab: id, selector: "[contenteditable=true][role=textbox]", value: prompt(n)});
    await browse.click({tab: id, selector: "button[aria-label='Wyślij']"});
    out[n] = "sent";
  } catch (e) { out[n] = "ERR " + String(e).slice(0, 200); }
}
return out;
```

Wait (one `execute`, `timeoutMs: 0`). `tabs` maps PR to tab id; `before` maps PR to the previous
answer for re-reviews (empty for first reviews):

```js
const tabs = {650: "tui-lipan-pr-650"}, before = {};
const probe = `(() => { const s=[...document.querySelectorAll('form button[aria-label*="Zatrzymaj"]')].some(b=>b.offsetParent!==null); const t=document.querySelector('main')?.innerText||''; const i=t.lastIndexOf('ChatGPT powiedział:'); return JSON.stringify({s, url: location.href, a: i<0?'':t.slice(i+19).replace(/ChatGPT może popełniać błędy[\\s\\S]*$/,'').trim()}); })()`;
const last = {}, stable = {}, done = {}, url = {}, start = Date.now();
while (Date.now() - start < 1800000 && Object.keys(done).length < Object.keys(tabs).length) {
  for (const [n, id] of Object.entries(tabs)) {
    if (done[n]) continue;
    let r; try { r = JSON.parse(await browse.eval({tab: id, expression: probe})); } catch { continue; }
    const fresh = r.a && r.a !== (before[n] || "");
    stable[n] = !r.s && fresh && r.a === last[n] ? (stable[n] || 0) + 1 : 0;
    last[n] = r.a; url[n] = r.url;
    if (stable[n] >= 3) done[n] = true;
  }
  await new Promise(res => setTimeout(res, 5000));
}
const res = {};
for (const n of Object.keys(tabs)) res[n] = {done: !!done[n], url: url[n], text: last[n]};
return res;
```

Close tabs without findings: `mcp__browse__tabs` with `action: "close"`, `tabs: [ids]`.
