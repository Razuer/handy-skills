# Testing

## Choose how to verify the change

Match the evidence to the risk. A separate specification is optional. Choose the order of
implementation and testing that fits the task.

- For a reproducible defect, confirm the intended assertion fails before the fix when practical,
  then passes with the fix.
- For new behavior, identify an observable acceptance criterion at the public boundary. Exercise
  the real integration or platform when the risk lies in how components interact.
- For rewrites and migrations, run the same inputs through both versions where practical.
  Compare observable results and explain intentional differences.
- For algorithms and state transitions, consider checking invariants across generated inputs.
- Support performance claims with measurements against a comparable baseline.
- For mechanical changes, reuse existing checks when they cover the risk.

## What earns a test

Name a realistic production defect we would fix promptly. Read the production path and existing
assertions. Add a test only if it covers a meaningful gap. In the hand-off, say what covers the
change or why it needs no new test.

Skip compiler-enforced guarantees, trivial delegation, mock behavior, and implausible inputs.
Skip incidental wording or styling unless it carries a functional requirement. Test the behavior
this project owns, including how it integrates with dependencies.

## How to write it

- Use the lowest layer that exposes the failure through production code. Extend an existing
  scenario first. Give each parameterized case a distinct failure to catch.
- Derive expected results independently of the code under test, using a requirement, a worked
  example, a protocol fixture or a trusted reference.
- Prefer scrubbed production fixtures for external data. Put test doubles at external boundaries.
  Use events or a controlled clock for ordering. Bound waits and report what failed.
- Isolate tests from the developer's config, state, live data, and sessions.

## Coverage to preserve

<Pair each important contract with its check or fixture. For example, name the suite and frozen
messages that verify protocol compatibility, or the scenario that checks recovery after reconnect.>

Never weaken an assertion or regenerate expected output just to make a check pass. Inspect
snapshot and fixture diffs. Explain which requirement or corrected expectation justifies a change.

Before removing or consolidating a test, identify the surviving assertion or explain why the
defect no longer warrants a test. Check the original regression or CI history when the purpose is
unclear. Review distinct production paths before collapsing cases with similar output.
