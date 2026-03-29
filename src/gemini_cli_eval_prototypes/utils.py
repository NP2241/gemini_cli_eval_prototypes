from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def load_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def load_json(path: str) -> Any:
    return json.loads(load_text(path))


def maybe_parse_json_text(text: str) -> Any | None:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def compact_title(text: str, fallback: str = "behavioral_eval_candidate") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return cleaned[:64] if cleaned else fallback


def simple_yaml_dump(data: Any, indent: int = 0) -> str:
    pad = "  " * indent
    if isinstance(data, dict):
        lines: list[str] = []
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.append(simple_yaml_dump(value, indent + 1))
            else:
                lines.append(f"{pad}{key}: {yaml_scalar(value)}")
        return "\n".join(lines)
    if isinstance(data, list):
        lines = []
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.append(simple_yaml_dump(item, indent + 1))
            else:
                lines.append(f"{pad}- {yaml_scalar(item)}")
        return "\n".join(lines)
    return f"{pad}{yaml_scalar(data)}"


def yaml_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    s = str(value).replace("\n", " ")
    if s == "" or ":" in s or "#" in s or s.startswith(("-", "{", "[")):
        return json.dumps(s)
    return s


def extract_file_like_tokens(text: str) -> list[str]:
    pattern = r"([A-Za-z0-9_\-./]+(?:\.[a-zA-Z0-9]+))"
    found = re.findall(pattern, text)
    blacklist = {"http", "https", "json", "yaml", "yml", "ts", "py"}
    deduped: list[str] = []
    for token in found:
        base = token.split("/")[-1].split(".")[-1].lower()
        if base in blacklist:
            continue
        if token not in deduped:
            deduped.append(token)
    return deduped[:10]
