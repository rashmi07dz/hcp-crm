from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from typing import TypedDict, Annotated, Sequence
import operator
from agent.tools import ALL_TOOLS
from dotenv import load_dotenv
import os

load_dotenv()

SYSTEM_PROMPT = """You are an AI assistant for a pharmaceutical CRM system helping field sales reps manage HCP interactions. You have 5 tools: log_interaction, edit_interaction, get_hcp_history, schedule_followup, analyze_hcp_sentiment. Use hcp_id=1 if not specified. After using a tool, summarize what was done clearly."""

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

def create_agent():
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"), temperature=0.2)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    def agent_node(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(state["messages"])
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last = state["messages"][-1]
        if hasattr(last, "tool_calls") and last.tool_calls:
            return "tools"
        return END

    tool_node = ToolNode(ALL_TOOLS)
    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()

compiled_graph = create_agent()

def run_agent(user_message: str, thread_id: str = "default") -> dict:
    try:
        result = compiled_graph.invoke({"messages": [HumanMessage(content=user_message)]}, config={"configurable": {"thread_id": thread_id}})
        messages = result["messages"]
        final_response = ""
        tools_used = []
        for msg in messages:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls: tools_used.append(tc["name"])
            if hasattr(msg, "content") and msg.content and not getattr(msg, "tool_calls", None):
                final_response = msg.content
        return {"response": final_response, "tools_used": tools_used}
    except Exception as e:
        return {"response": f"Agent error: {str(e)}", "tools_used": []}
