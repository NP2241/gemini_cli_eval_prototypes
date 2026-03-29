from gemini_cli_eval_prototypes.eval_doctor import (
    classify_failure,
    diagnose_payload,
    render_diagnosis_report,
)


def test_classify_tool_mismatch():
    error = "Expected tool grep_search, but run_shell_command was used"
    result = classify_failure(error, "tool_test")
    assert result == "tool_mismatch"


def test_diagnose_payload_and_render():
    payload = {
        "tests": [
            {
                "name": "plan-mode case",
                "status": "failed",
                "attempts": 3,
                "error": "Test timed out after 120000ms.",
            },
            {"name": "ok", "status": "passed", "attempts": 1, "error": ""},
        ]
    }
    report = diagnose_payload(payload)
    assert report["failing_tests"] == 1
    text = render_diagnosis_report(report)
    assert "flaky_or_timeout_suspicion" in text
