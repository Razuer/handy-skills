# Git

## Checkpoints

Commit each coherent, green step as soon as it lands. Keep features, refactors and guidance
changes reviewable. Never leave the tree red between commits.

Before committing:

1. `scripts/check` passes.
2. `git status --short` and `git diff --stat`: stage explicit paths only. Never sweep in unrelated
   files, scratch output or captures.
3. Follow the root guide's verification and documentation rules. Update the roadmap if a tracked
   milestone is complete.

The `commit-msg` hook warns on a `feat` or `fix` without changes to `README.md` or `docs/`.
Check whether users or downstream consumers need updated documentation.

## Messages

- Conventional commits, imperative, at most 72 characters, no trailing period:
  `feat(export): support CSV output`.
- Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`.
- Breaking changes are welcome. Mark them with `!` and add a `### Breaking changes` paragraph
  saying what breaks and how to migrate.
- The body explains why, when the subject cannot.

## Sign-off

Every commit carries a DCO `Signed-off-by`. Enable the hooks once per clone with
`git config core.hooksPath .githooks`: they add the sign-off. Never bypass them with
`--no-verify`.

## Safety

- Never force-push, rewrite pushed history, or run destructive commands without explicit approval.
- Push, tag and release only when asked.

## Pull requests

Work lands directly on `main` with checkpoint commits until the project moves to pull requests.
From then on:

- Titles follow the commit rules; PRs are squash-merged.
- Follow the repository's pull request template.
- Include before and after captures for visual changes. Use a short recording for motion.
- A PR that needs another project's unreleased change opens
  as a draft (`gh pr create --draft`) with one line above `## Summary`:
  `> **Blocked:** waits for <project> <version or PR link>.`
  Once that release ships, update the dependency, delete the line and run `gh pr ready`.
