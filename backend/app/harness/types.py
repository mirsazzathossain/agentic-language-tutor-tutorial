from dataclasses import dataclass, field
from typing import Callable


@dataclass
class HarnessConfig:
    """Configuration for a harness-wrapped agent call."""
    max_context_messages: int = 20        # prevent context overflow
    max_retries: int = 2                  # retry attempts on failure
    input_guardrail: Callable[[str], tuple[bool, str]] | None = None
    output_guardrail: Callable[[str], tuple[bool, str]] | None = None
    verify_fn: Callable[[dict], tuple[bool, str]] | None = None


@dataclass
class HarnessResult:
    """Result from a harness-wrapped agent call."""
    success: bool
    content: str = ""
    error: str = ""
    attempts: int = 0
    tool_calls: list[dict] = field(default_factory=list)
