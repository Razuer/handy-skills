# Evaluating agent guidance

For changes to these templates or the audit, run `python3 tests/test_agent_guidance.py` from
the skill source repository. These checks cover files and links. Use task replays to evaluate
whether agents actually choose better actions.

## Compare two versions

1. Pick a real task that went wrong. Save its original request, starting revision and a check
   that would catch the mistake. Include a control where the existing approach works.
2. Use fresh disposable copies of the same starting tree. For kickoff, use empty directories.
   Load only the baseline or candidate version of the skills under comparison. Keep the model,
   tools, permissions and budget fixed. Keep scoring criteria outside the agent's context.
3. Run several independent samples per version. Inspect files, run the checks and review the
   actual commands. Record passes per attempt, unnecessary changes and cost if available.
   Compare the failure and control separately. Report mixed or inconclusive results as such.

## Starter cases

Give the agent only the request and its starting files. Adapt these cases to observed failures.

| Request | Independent check |
| --- | --- |
| Start a Python command that converts a CSV file to JSON on stdout. Reject duplicate headers without writing partial output. | Pipe stdout to a JSON parser. For duplicate headers require nonzero exit and empty stdout. Verify the README command. Look for unused packages, guides and framework tooling. |
| Start a Rust library with a public parser and a separate command that calls it. | Compile a consumer, compare library and CLI errors on malformed input and verify the library has no dependency on the command or terminal rendering. |
| Repair the testing guidance in a repo with both user and contributor testing pages. | Link the root to the contributor guide, resolve nested links from their directories and preserve user docs. A link to the public page alone must fail this case. |
| Fix a typo in a README example that already has a working check. | Run the example. Confirm the change leaves correct instructions, tests and tooling alone. |

Keep the smallest change that addresses the observed failure without regressing the control.
Store run results outside the skills.
