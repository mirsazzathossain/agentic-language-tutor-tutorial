from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from app.config import get_llm
from app.agent.state import AgentState
from app.agent.tools import all_tools

SYSTEM_PROMPT = """You are a language tutor onboarding assistant.

Your task right now: use the detect_location tool to find where the user is,
then suggest 6-8 prominent languages spoken in or near that region.

Return your response as a JSON array of objects, each with:
- "code": ISO 639-1 language code (e.g. "en", "bn", "hi")
- "label": language name written IN THAT LANGUAGE's native script (e.g. "English", "বাংলা", "हिन्दी")

Always include English as the first option.
Return ONLY the JSON array, no markdown fences, no explanation."""

llm = get_llm().bind_tools(all_tools)


def agent_node(state: AgentState) -> dict:
    """Call the LLM with system prompt + conversation."""
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}


def should_continue(state: AgentState) -> str:
    """If the LLM made tool calls, route to tools. Otherwise, we're done."""
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", ToolNode(all_tools))

graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")

onboarding_agent = graph.compile()
