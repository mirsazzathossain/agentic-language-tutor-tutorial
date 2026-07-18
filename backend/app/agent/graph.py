from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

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
    """Call the LLM with the system prompt + conversation history."""
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}


def validate_node(state: AgentState) -> dict:
    """Check the last tool result. If it looks like an error, add feedback
    so the agent can self-correct on the next loop."""
    messages = state["messages"]

    # Find tool result messages (they have a .name attribute)
    tool_msgs = [m for m in messages if isinstance(m, ToolMessage)]

    if not tool_msgs:
        return {"messages": []}

    last_tool = tool_msgs[-1]
    content = last_tool.content if isinstance(last_tool.content, str) else str(last_tool.content)

    # Check for problems
    issues = []
    if not content or content.strip() == "":
        issues.append("Tool returned empty result.")
    if '"error"' in content.lower():
        issues.append(f"Tool returned an error: {content[:200]}")

    if issues:
        feedback = " ".join(issues) + " Please try a different approach."
        print(f"[validate] Issues found: {feedback}")
        return {"messages": [HumanMessage(content=feedback)]}

    print("[validate] Tool output OK")
    return {"messages": []}


def should_continue(state: AgentState) -> str:
    """After the agent runs: if it made tool calls, go to tools. Otherwise, done."""
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", ToolNode(all_tools))
graph.add_node("validate", validate_node)

graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "validate")      # tools → validate (new!)
graph.add_edge("validate", "agent")      # validate → agent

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
