# Gemini CLI Mapping

This repository is a **standalone prototype** inspired by an audit of the
`google-gemini/gemini-cli` repository. It is not part of Gemini CLI and does
not depend on Gemini CLI source code at runtime.

## Audit pain points this prototype targets

- Behavioral evals are centralized in `evals/`, but contributor onboarding for
  creating new evals is still effortful.
- Eval harness logic in `evals/test-helper.ts` is powerful but complex for
  first-time contributors.
- Prompt/tool behavior spans multiple surfaces:
  - `packages/core/src/prompts/*`
  - `packages/core/src/tools/*`
  - `packages/core/src/agents/*`
  - `packages/core/src/skills/*`
- There is no simple out-of-the-box workflow to generate eval drafts from chat
  sessions.
- There is no small local "doctor" utility focused on interpreting eval failure
  logs into actionable debugging steps.

## Prototype mapping

## 1) `chatlog-to-eval`

Maps to: "generate evals/tests from chat logs."

- Input: chat/session transcript (JSON or text transcript).
- Output: inspectable draft eval scaffold (YAML/JSON) with:
  - title
  - scenario summary
  - candidate prompts
  - expected behavior hints
  - setup hints
  - contributor refinement notes

This reduces blank-page friction for contributor-authored behavioral evals.

## 2) `eval:doctor`

Maps to: contributor debugging and quality workflow.

- Input: eval result JSON/log payload.
- Output: readable diagnosis grouped by likely failure type with next steps.

This targets local triage speed and contributor confidence before opening PRs.

## What this prototype does not do yet

- It does not parse real Gemini CLI internal telemetry formats directly.
- It does not integrate with GitHub Actions artifacts.
- It does not update Gemini CLI eval files directly.
- It does not guarantee correct classifications (heuristic-only first version).

## How this could adapt upstream

- Add adapters for real `evals/logs/report.json` and reliability logs.
- Connect diagnosis categories to prompt/tool file areas for auto-suggestions.
- Generate `*.eval.ts` starter files matching Gemini CLI harness conventions.
- Integrate into contributor docs and PR guidance checks.
