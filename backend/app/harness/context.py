from langchain_core.messages import BaseMessage, SystemMessage


def prune_messages(messages: list[BaseMessage], max_messages: int = 20) -> list[BaseMessage]:
    """Keep system messages + last N non-system messages."""
    system = [m for m in messages if isinstance(m, SystemMessage)]
    non_system = [m for m in messages if not isinstance(m, SystemMessage)]

    if len(non_system) <= max_messages:
        return messages

    pruned = non_system[-max_messages:]
    print(f"[harness] Pruned {len(non_system) - max_messages} messages")
    return system + pruned
