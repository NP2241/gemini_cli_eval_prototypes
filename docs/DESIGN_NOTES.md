# Design Notes

## Why Python

- Fast to prototype.
- Minimal dependencies.
- Easy to run in local contributor environments.

## Non-goals

- Re-implementing Gemini CLI internals.
- Claiming production-quality eval diagnosis.
- Tight coupling to Gemini CLI private runtime structures.

## Data model choices

- `chatlog-to-eval` outputs a compact scaffold that is intentionally editable by
  humans.
- `eval:doctor` outputs a textual report prioritizing practical next actions.

## Heuristic strategy

- Classification is lexical/rule-based.
- Confidence is coarse (high/medium) to avoid false precision.
- Signals are surfaced explicitly so users can judge diagnostic quality.

## Why this is still credible

- The two tools directly target real workflow gaps identified in the audit:
  eval authoring bootstrap and failure triage usability.
- The prototype includes runnable CLIs, examples, and tests, making it
  demonstrable as proposal evidence.
