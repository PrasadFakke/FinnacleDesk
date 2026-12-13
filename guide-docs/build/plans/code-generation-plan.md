# Code Generation Plan — Module 3b

## Part 1: The Guard (guard.py)

- [x] **Step 1.1:** Import `re` at the top of guard.py for regex matching
- [x] **Step 1.2:** Implement `refusal_for(text, asker_id)`:
  - [x] Use `re.findall(r'\b[Ee]\d{3,4}\b', text)` to extract all staff IDs from the text
  - [x] Convert asker_id to uppercase for case-insensitive comparison
  - [x] Loop through found IDs: if any ID (uppercased) differs from asker_id, return the refusal dict
  - [x] Return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - [x] If no other employee IDs found, return None
- [x] **Step 1.3:** Run guard tests to verify: `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] **Step 1.4:** Run guard tests for allowed messages: `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`

## Part 2: The Agent State and Nodes (agent.py)

- [x] **Step 2.1:** Add imports at the top:
  - [x] `from typing import TypedDict`
  - [x] `from langgraph.graph import StateGraph, END`
  - [x] Import helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
  - [x] Import types: `from google.genai import types`
  - [x] Import time for measuring tool call duration
- [x] **Step 2.2:** Define the AgentState TypedDict with fields:
  - [x] `conversation: list` (list of types.Content)
  - [x] `reply: str` (the final answer text)
  - [x] `steps: list` (list of step dicts)
  - [x] `ai_calls: int` (count of AI calls made)
  - [x] `input_tokens: int` (sum of input tokens)
  - [x] `output_tokens: int` (sum of output tokens)
  - [x] `total_tokens: int` (sum of total tokens)
  - [x] `tool_results: list` (list of {"name": str, "data": any})
  - [x] `ai_call_count: int` (for the limit check, same as ai_calls)
  - [x] `last_tool_calls: list` (the tool calls from the last model response)
  - [x] `tools: list` (the MCP tools, passed through for model calls)
  - [x] `asker_id: str` (passed through for tool calls)
- [x] **Step 2.3:** Implement `model_node(state: AgentState) -> AgentState`:
  - [x] Call `await call_model(state["conversation"], state["tools"])`
  - [x] Store the result in a variable
  - [x] Increment `state["ai_call_count"]` by 1
  - [x] Increment `state["ai_calls"]` by 1
  - [x] Add result["usage_metadata"] tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
  - [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
  - [x] Append result["content"] to state["conversation"]
  - [x] Store result["tool_calls"] in state["last_tool_calls"]
  - [x] If result["text"] is not empty, set state["reply"] = result["text"]
  - [x] Return state
- [x] **Step 2.4:** Implement `tool_node(state: AgentState) -> AgentState`:
  - [x] Loop through state["last_tool_calls"]
  - [x] For each call, record the start time
  - [x] Try to call `await call_tool(session, call.name, call.args, state["asker_id"])`
  - [x] Store the result (or exception if it fails)
  - [x] Calculate seconds = time.time() - start
  - [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
  - [x] If the call succeeded, append `{"name": call.name, "data": result}` to state["tool_results"]
  - [x] Build a list of (call, result) tuples
  - [x] Append `tool_reply(calls_and_results)` to state["conversation"]
  - [x] Clear state["last_tool_calls"] to empty list
  - [x] Return state
- [x] **Step 2.5:** Implement `should_continue(state: AgentState) -> str`:
  - [x] If state["last_tool_calls"] is not empty AND state["ai_call_count"] < MAX_AI_CALLS, return "tools"
  - [x] Otherwise return "end"

## Part 3: The Agent Graph and Answer Function (agent.py)

- [x] **Step 3.1:** Build the graph inside `answer()`:
  - [x] Get the session from the parameter (it will be used in tool_node)
  - [x] Call `await list_tools(session)` to get the MCP tools
  - [x] Initialize the state dict with:
    - [x] conversation = `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] reply = ""
    - [x] steps = []
    - [x] ai_calls = 0, input_tokens = 0, output_tokens = 0, total_tokens = 0
    - [x] tool_results = []
    - [x] ai_call_count = 0
    - [x] last_tool_calls = []
    - [x] tools = the list from list_tools()
    - [x] asker_id = the parameter
  - [x] Create the StateGraph: `graph = StateGraph(AgentState)`
  - [x] Add nodes: `graph.add_node("model", model_node)` and `graph.add_node("tools", tool_node)`
  - [x] Set entry point: `graph.set_entry_point("model")`
  - [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
  - [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
  - [x] Compile the graph: `app = graph.compile()`
  - [x] Invoke the graph: `final_state = await app.ainvoke(state)`
  - [x] Extract and return the result dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Part 4: Fix and Integrate

- [x] **Step 4.1:** Realize that tool_node needs access to the session, which is not in state
  - [x] Refactor: make tool_node a closure inside answer() so it can access the session variable
  - [x] Or: add session to the state (but it's not serializable, so LangGraph may complain)
  - [x] Choose the closure approach: define `async def tool_node(state):` inside answer() after session is available
- [x] **Step 4.2:** Make model_node also a closure or define it at module level (it doesn't need session)
  - [x] Define model_node at module level since it only uses state
- [x] **Step 4.3:** Ensure all async functions are properly awaited
- [x] **Step 4.4:** Run the full test suite: `uv run pytest tests/test_module3b.py -v`

## Part 5: Verification

- [x] **Step 5.1:** Run manual check: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- [x] **Step 5.2:** Run manual check: `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033 only)
- [x] **Step 5.3:** Run manual check: `uv run ask.py "Show me E012's claims" --as E017` (should be refused with no AI or tool calls)
- [x] **Step 5.4:** Run check.py: `uv run check.py` (should pass all lines)

