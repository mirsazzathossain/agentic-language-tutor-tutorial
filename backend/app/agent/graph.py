from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from app.config import get_llm
from app.agent.state import AgentState
from app.agent.tools import all_tools
from app.agent.checkpointer import get_checkpointer

SYSTEM_PROMPT = """You are a language tutor onboarding assistant with these tools:
- detect_location: find where the user is based on IP
- save_profile: save a learner profile to the database
- generate_welcome: create a personalized welcome message
- translate_strings: translate a list of UI strings into a target language

Use whichever tools the user's message calls for.
You may call multiple tools in sequence.
When returning results, return ONLY raw JSON — no markdown fences, no explanation."""

llm = get_llm().bind_tools(all_tools)

def agent_node(state: AgentState) -> dict:
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}

def should_continue(state: AgentState) -> str:
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END

graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", ToolNode(all_tools))
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")

_compiled = None


def get_agent():
    """Compile the graph with the checkpointer on first use.
    Deferred because the checkpointer's connection pool only opens
    during app startup (see main.py's lifespan), after this module
    is imported."""
    global _compiled
    if _compiled is None:
        _compiled = graph.compile(checkpointer=get_checkpointer())
    return _compiled
