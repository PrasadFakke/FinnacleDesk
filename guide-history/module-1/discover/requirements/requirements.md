# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini model, handle temporary failures with retries, and return the answer with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Send message to Gemini with system instruction
Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `tests/test_module1.py::test_it_sends_the_question_and_the_instruction` verifies the model name, contents, and config are passed correctly.

### FR2: Return Gemini's answer text
Extract the response text from `response.text` and return it in the dict as `reply`. If the response has no text or the field is missing, return an empty string `""`.

**Test:** `tests/test_module1.py::test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Return real token counts from Gemini's usage_metadata
Read three counts from `response.usage_metadata`:
- `prompt_token_count` → return as `input_tokens`
- `candidates_token_count` → return as `output_tokens`  
- `total_token_count` → return as `total_tokens`

If any field is missing, use `0` for that count. Return these in a nested dict `usage_metadata` with the three keys above. These numbers go to LangSmith for cost tracking, so never estimate or invent them.

**Test:** `tests/test_module1.py::test_it_returns_the_real_token_counts` verifies the counts match what Gemini returned.

### FR4: Retry on failure, up to 3 attempts total
If `generate_content()` raises any exception, retry the call. Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts in all
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s

Catch all exceptions during retry. Log each failure at INFO level (e.g., "Gemini call attempt 1 failed: <error>, retrying...").

**Test:** `tests/test_module1.py::test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR5: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a message in the format: `"Failed after 3 attempts: <last error message>"`. This exception is caught by `handler.py`, which shows a friendly message to the user.

**Test:** `tests/test_module1.py::test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failures.

### FR6: Return total duration including retries
Measure elapsed time from the start of `call_gemini()` to its return, including all retry attempts and wait times between them. Return this as `duration` in seconds (a float). This reflects the real user-facing latency.

**Test:** `tests/test_module1.py::test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR7: Validate API key before calling Gemini
Before creating the client, check that `os.getenv("GEMINI_API_KEY")` is not `None` and not an empty string. If it's missing, immediately raise `GeminiAPIError("GEMINI_API_KEY not found in environment")` without attempting any calls or retries.

**Test:** Covered by `check.py` and the live test, which assume the key is present.

## Guardrails

### G1: Never log, print, or write the API key
The key must stay in `.env` and be read only via `os.getenv("GEMINI_API_KEY")`. It must never appear in log messages, console output, or any file we write. The finish stage will check staged files for leaked keys.

**Test:** Manual check at Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (must find nothing).

### G2: Keep the @traceable decorator intact
The `@traceable` line above `call_gemini()` must not be changed. LangSmith reads `usage_metadata` from the dict we return to calculate cost. Any change to the decorator would break cost tracking.

**Test:** Visual inspection during code review and verification that LangSmith receives traces (outside module scope, but checked in later modules).

### G3: Only modify gemini_client.py
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) and the locked test file (`tests/test_module1.py`) must not be changed. Only the body of `call_gemini()` in `gemini_client.py` is in scope.

**Test:** Execution plan stage will document that only `gemini_client.py` changes.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module1.py` - all tests must pass except the `@pytest.mark.live` test, which is skipped without `RUN_LIVE=1`.

2. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a JSON response with a non-empty reply and usage showing input_tokens, output_tokens, total_tokens all > 0.

3. **Full system check:** Run `uv run check.py` - all 7 checks must pass, including "Gemini API" and "Handler Function" which exercise `call_gemini()` through the full stack.

4. **Key leak check:** At Finish, run the grep command on staged files - must find nothing.
