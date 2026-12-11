# Evidence

What is measured, what is opinion. Most studies use Python repositories and a few models; treat
numbers as direction, not law.

## Context files

- **Gloaguen et al., "Evaluating AGENTS.md"** (ETH Zurich, 2026, arXiv 2602.11988). Across several
  agents, context files did not raise task success; LLM-generated ones lowered it slightly,
  developer-written ones raised it by a few points (not significant). Cost rose over 20%: agents
  follow the instructions, run more tests and explore more. Repository overviews did not help.
  Files help most where the repository has little other documentation. Advice: keep only
  requirements the agent cannot infer.
- **Two-agent ablation on real repositories** (2026, arXiv 2607.27250; three Python repositories):
  no correctness gain; one agent ran targeted tests instead of the slow suite once warned.
- **Claude Code and Codex study of 288 runs** (2026, ACL REALM, reported second-hand, not read): no
  measurable correctness gain from context strategies; failures were mostly about implementation
  quality, not missing knowledge.
- **Efficiency study** (arXiv 2601.20404, abstract only): with an `AGENTS.md`, runs finished faster
  and used fewer output tokens. Files change how agents work more than whether they succeed.
- **Shanto et al., "Toward an Evidence-Based Template"** (2026, arXiv 2611.02383): 3,387 files in
  1,000 repositories. 42% of popular repositories keep several formats; 16.1% of paired sections
  give divergent guidance; 40% of files were edited once. Keep one source of truth.
- **Agent READMEs** (arXiv 2511.12884): 2,303 files are long and hard to read, heavy on how to build
  and test, light on quality attributes (security, performance).

## Skills

- **Wang et al., "Agent Skill Evolution"** (2026, arXiv 2610.04832): 3,159 skills. An added rule
  raises compliance; the gain comes from rules naming a command or path the old skill did not.
  Loaded on demand inside agents, about half of the gain remains. Loading a skill body adds 37-57%
  tokens to an episode.
- **SkillsBench** (2026, arXiv 2602.12670): curated skills +16pp average across configurations;
  self-generated skills -1.3pp; focused skills (two or three modules) beat exhaustive ones.
- **SWE-Skills-Bench** (2026, reported second-hand, not read): 39 of 49 software-engineering skills gave no pass-rate gain. Generic coding
  procedures rarely help.
- **Vercel, "AGENTS.md outperforms skills in our agent evals"** (January 2026): Next.js 16 APIs.
  No docs 53%, auto-triggered skill 53%, explicitly invoked skill 79%, compressed docs index in
  `AGENTS.md` 100%. Skills were not invoked reliably; an index plus retrieval won.

## Practice worth copying

- **Claude Code docs**: under 200 lines; leave out what the code shows; procedures to skills,
  area rules to scoped rules; a line repeatedly missed belongs in a hook.
- **t3code** (`github.com/pingdotgg/t3code`): one 157-line `AGENTS.md` and a `CLAUDE.md` of
  `@AGENTS.md`. It leads with what never to compromise, "the three ways to hurt yourself" and a
  "hit every surface" checklist. Area docs live in `docs/internals/` for humans and agents. Rules
  are enforced by about 40 custom lint rules, path-scoped review rules (`.coderabbit.config.ts`,
  `.macroscope/check-run-agents/`), and evals for model-facing text (`evals/`).
- **OpenAI harness engineering**: a root file of about 100 lines used as a map, structured docs,
  enforced architecture.
- **OpenAI Agents SDK `AGENTS.md`**: a table routing task conditions to mandatory skills.
- **Next.js**: ships version-matched docs inside the package so agents read docs for the
  installed version, not their training data.
