# Documentation

Docs are read by people in a hurry and by agents with limited context. Every extra sentence hides
the important ones.

## Where things go

| Content | Place |
| --- | --- |
| Using <project> | `README.md` and `docs/` |
| Rules for working on the code | `AGENTS.md` and `.agents/instructions/` |
| Reusable procedures and source maps | `.agents/skills/` |
| Plans and design decisions | `dev/` |
| Why a piece of code is the way it is | a short comment at that code |

One fact lives in one place. Elsewhere, link to it.

## When to write

The rules below limit how much you write, never whether you write.

- **Document changes users or consumers rely on in the same commit.** Include public interfaces,
  configuration, workflows and defaults.
- Skip docs for internal changes, cosmetic polish or fixes that restore documented behavior.

| Area | Page |
| --- | --- |
| Setup, first use, overview | `README.md` |
| <feature area> | `docs/<page>.md` |

Add a row and a page when a new area does not fit, and link the page from `README.md`.

## How to write

- **Write the minimum.** A new feature gets the few sentences or table rows a user needs. A small
  change is one edited sentence.
- **Skip the obvious.** Do not explain that `Enter` confirms, what a clearly labeled setting does,
  or what a function's name already says.
- **Current behavior only.** No history ("now", "no longer", "previously"), no migration notes.
  Those belong in the commit or PR.
- **No implementation detail in user docs**: no threads, caches, protocol handshakes or internal
  names.
- **Lead with the task.** Open with one to three sentences on what the page covers, then the
  common case, then options, then limits.
- **Tables for facts, prose for explanations,** numbered steps for procedures. Short paragraphs,
  sentence-case headings.
- **Cut as you add.** Reread the section you edited and remove what your change made redundant.
- Call the project `<project>` consistently. Use isolated demo data in examples and captures.
