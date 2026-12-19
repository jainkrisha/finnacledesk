"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list
    tools: list
    pending_calls: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list
    tool_results: list
    reply: str
    session: Any  # ClientSession
    asker_id: str


async def model_node(state: AgentState) -> AgentState:
    """Call the AI model to decide what to do next."""
    result = await call_model(state["conversation"], state["tools"])
    
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    state["conversation"].append(result["content"])
    state["pending_calls"] = result["tool_calls"]
    state["reply"] = result["text"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    calls_and_results = []
    
    for call in state["pending_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        state["steps"].append(tool_step(call.name, result, seconds))
        
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    reply_msg = tool_reply(calls_and_results)
    state["conversation"].append(reply_msg)
    state["pending_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model: tools or end."""
    if state["pending_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    tools = await list_tools(session)
    
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "pending_calls": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
    }
    
    graph = StateGraph(AgentState)
    
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    app = graph.compile()
    result = await app.ainvoke(initial_state)
    
    final_state = result
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
