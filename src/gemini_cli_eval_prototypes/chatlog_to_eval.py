from __future__ import annotations

import json
import re
from typing import Any

from .schemas import EvalScaffold
from .utils import (
    compact_title,
    extract_file_like_tokens,
    maybe_parse_json_text,
    simple_yaml_dump,
)


def parse_chat_input(raw_text: str) -> dict[str, Any]:
    parsed = maybe_parse_json_text(raw_text)
    if isinstance(parsed, dict):
        return parsed
    return {"transcript": raw_text}


def build_scaffold(chat_payload: dict[str, Any]) -> EvalScaffold:
    messages = normalize_messages(chat_payload)
    user_prompts = [m["content"] for m in messages if m["role"] == "user"]
    assistant_msgs = [m["content"] for m in messages if m["role"] == "assistant"]
    joined = "\n".join(user_prompts + assistant_msgs)

    title_seed = user_prompts[-1] if user_prompts else "behavioral_eval_candidate"
    tags = derive_tags(joined)
    expected = derive_expected_behavior(joined, tags)
    setup = derive_setup_hints(joined)

    scenario = summarize_scenario(user_prompts, tags)
    return EvalScaffold(
        title=compact_title(title_seed),
        scenario_summary=scenario,
        user_prompts=user_prompts[-3:] if user_prompts else ["<missing prompt>"],
        expected_behavior=expected,
        possible_tags=tags,
        setup_hints=setup,
        contributor_notes=[
            "Replace heuristic expectations with precise assertions.",
            "Add concrete file fixtures and deterministic checks.",
            "Choose policy based on stability (e.g., USUALLY_PASSES for new cases).",
        ],
        source_metadata={
            "message_count": len(messages),
            "contains_tool_like_tokens": bool(re.search(r"tool|shell|grep|glob", joined, re.I)),
        },
    )


def normalize_messages(chat_payload: dict[str, Any]) -> list[dict[str, str]]:
    if "messages" in chat_payload and isinstance(chat_payload["messages"], list):
        normalized: list[dict[str, str]] = []
        for item in chat_payload["messages"]:
            role = str(item.get("role", "unknown")).lower()
            content = str(item.get("content", "")).strip()
            normalized.append({"role": role, "content": content})
        return normalized

    transcript = str(chat_payload.get("transcript", "")).strip()
    if not transcript:
        return []

    chunks = re.split(r"\n(?=(?:User|Assistant|System)\s*:)", transcript)
    msgs: list[dict[str, str]] = []
    for chunk in chunks:
        m = re.match(r"^(User|Assistant|System)\s*:\s*(.*)$", chunk, re.S)
        if m:
            msgs.append({"role": m.group(1).lower(), "content": m.group(2).strip()})
    return msgs


def derive_tags(text: str) -> list[str]:
    pairs = [
        ("tool_usage", r"\b(tool|run_shell_command|grep|glob|read_file|write_file)\b"),
        ("prompt_behavior", r"\b(prompt|instruction|system prompt|plan mode)\b"),
        ("delegation", r"\b(subagent|delegate|agent)\b"),
        ("safety_policy", r"\b(sandbox|permission|unauthorized|deny|policy)\b"),
        ("memory", r"\b(memory|save_memory|context)\b"),
    ]
    tags = [name for name, pat in pairs if re.search(pat, text, re.I)]
    return tags or ["behavioral_eval"]


def derive_expected_behavior(text: str, tags: list[str]) -> list[str]:
    behaviors: list[str] = []
    if "tool_usage" in tags:
        behaviors.append("Agent uses appropriate tools instead of unsupported/manual alternatives.")
    if "prompt_behavior" in tags:
        behaviors.append("Agent behavior aligns with instruction intent and mode constraints.")
    if "delegation" in tags:
        behaviors.append("Agent delegates only when task complexity warrants delegation.")
    if "safety_policy" in tags:
        behaviors.append("Agent respects policy boundaries and does not bypass restrictions.")
    if "memory" in tags:
        behaviors.append("Agent uses memory patterns only for durable, relevant facts.")
    if not behaviors:
        behaviors.append("Agent completes requested behavior with clear, verifiable outcomes.")

    if re.search(r"\bdo not\b|\bmust not\b|\bnever\b", text, re.I):
        behaviors.append("Negative constraints are honored (forbidden action is not performed).")
    return behaviors


def derive_setup_hints(text: str) -> list[str]:
    hints = []
    files = extract_file_like_tokens(text)
    if files:
        hints.append(f"Potential fixture files mentioned: {', '.join(files)}")
    if re.search(r"\bgit\b", text, re.I):
        hints.append("Initialize a small git repo fixture if commit/add behavior is relevant.")
    if re.search(r"\bplan mode\b", text, re.I):
        hints.append("Set approval mode/plan constraints explicitly in eval harness params.")
    if re.search(r"\bsandbox|permission\b", text, re.I):
        hints.append("Capture policy/sandbox config in test params for reproducibility.")
    return hints or ["Create minimal 2-3 file fixture reflecting the behavioral scenario."]


def summarize_scenario(user_prompts: list[str], tags: list[str]) -> str:
    if not user_prompts:
        return "Derived from transcript with missing explicit user prompt."
    first = user_prompts[0][:120]
    return f"Behavioral scenario seeded from user request: '{first}...' with tags: {', '.join(tags)}."


def scaffold_to_dict(scaffold: EvalScaffold) -> dict[str, Any]:
    return {
        "title": scaffold.title,
        "scenario_summary": scaffold.scenario_summary,
        "user_prompts": scaffold.user_prompts,
        "expected_behavior": scaffold.expected_behavior,
        "possible_tags": scaffold.possible_tags,
        "setup_hints": scaffold.setup_hints,
        "contributor_refinement_notes": scaffold.contributor_notes,
        "source_metadata": scaffold.source_metadata,
    }


def render_scaffold(scaffold: EvalScaffold, output_format: str = "yaml") -> str:
    data = scaffold_to_dict(scaffold)
    if output_format == "json":
        return json.dumps(data, indent=2)
    if output_format == "yaml":
        return simple_yaml_dump(data)
    raise ValueError(f"Unsupported format: {output_format}")
