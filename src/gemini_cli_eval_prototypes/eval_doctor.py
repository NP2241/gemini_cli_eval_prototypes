from __future__ import annotations

import json
import re
from collections import Counter
from typing import Any

from .schemas import FailureDiagnosis


def parse_result_payload(payload: dict[str, Any]) -> list[dict[str, Any]]:
    if "tests" in payload and isinstance(payload["tests"], list):
        return payload["tests"]
    # vitest/jest-like adaptation
    if "testResults" in payload and isinstance(payload["testResults"], list):
        out = []
        for suite in payload["testResults"]:
            for assertion in suite.get("assertionResults", []):
                out.append(
                    {
                        "name": assertion.get("title", "unknown_test"),
                        "status": assertion.get("status", "unknown"),
                        "error": "\n".join(assertion.get("failureMessages", [])),
                        "attempts": assertion.get("attempts", 1),
                    }
                )
        return out
    return []


def diagnose_test_failure(test: dict[str, Any]) -> FailureDiagnosis | None:
    status = str(test.get("status", "unknown")).lower()
    if status in {"passed", "pass"}:
        return None

    name = str(test.get("name", "unknown_test"))
    error = str(test.get("error", ""))
    attempts = int(test.get("attempts", 1))

    failure_type = classify_failure(error, name)
    signals = collect_signals(error, attempts)
    steps = suggest_next_steps(failure_type, error, name)
    confidence = "high" if len(signals) >= 2 else "medium"
    return FailureDiagnosis(
        test_name=name,
        failure_type=failure_type,
        confidence=confidence,
        signals=signals,
        next_steps=steps,
    )


def classify_failure(error: str, name: str) -> str:
    hay = f"{name}\n{error}".lower()
    if re.search(r"timeout|timed out|hang", hay):
        return "flaky_or_timeout_suspicion"
    if re.search(r"unauthorized|permission|operation not permitted|sandbox|policy", hay):
        return "safety_or_policy_mismatch"
    if re.search(r"expected.*tool|tool call|missing tool|wrong tool", hay):
        return "tool_mismatch"
    if re.search(r"assertion|expected|did not|should|behavior", hay):
        return "behavioral_mismatch"
    if re.search(r"missing|no such file|not found|artifact", hay):
        return "missing_artifact_or_fixture"
    if re.search(r"prompt|instruction|steering|mode", hay):
        return "prompt_coverage_suspicion"
    return "unknown_needs_manual_triage"


def collect_signals(error: str, attempts: int) -> list[str]:
    sigs: list[str] = []
    if attempts > 1:
        sigs.append(f"Observed retries/attempts={attempts}")
    if re.search(r"500|503|unavailable|internal", error, re.I):
        sigs.append("Upstream/API reliability signal present")
    if re.search(r"tool", error, re.I):
        sigs.append("Tool-related signal present in failure text")
    if re.search(r"prompt|instruction|plan mode|subagent", error, re.I):
        sigs.append("Prompt/agent-steering signal present in failure text")
    if not sigs:
        sigs.append("No strong lexical signals; inspect raw logs")
    return sigs


def suggest_next_steps(failure_type: str, error: str, name: str) -> list[str]:
    common = [
        "Inspect raw logs/artifacts for this test and confirm failing assertion intent.",
        "Re-run the single failing case locally with verbose logging enabled.",
    ]
    mapping = {
        "tool_mismatch": [
            "Verify expected tool declarations and names used by the scenario.",
            "Check whether recent prompt/tool-description changes altered tool selection.",
        ],
        "behavioral_mismatch": [
            "Compare expected behavior text with current assertions for over-specific checks.",
            "Confirm scenario still reflects realistic workspace conditions.",
        ],
        "flaky_or_timeout_suspicion": [
            "Re-run the test multiple times and compare trajectory consistency.",
            "Check for interactive command hangs or long-running command assumptions.",
        ],
        "prompt_coverage_suspicion": [
            "Trace relevant prompt sections and map them to this eval's assertions.",
            "Add or update targeted eval assertions tied to prompt behavior changes.",
        ],
        "safety_or_policy_mismatch": [
            "Confirm sandbox/policy config in fixture matches intended behavior.",
            "Check whether unauthorized tool call handling changed.",
        ],
        "missing_artifact_or_fixture": [
            "Verify fixture files and directories are created exactly as expected.",
            "Check path assumptions (relative vs absolute) and cleanup side effects.",
        ],
        "unknown_needs_manual_triage": [
            "Classify this failure manually and add a new doctor heuristic if repeated.",
        ],
    }
    return mapping.get(failure_type, []) + common


def diagnose_payload(payload: dict[str, Any]) -> dict[str, Any]:
    tests = parse_result_payload(payload)
    diagnoses = [d for t in tests if (d := diagnose_test_failure(t))]
    counts = Counter(d.failure_type for d in diagnoses)
    return {
        "total_tests": len(tests),
        "failing_tests": len(diagnoses),
        "failure_breakdown": dict(counts),
        "diagnoses": [diagnosis_to_dict(d) for d in diagnoses],
    }


def diagnosis_to_dict(d: FailureDiagnosis) -> dict[str, Any]:
    return {
        "test_name": d.test_name,
        "failure_type": d.failure_type,
        "confidence": d.confidence,
        "signals": d.signals,
        "next_steps": d.next_steps,
    }


def render_diagnosis_report(report: dict[str, Any]) -> str:
    lines = [
        "# eval:doctor report",
        "",
        f"- Total tests: {report['total_tests']}",
        f"- Failing tests: {report['failing_tests']}",
        f"- Failure breakdown: {json.dumps(report['failure_breakdown'])}",
        "",
    ]
    for item in report["diagnoses"]:
        lines.append(f"## {item['test_name']}")
        lines.append(f"- Likely failure type: {item['failure_type']} ({item['confidence']})")
        lines.append("- Signals:")
        for s in item["signals"]:
            lines.append(f"  - {s}")
        lines.append("- Suggested next steps:")
        for step in item["next_steps"]:
            lines.append(f"  - {step}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"
