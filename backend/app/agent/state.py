from langgraph.graph import MessagesState


class AgentState(MessagesState):
    """State for the onboarding agent.
    Inherits `messages: list` from MessagesState, plus session_id so
    nodes can identify the onboarding session without re-parsing
    message history. Persisted across calls by the checkpointer."""
    session_id: str
