# tui-lipan and dependencies

## Upstream first

tui-lipan, rozi and <project> are developed together. When <project> needs something reusable
that tui-lipan lacks (a widget option, an event, a layout behavior, a fix), build it in
`../tui-lipan`, following that repository's `AGENTS.md`, and consume it here. The same applies to
rozi features in `../rozi`. A local workaround is only acceptable for <project>-specific policy,
never for a framework gap.

Before adding something to tui-lipan, check the framework docs and its RAG MCP tools
(`tui_lipan_lookup_widget`, `tui_lipan_search`) for an existing way to do it.

## Iterating on unreleased framework work

Use an ignored local override:

```toml
# .cargo/config.toml (gitignored)
[patch.crates-io]
tui-lipan = { path = "../tui-lipan" }
```

- The override rewrites `Cargo.lock` without registry sources. The pre-commit hook refuses that
  lockfile; regenerate it with the override moved aside. Never commit the override.
- A build error that names a file under `../tui-lipan` comes from the sibling's working tree, not
  from this repo. Check `git -C ../tui-lipan status` first.
- Commit the framework change in tui-lipan first (each repo gets its own checkpoints), then
  consume a released version here. Do not ship <project> on a git or path dependency.

## Dependencies

- Prefer well-maintained crates over hand-rolled code; prefer fewer crates over more.
- New dependencies must pass `cargo deny` (`deny.toml`): permissive licenses, crates.io only.
- An advisory ignore in `deny.toml` needs a written reason why the vulnerable path is unreachable.
- Declare versions once in `[workspace.dependencies]`.
