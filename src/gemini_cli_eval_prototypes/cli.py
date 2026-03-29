from __future__ import annotations

import argparse
from pathlib import Path

from .chatlog_to_eval import build_scaffold, parse_chat_input, render_scaffold
from .eval_doctor import diagnose_payload, render_diagnosis_report
from .utils import load_json, load_text


def cmd_chatlog_to_eval(args: argparse.Namespace) -> int:
    raw = load_text(args.input)
    payload = parse_chat_input(raw)
    scaffold = build_scaffold(payload)
    rendered = render_scaffold(scaffold, output_format=args.format)
    write_output(rendered, args.output)
    return 0


def cmd_eval_doctor(args: argparse.Namespace) -> int:
    payload = load_json(args.input)
    report = diagnose_payload(payload)
    rendered = render_diagnosis_report(report)
    write_output(rendered, args.output)
    return 0


def write_output(content: str, output_path: str | None) -> None:
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(content, encoding="utf-8")
    else:
        print(content)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gcep",
        description="Gemini CLI Eval Prototypes: contributor-facing quality tooling POC.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    s1 = sub.add_parser(
        "chatlog-to-eval",
        help="Generate a draft behavioral eval scaffold from chat logs/transcripts.",
    )
    s1.add_argument("--input", required=True, help="Path to chat log/transcript file.")
    s1.add_argument(
        "--format",
        choices=["yaml", "json"],
        default="yaml",
        help="Output format for scaffold.",
    )
    s1.add_argument("--output", help="Optional output path.")
    s1.set_defaults(func=cmd_chatlog_to_eval)

    s2 = sub.add_parser(
        "eval-doctor",
        help="Summarize eval failures and suggest contributor debugging steps.",
    )
    s2.add_argument("--input", required=True, help="Path to eval result JSON.")
    s2.add_argument("--output", help="Optional output path.")
    s2.set_defaults(func=cmd_eval_doctor)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
