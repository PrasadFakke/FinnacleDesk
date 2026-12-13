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
    """State for the LangGraph agent."""
    conversation: list  # list of types.Content
    reply: str  # the final answer text
    steps: list  # list of step dicts
    ai_calls: int  # count of AI calls made
    input_tokens: int  # sum of input tokens
    output_tokens: int  # sum of output tokens
    total_tokens: int  # sum of total tokens
    tool_results: list  # list of {"name": str, "data": any}
    ai_call_count: int  # for the limit check
    last_tool_calls: list  # tool calls from the last model response
    tools: list  # the MCP tools
    asker_id: str  # passed through for tool calls
    session: ClientSession  # MCP session for tool calls


async def model_node(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update counters
    state["ai_call_count"] += 1
    state["ai_calls"] += 1
    
    # Add tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Record the step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Append model's reply to conversation
    state["conversation"].append(result["content"])
    
    # Store tool calls for the routing edge
    state["last_tool_calls"] = result["tool_calls"]
    
    # If the model gave a text answer, store it
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or finish."""
    if state["last_tool_calls"] and state["ai_call_count"] < MAX_AI_CALLS:
        return "tools"
    return "end"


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
    # Get the MCP tools
    tools = await list_tools(session)
    
    # Initialize state
    state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "ai_call_count": 0,
        "last_tool_calls": [],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
    }
    
    # Define tool_node as a closure so it can access session from state
    async def tool_node(state: AgentState) -> AgentState:
        """Call the tools the model requested."""
        calls_and_results = []
        
        for call in state["last_tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
                seconds = time.time() - start
                state["steps"].append(tool_step(call.name, result, seconds))
                state["tool_results"].append({"name": call.name, "data": result})
                calls_and_results.append((call, result))
            except Exception as e:
                seconds = time.time() - start
                state["steps"].append(tool_step(call.name, e, seconds))
                calls_and_results.append((call, e))
        
        # Append tool results to conversation for the model
        state["conversation"].append(tool_reply(calls_and_results))
        
        # Clear last_tool_calls
        state["last_tool_calls"] = []
        
        return state
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
