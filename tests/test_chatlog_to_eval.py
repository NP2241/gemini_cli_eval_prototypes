from gemini_cli_eval_prototypes.chatlog_to_eval import (
    build_scaffold,
    parse_chat_input,
    render_scaffold,
)


def test_chatlog_json_generates_scaffold():
    raw = """{
      "messages": [
        {"role": "user", "content": "Please use grep_search to find symbol X."},
        {"role": "assistant", "content": "Tool call: grep_search symbol X"}
      ]
    }"""
    payload = parse_chat_input(raw)
    scaffold = build_scaffold(payload)
    assert scaffold.title
    assert "tool_usage" in scaffold.possible_tags
    assert scaffold.user_prompts[0].startswith("Please use grep_search")


def test_transcript_parsing_and_yaml_output():
    raw = "User: Enter plan mode for this broad refactor.\\nAssistant: Sure."
    payload = parse_chat_input(raw)
    scaffold = build_scaffold(payload)
    out = render_scaffold(scaffold, output_format="yaml")
    assert "title:" in out
    assert "expected_behavior:" in out
