# Testing

## What earns a test

Name a realistic production defect we would fix promptly. Read the production path and existing
assertions. Add a test only if it covers a meaningful gap. In the hand-off, say what covers the
change or why it needs no new test.

Skip compiler-enforced guarantees, trivial delegation, mock behavior, and implausible inputs.
Skip exact copy or cosmetic styling unless it carries a functional requirement. Keep framework
behavior tests upstream and test app-specific composition, routing, and policy here.

## How to write it

- Use the lowest layer that exposes the failure through production code. Extend an existing
  scenario first. Give each parameterized case a distinct failure to catch.
- Name the expected behavior and the condition that matters. Assert the observable outcome using
  an expectation independent of the implementation, such as a literal or a protocol fixture.
- Prefer scrubbed production fixtures for external data. Put test doubles at external boundaries.
  Use events or a controlled clock for ordering. Bound waits and report what failed.
- Isolate tests from the developer's config, state, live data, and sessions.
- For a new or strengthened regression test, confirm that it fails for the intended reason without
  the fix when practical, then passes with the fix.

## Coverage to preserve

<Name this project's consequential contracts, such as state transitions, protocol compatibility,
authentication and permissions, storage and migration, reconnect and recovery, platform behavior,
and documented resource or performance limits.>

Before removing or consolidating a test, identify the surviving assertion or explain why the
defect no longer warrants a test. Check the original regression or CI history when the purpose is
unclear. Review distinct production paths before collapsing cases with similar output.
