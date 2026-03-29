# gemini_cli_eval_prototypes

A standalone, proposal-oriented proof-of-concept repository demonstrating
contributor-facing quality tooling inspired by an audit of the
[`google-gemini/gemini-cli`](https://github.com/google-gemini/gemini-cli)
codebase.

## What this repo is

- A compact, runnable prototype in the same problem space as Gemini CLI
  behavioral eval quality tooling.
- A concrete artifact showing early implementation work for GSoC proposal
  credibility.
- A small toolset aimed at reducing contributor friction around:
  - behavioral eval authoring
  - local eval failure diagnosis

## What this repo is not

- Not Gemini CLI.
- Not an official Google or Gemini CLI repository.
- Not production-ready or complete.
- Not a drop-in replacement for upstream harnesses/workflows.

## Why these two tools

From the audit, two practical gaps stood out:

1. **No simple chat-log-to-eval bootstrap flow**
   - Inspired by eval authoring complexity in `evals/` and harness internals such
     as `evals/test-helper.ts`.
2. **No lightweight local eval diagnostics utility**
   - Inspired by contributor pain in interpreting behavior failures and mapping
     them to prompt/tool/agent surfaces (`packages/core/src/prompts/*`,
     `packages/core/src/tools/*`, `packages/core/src/agents/*`,
     `packages/core/src/skills/*`).

## Tools included

## A) `chatlog-to-eval`

Generate a draft behavioral eval scaffold from a chat/session transcript.

- **Input**: JSON chat log or plain transcript
- **Output**: YAML/JSON scaffold with:
  - title
  - scenario summary
  - user prompts
  - expected behavior (heuristic)
  - tags
  - setup hints
  - refinement notes

## B) `eval:doctor`

Summarize eval failures and suggest debugging next steps.

- **Input**: Eval result JSON
- **Output**: Human-readable diagnostic report with:
  - likely failure type
  - confidence + lexical signals
  - debugging next steps
  - failure breakdown

## Quick start

### 1) Setup

```bash
cd ~/Downloads/gemini_cli_eval_prototypes
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2) Run `chatlog-to-eval`

```bash
gcep chatlog-to-eval \
  --input examples/chatlogs/tool_usage_regression.json \
  --format yaml \
  --output examples/outputs/generated_eval_from_tool_usage.yaml
```

### 3) Run `eval:doctor`

```bash
gcep eval-doctor \
  --input examples/results/eval_results_tool_mismatch.json \
  --output examples/outputs/eval_doctor_tool_mismatch_report.md
```

### 4) Run tests

```bash
pytest
```

## Example inputs/outputs

- Chat logs:
  - `examples/chatlogs/tool_usage_regression.json`
  - `examples/chatlogs/subagent_policy_transcript.txt`
- Eval result files:
  - `examples/results/eval_results_tool_mismatch.json`
  - `examples/results/eval_results_flaky_timeout.json`
- Example generated artifacts:
  - `examples/outputs/generated_eval_from_tool_usage.yaml`
  - `examples/outputs/eval_doctor_tool_mismatch_report.md`

## Mapping to Gemini CLI GSoC quality work

See:

- `docs/GEMINI_CLI_MAPPING.md` for explicit pain-point mapping
- `docs/DESIGN_NOTES.md` for prototype decisions and non-goals

This repo intentionally mirrors quality concerns surfaced in the audit:

- behavioral eval ecosystem under `evals/`
- prompt/tool/agent steering surfaces under `packages/core/src/*`
- contributor workflow friction in local diagnosis and eval authoring

## Future work (upstream-minded)

- Add adapters for real upstream eval artifacts (e.g., nightly JSON reports).
- Emit `*.eval.ts` skeletons matching upstream conventions.
- Improve `eval:doctor` with trajectory-aware diagnostics and model/run metadata.
- Add CI checks for scaffold quality and diagnosis regression tests.

## Proposal framing

This repository is intended to demonstrate practical, early, contributor-facing
tooling work in the Gemini CLI behavioral eval quality domain. It is honest
about limitations while still being runnable, inspectable, and useful as a POC.
