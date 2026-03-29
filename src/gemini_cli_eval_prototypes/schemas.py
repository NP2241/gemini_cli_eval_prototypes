from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvalScaffold:
    title: str
    scenario_summary: str
    user_prompts: list[str]
    expected_behavior: list[str]
    possible_tags: list[str]
    setup_hints: list[str]
    contributor_notes: list[str]
    source_metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FailureDiagnosis:
    test_name: str
    failure_type: str
    confidence: str
    signals: list[str]
    next_steps: list[str]
