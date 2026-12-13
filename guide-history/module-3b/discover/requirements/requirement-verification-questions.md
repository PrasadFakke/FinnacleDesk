# Requirements Verification Questions — Module 3b

Before I write the requirements, here are my questions about the guard and agent behavior:

## Q1: Staff ID pattern matching
When checking for staff IDs in the message text, which of these patterns should trigger the guard?
- **A. Only exact format E### or e### (three digits)** — matches E012, e012, E017, but not E12 or E1234
- B. Any letter E followed by any number of digits — matches E12, E012, E0123
- C. The word boundary pattern \bE\d{3}\b case-insensitive — matches E012 anywhere in text
- D. Other (please describe)

**My recommendation: A** — The employees.csv file shows all IDs are E### format with exactly three digits. This is precise and avoids false positives from text like "We need 3 engineers" or "section E12".

[Answer]: D) Match the letter E (case-insensitive) followed by 3 or 4 digits as a whole word (`\b[Ee]\d{3,4}\b`), so E012, e012, and E1234 are caught while harmless words like "e12x" are ignored.

## Q2: What if multiple staff IDs appear?
If a message contains "Compare E012's claims with E013's claims", what should the guard do?
- **A. Refuse if ANY ID other than the asker's appears** — refuses when it finds E012 or E013 for asker E017
- B. Refuse only if ALL IDs are different from the asker's — allows the message if E017 is mentioned along with E012
- C. Count how many different IDs appear and refuse if more than one
- D. Other (please describe)

**My recommendation: A** — The simplest rule and the safest: any mention of another employee's ID is refused. This matches the guardrail "a question about another employee's claims is refused".

[Answer]: A)

## Q3: Refusal message tone
The refusal needs a title and a reason. What tone should they have?
- **A. Direct and professional** — "Access restricted" / "You can only view your own expense claims."
- B. Apologetic and explanatory — "Sorry, I can't help with that" / "For privacy reasons, I can only show your own claims. Please contact Finance if you need information about other employees' claims."
- C. Brief and technical — "Unauthorized" / "Staff ID not permitted"
- D. Other (please describe)

**My recommendation: A** — Clear and respectful without over-apologizing. The student can see the structure and understand the boundary.

[Answer]: D) Title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." Do not repeat the other person's ID.

## Q4: When the agent hits the 4-call limit
If the model keeps asking for tools and reaches MAX_AI_CALLS = 4, what should the reply contain?
- **A. Return empty string "" for reply** — as the task description says: "the reply is '' if it stopped at the limit without one"
- B. Return a message like "I couldn't complete this request within the allowed steps. Please contact Finance."
- C. Return whatever text the model provided in its last call, even if incomplete
- D. Other (please describe)

**My recommendation: A** — The task is explicit: reply is "" when stopped at the limit. The handler.py already substitutes this with FINANCE_TEAM_REPLY = "I couldn't answer that here. Please contact the Finance team."

[Answer]: A)

## Q5: LangGraph state structure
What fields should the agent's state TypedDict contain?
- **A. Minimum needed: conversation (list of Content), reply (str), steps (list), usage counters, tool_results (list)** — just what the return dict needs, plus conversation for the loop
- B. Add tracking fields like ai_call_count, should_continue — explicit loop control
- C. Separate lists for each piece: ai_steps, tool_steps, all_tool_calls — combine them at the end
- D. Other (please describe)

**My recommendation: A** — Keep the state shape close to what we return. LangGraph expects nodes to update state directly, so having the return fields in state makes the final step trivial. Add ai_call_count for the limit check.

[Answer]: A)

## Q6: Edge routing logic
After a model call, the edge decides whether to call tools or finish. What condition should it check?
- **A. Go to tools if tool_calls is not empty AND ai_call_count < MAX_AI_CALLS; otherwise finish** — enforces both the tool request and the limit
- B. Go to tools only if tool_calls is not empty, check the limit inside the model step — split the logic
- C. Always go to tools after model; the tool step returns immediately if there are no calls — simpler edges
- D. Other (please describe)

**My recommendation: A** — The edge is the right place for routing logic. Checking both conditions there keeps the nodes focused on their work (call model, call tools) and makes the graph's flow explicit.

[Answer]: A)

---

## Assumptions I am making

1. **The MCP server is already running and has the two tools**: `search_handbook` and `get_my_expense_claims` as mentioned in the context. The agent will list them with `list_tools(session)` at the start.

2. **The given helper functions work as documented**: I will use `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, and `tool_step()` exactly as `model_tools.py` exports them, without reimplementing their logic.

3. **LangGraph 1.2.16 API**: I will use `StateGraph`, `add_node()`, `add_edge()`, `add_conditional_edges()`, `set_entry_point()`, and `compile()` as they work in that version. The state must be a TypedDict (or dict), and nodes are async functions that take and return state.

4. **Staff IDs in the system are always three digits**: The employees.csv file shows IDs like E012, E017, E033. I will not handle legacy formats or future expansions unless you tell me otherwise.

5. **The conversation starts with the user's message**: As the task description says, I will initialize the conversation as `[types.Content(role="user", parts=[types.Part(text=text)])]` and append the model's replies and tool results as the loop runs.

6. **Tool results structure**: Each tool returns JSON data. I will record them as `{"name": tool_name, "data": result}` in the tool_results list, where `result` is what `call_tool()` returned (not the raw MCP response).

7. **Error handling for tools**: If a tool call fails, `call_tool()` raises an exception. The tool step will catch it, record the error in the step's detail, and continue. The model sees the error in `tool_reply()` as `{"error": str(exception)}`.

8. **Tokens and seconds**: I will sum up `input_tokens`, `output_tokens`, `total_tokens` from each AI call's `usage_metadata`, and record seconds for each step as they happen. These match what LangSmith traces show.

