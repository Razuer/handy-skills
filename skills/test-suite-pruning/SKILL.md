---
name: test-suite-pruning
description: >-
  Audit and prune test suites while preserving meaningful regression coverage. Use when asked
  to prune, delete, consolidate, or deduplicate tests, review whether tests earn their place, or
  reduce suite cost or flakiness by reviewing existing coverage. An audit or review request
  produces findings. Apply removals when the user asks for changes.
---

# Test suite pruning

Keep a test when it protects against a realistic production defect the team would fix promptly
and equivalent coverage would otherwise be missing. Judge the behavior and consequences before
considering runtime, flakiness, or maintenance cost.

## Establish the baseline

- Read the repository's test instructions, CI matrix, and documented contracts. Identify the
  intended scope, including feature flags, platforms, transports, and test suites that run only
  in CI. Keep existing worktree changes out of the audit diff.
- For a broad audit, inventory files, scenarios, parameterized cases, and test targets. Record
  the baseline revision, affected test commands, execution counts, and known failures or skips.
  Run the relevant baseline before editing when practical. Collect timings only where the
  environment gives comparable results.

## Decide case by case

Read each candidate beside the production path it exercises. Record the test and its case, the
trigger and consequence of the defect, and enough evidence for another reviewer to check the
decision.

| Decision | Evidence |
| --- | --- |
| Keep | Name the meaningful failure this test uniquely catches. |
| Delete | Explain why the failure is implausible or low impact, or name the surviving test and specific assertion that would catch it. |
| Consolidate | Name the assertion and distinct cases the combined test must retain. |

- Look for compiler-enforced guarantees, trivial delegation, mocks that verify their own
  scripted behavior, incidental copy and styling, repeated cases, and tests for nonessential
  development tools. An exact label, visual cue, or tool can warrant protection when users or
  a release depend on it.
- Compare production paths before collapsing cases with similar output. Check ordering, failure
  and recovery paths, platform differences, feature flags, and protocol versions. A rare
  reconnect that can replay an event twice deserves coverage if it duplicates user data.
- Preserve unique coverage of lifecycle and orchestration, event ordering and reconstruction,
  protocol compatibility, authentication, permissions, secrets, persistence, migrations,
  filesystem and worktree safety, and reconnect and recovery. Keep documented performance,
  resource, and compiler guards. Use the repository's contracts to identify other sensitive
  behavior.
- When a test is flaky, check what it has caught. Fix unreliable setup or replace it with a
  deterministic test when it still protects an important contract. Ignore timings from broken
  environments. Set no deletion quota.

## Review cuts before applying them

- Review proposed cuts to sensitive paths, entire files or test targets, and heavily trimmed
  core modules in a separate pass. Use a fresh reviewer for these cuts when available and
  authorized. Ask what realistic bug would stop being detected after the deletion.
- Check the original regression, commit history, or CI failure records when a test's purpose
  is unclear. Keep cases with unresolved coverage questions until there is evidence for a cut.
  In a broad audit, check that a test named as surviving coverage is still in the final plan.

## Apply and verify

1. Make small edits directly. For bulk edits, use syntax-aware tooling and match the full test
   identity, including its suite and case. Remove unused test-only imports, fixtures, helpers,
   and dependencies after checking references across targets and features. Review any
   production-file cleanup separately for changes to behavior or public API.
2. Run the relevant suites and the repository's normal compile, format, lint, and dependency
   checks. Compare with the baseline under the same options. Check that the intended targets
   and surviving cases still execute. Watch for parameterized edits that change types or
   silently drop cases, and for unexpected skips or lost CI coverage.
3. Report the removals and consolidations, the evidence for sensitive decisions, and the checks
   run. Give before and after counts or timings when measured comparably. State known baseline
   failures and verification gaps.

The review method is adapted from [T3Code PR #49319](https://github.com/pingdotgg/t3code/pull/49319).
