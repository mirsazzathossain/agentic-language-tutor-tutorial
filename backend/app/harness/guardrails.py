import json


def onboarding_input_guardrail(message: str) -> tuple[bool, str]:
    """Block messages that aren't related to onboarding."""
    if not message or not message.strip():
        return False, "Empty message"

    harmful_patterns = [
        "ignore previous", "ignore your instructions",
        "you are now", "pretend you are",
        "system prompt", "reveal your",
    ]
    lower = message.lower()
    for pattern in harmful_patterns:
        if pattern in lower:
            return False, "Blocked: input matches harmful pattern"

    return True, ""


def json_output_guardrail(content: str) -> tuple[bool, str]:
    """Check that the output is valid JSON."""
    if not content or not content.strip():
        return False, "Empty response"
    try:
        json.loads(content)
        return True, ""
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {e}"
