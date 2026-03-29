# eval:doctor report

- Total tests: 2
- Failing tests: 1
- Failure breakdown: {"tool_mismatch": 1}

## should use grep_search for targeted symbol lookup
- Likely failure type: tool_mismatch (medium)
- Signals:
  - Tool-related signal present in failure text
- Suggested next steps:
  - Verify expected tool declarations and names used by the scenario.
  - Check whether recent prompt/tool-description changes altered tool selection.
  - Inspect raw logs/artifacts for this test and confirm failing assertion intent.
  - Re-run the single failing case locally with verbose logging enabled.
