"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed between LangGraph nodes."""
    conversation: list[types.Content]
    session: ClientSession
    asker_id: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    last_tool_calls: list


async def run_model_step(state: AgentState) -> AgentState:
    """Call the AI model with available tools and update state."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Append model's Content to conversation (unchanged, as Gemini 3 needs it)
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store reply and tool calls
    state["reply"] = result["text"]
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def run_tool_step(state: AgentState) -> AgentState:
    """Call each requested tool and update state."""
    calls_and_results = []
    
    for call in state["last_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as error:
            result = error
        seconds = round(time.time() - start, 2)
        
        # Record for tool_results (only successful calls get data)
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        # Record for steps
        state["steps"].append(tool_step(call.name, result, seconds))
        
        # Collect for tool reply message
        calls_and_results.append((call, result))
    
    # Append tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear last_tool_calls
    state["last_tool_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Route to tools if model requested them and under the limit, else END."""
    if state["last_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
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
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", run_model_step)
    graph.add_node("tools", run_tool_step)
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    graph.set_entry_point("model")
    
    compiled = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Extract and return result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
