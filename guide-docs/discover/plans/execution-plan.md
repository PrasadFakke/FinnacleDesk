# Execution Plan — Module 3b

## Files to Change

### 1. `guard.py`
**Current state:** Contains an empty `refusal_for()` function that raises NotImplementedError.

**Changes:**
- Import `re` for regex matching
- Implement `refusal_for(text: str, asker_id: str) -> dict | None`:
  - Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs in the text
  - Compare each found ID (case-insensitive) against the asker's ID
  - If any ID is different from the asker's, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - Otherwise return None

**Why this order:** The guard is simpler (one function, no async, no LangGraph) so I'll complete it first. It has no dependency on the agent.

### 2. `agent.py`
**Current state:** Contains an empty `answer()` function that raises NotImplementedError. Already imports `model_tools` (not used yet) and defines `MAX_AI_CALLS = 4`.

**Changes:**
- Import the needed pieces: `from langgraph.graph import StateGraph, END` and `from typing import TypedDict`
- Import or access the helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from model_tools
- Define the state TypedDict with fields: conversation (list), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), ai_call_count (int), last_tool_calls (list)
- Implement `model_node(state)`: calls the model with the conversation and tools, appends the AI step, increments ai_call_count, updates tokens, appends the model's Content to conversation, stores tool_calls in last_tool_calls, returns the updated state
- Implement `tool_node(state)`: for each tool call, calls call_tool() and records the result, appends tool steps, appends tool_reply() to conversation, returns the updated state
- Implement `should_continue(state)`: returns "tools" if last_tool_calls is not empty and ai_call_count < MAX_AI_CALLS, else "end"
- Build the graph: create StateGraph, add model_node and tool_node, set model_node as entry point, add conditional edge from model_node to tool_node or END, add edge from tool_node back to model_node, compile
- Implement `answer(session, text, asker_id)`: initialize state with the user's message, list tools, invoke the graph, extract the final reply (or "" if no text), return the dict with reply, steps, counters, and tool_results

**Why this order:** After the guard works, the agent is the only remaining piece. It's self-contained in one file.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already covers:
- Guard refuses messages with other employee IDs
- Guard allows messages with no ID or the asker's own ID
- Refused messages make no AI call and no tool call
- Agent calls tools then answers
- Steps are in the correct order
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat route work

I will run these tests after implementing the code.

## What I Will Not Do

- **Change handler.py, model_tools.py, mcp_runtime.py, or tests/test_module3b.py**: These are given and already work.
- **Add conversation memory**: The agent starts fresh with each message. Memory across turns is out of scope.
- **Add clarification questions back to the user**: If the question is ambiguous, the agent does its best or suggests contacting Finance. It does not ask follow-up questions.
- **Build an allow-list**: All cross-employee queries are refused. A YAML config to allow Finance team or managers to see others' claims is in the full build, not this module.
- **Change the LangGraph version**: It stays at 1.2.16 as pinned in pyproject.toml.

## Order of Work

1. Implement `guard.refusal_for()` in guard.py
2. Run the guard tests to verify it works
3. Implement the agent in agent.py:
   - Define the state TypedDict
   - Write model_node
   - Write tool_node
   - Write should_continue
   - Build the graph
   - Write the answer function that ties it together
4. Run all tests in test_module3b.py
5. Run the manual checks with ask.py
6. Run check.py

