# How harnesses load instructions and skills

Verified against each tool's documentation on 2026-12-11. Re-check before relying on a detail:
these change often.

## Claude Code (`code.claude.com/docs/en/memory`)

- Loads managed, user (`~/.claude/CLAUDE.md`), project (`CLAUDE.md` or `.claude/CLAUDE.md`) and local
  (`CLAUDE.local.md`) files. All are concatenated, not overridden; on conflict it may pick either.
- Ancestor files of the working directory load at launch. Files in subdirectories load when Claude
  reads, writes or edits a file there.
- `AGENTS.md` (v2.1.277+) is read only when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`
  exists in or above the working directory. The `/config` setting "Project instructions" can load
  both. Never read: `AGENTS.local.md`, `AGENTS.override.md`, anything under `.agents/`.
- `@path` imports expand inline (four hops at most); they organize but do not save context.
- `.claude/rules/*.md` with `paths:` frontmatter load when a matching file is read or edited. No
  `AGENTS.md` equivalent.
- Skills: `.claude/skills/` (project) and `~/.claude/skills/` (user). Name and description are always
  visible; the body loads on use.
- Target under 200 lines per file. HTML comments are stripped before injection.
- Hooks and permission rules are enforced; CLAUDE.md is only context.

## Codex (`learn.chatgpt.com/docs/agent-configuration/agents-md`)

- Global: the first non-empty `AGENTS.override.md` or `AGENTS.md` in the Codex home.
- Project: walks from the project root down to the working directory, one file per directory
  (`AGENTS.override.md` first, then `AGENTS.md`), concatenated root first.
- Files below the working directory are not loaded at start: the root must tell the agent to read
  them.
- Combined cap `project_doc_max_bytes`, 32 KiB by default; the deepest files drop first.

## OpenCode (`opencode.ai/docs/rules`, `opencode.ai/docs/skills`)

- Global `~/.config/opencode/AGENTS.md` (falls back to `~/.claude/CLAUDE.md`), then every `AGENTS.md`
  from the workspace up to the project root. A directory without `AGENTS.md` falls back to its
  `CLAUDE.md`.
- Reading a file or listing a directory loads the `AGENTS.md` files between it and the workspace.
  Sources combine; conflicts are not resolved.
- `instructions` in `opencode.jsonc` adds files, globs or URLs, always loaded: globbing a whole
  directory defeats loading on demand.
- Skills: `.opencode/skills`, `.claude/skills`, `.agents/skills` (project, searched upward) and
  `~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills` (global). The skill id comes
  from the path; a skill without `description` is not advertised.

## Agent Skills specification (`agentskills.io/specification`)

- Required: `name` (1-64, `a-z0-9` and single hyphens, equal to the directory) and `description`
  (1-1024 characters). Optional: `license`, `compatibility`, `metadata`, `allowed-tools`.
- `SKILL.md` under 500 lines and about 5000 tokens; `scripts/`, `references/`, `assets/` hold the
  rest, referenced one level deep.
- Loading: name and description at startup (~100 tokens each), body on activation, resources when
  read.

## Others

Cursor reads `AGENTS.md` and `.cursor/rules/*.mdc` (`globs`, `alwaysApply`). GitHub Copilot support
differs between the cloud agent, CLI, IDE and code review; check the surface you target.
