from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph

from app.harness.types import HarnessConfig, HarnessResult
from app.harness.context import prune_messages


def run_harness(
    agent: CompiledStateGraph,
    message: str,
    thread_id: str,
    config: HarnessConfig | None = None,
) -> HarnessResult:
    """Run an agent with guardrails, context pruning, and retry.
    thread_id groups this call with prior calls in the same onboarding
    session so the checkpointer can persist and resume the conversation."""
    cfg = config or HarnessConfig()
    result = HarnessResult(success=False)
    graph_config = {"configurable": {"thread_id": thread_id}}

    # 1. Input guardrail
    if cfg.input_guardrail:
        ok, reason = cfg.input_guardrail(message)
        if not ok:
            print(f"[harness] Input blocked: {reason}")
            result.error = reason
            return result

    messages = [HumanMessage(content=message)]

    for attempt in range(1, cfg.max_retries + 1):
        result.attempts = attempt
        print(f"[harness] Attempt {attempt}/{cfg.max_retries}")

        # 2. Prune context
        pruned = prune_messages(messages, cfg.max_context_messages)

        # 3. Run agent
        try:
            output = agent.invoke({"messages": pruned, "session_id": thread_id}, config=graph_config)
        except Exception as e:
            result.error = f"Agent error: {e}"
            print(f"[harness] Agent error: {e}")
            continue

        all_messages = output.get("messages", [])
        if not all_messages:
            result.error = "No response from agent"
            continue

        last = all_messages[-1]
        content = last.content if hasattr(last, "content") else str(last)
        result.content = content

        # Collect tool calls for inspection
        result.tool_calls = [
            {"name": m.name, "content": m.content}
            for m in all_messages
            if hasattr(m, "name") and m.name
        ]

        # 4. Output guardrail
        if cfg.output_guardrail:
            ok, reason = cfg.output_guardrail(content)
            if not ok:
                print(f"[harness] Output guardrail failed: {reason}")
                messages = all_messages + [
                    HumanMessage(content=f"Your response was invalid: {reason}. Please fix it.")
                ]
                continue

        # 5. Verify function
        if cfg.verify_fn:
            ok, feedback = cfg.verify_fn({"content": content, "tool_calls": result.tool_calls})
            if not ok:
                print(f"[harness] Verify failed: {feedback}")
                messages = all_messages + [
                    HumanMessage(content=f"Verification failed: {feedback}. Please try again.")
                ]
                continue

        # All checks passed
        result.success = True
        print(f"[harness] Success on attempt {attempt}")
        return result

    print(f"[harness] Failed after {cfg.max_retries} attempts")
    return result
