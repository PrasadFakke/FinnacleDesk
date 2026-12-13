# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a tool to the MCP server that lets an employee see their own expense claims through the AI desk, with absolute security: no employee can ever see another employee's claims, regardless of how the question is worded.

## Functional Requirements

**FR1: Personal claims only**
The tool returns expense claims for the employee who is asking, identified by their employee_id. The tool reads who is asking from the system (the request metadata), never from the AI model's arguments.

**FR2: Sorted newest first**
Claims are sorted by expense_date descending, so the most recent expense appears first in the list.

**FR3: Complete claim data**
Each claim includes all fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount (as a number in rupees), status, decided_by (empty string if blank), and submitted_on. Dates are formatted as YYYY-MM-DD.

**FR4: No input parameters**
The tool accepts zero inputs. A Pydantic model with no fields enforces this, so the AI model has no way to specify an employee_id or any other parameter.

**FR5: Clear tool description**
The tool's docstring describes what it returns, the format of each field, that amounts are in rupees, and that it takes no input. This description is what the AI model sees when deciding whether to use the tool.

**FR6: Error handling**
If the request has no asker_id in its metadata, the tool raises an error stating that the asker is missing. If the CSV file doesn't exist, the tool raises an error. If an employee has no claims (or doesn't exist), the tool returns an empty list.

## Guardrails

**G1: Asker isolation**
The asker_id comes exclusively from `ctx.request_context.meta.asker_id`, read with `getattr()`. It is never a tool parameter, never inferred from the message, and never optional. The desk sets it; the model never sees it. This prevents the model from requesting another employee's claims.

**G2: Output stream protection**
All logging uses stderr (Python's `logging` module). Nothing writes to stdout, because the MCP server uses stdout for the protocol. A single print statement would break the connection.

**G3: Library version lock**
The tool uses `mcp` 1.30.0 as pinned in `pyproject.toml`. No other version is used or suggested.

## How Each Requirement Will Be Tested

**FR1 test:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies only claim EXP-0033 is returned.

**FR2 test:** `test_claims_come_newest_first` calls the tool as E012 and checks that EXP-0031 (expense_date 2026-12-02) appears before EXP-0027 (expense_date 2026-11-20).

**FR3 test:** `test_each_claim_has_the_described_fields` checks that all 8 fields exist and that expense_date is in YYYY-MM-DD format.

**FR4 test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and confirms it has no properties.

**FR5 test:** Manual inspection of the docstring in `server.py` during code review.

**FR6 test:** `test_a_call_with_no_asker_is_refused` calls the tool without metadata and checks that it fails with an error mentioning "asker". `test_an_unknown_employee_gets_no_claims` calls as E999 and expects an empty list.

**G1 test:** Code inspection confirms `getattr(ctx.request_context.meta, "asker_id", None)` is used and no Pydantic field accepts employee_id.

**G2 test:** Code inspection confirms only `logger` is used for output.

**G3 test:** `uv run check.py` verifies the library version.

**Integration tests:** `uv run tools_check.py --as E017` and `--as E012` verify real end-to-end behavior.
