# Execution Plan - Module 1

## Files to Change

### gemini_client.py
**What:** Fill in the body of `call_gemini(message_text, system_instruction)`

**Why:** This is the only file in scope. The skeleton imports, constants, error class, and `@traceable` decorator are already in place. We're adding the implementation inside the function.

**Changes:**
1. Add a helper function `_make_gemini_call()` that creates the client and calls `generate_content()`. This is what tenacity will retry.
2. Decorate the helper with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
3. Inside the helper, catch all exceptions, log them at INFO level, then re-raise so tenacity can retry
4. In `call_gemini()`, validate the API key first (raise `GeminiAPIError` if missing)
5. Record start time with `time.time()`
6. Call the helper function inside a try/except block
7. On success, extract `response.text`, `response.usage_metadata`, calculate duration, and return the dict
8. If tenacity exhausts retries, catch the final exception and raise `GeminiAPIError` with a formatted message
9. Handle missing fields gracefully (empty string for text, 0 for missing token counts)

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has complete coverage:
- `test_it_returns_the_answer` - checks reply field
- `test_it_returns_the_real_token_counts` - checks usage_metadata with all three counts
- `test_it_sends_the_question_and_the_instruction` - checks we pass model, contents, config correctly
- `test_it_reports_how_long_the_call_took` - checks duration field
- `test_a_failure_is_retried` - checks one failure leads to retry
- `test_it_gives_up_after_three_attempts` - checks exactly 3 attempts before GeminiAPIError
- `test_live_gemini_answers` - optional live test with real API (skipped by default)

After implementation, we'll run:
1. `uv run pytest tests/test_module1.py` (expect all pass except live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` (expect real answer with token counts)
3. `uv run check.py` (expect all 7 checks pass)

## What We Will Not Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the test file
- **Not adding** conversation history support (that's Module 3)
- **Not adding** image support (that's Module 2)
- **Not adding** custom retry strategies beyond what tenacity provides
- **Not adding** rate limiting or quota management (beyond basic retry)
- **Not adding** response streaming or async support
- **Not adding** prompt caching or conversation memory
- **Not changing** the `@traceable` decorator or its parameters
- **Not changing** library versions in `pyproject.toml`

## Implementation Order

1. First, write the helper function `_make_gemini_call()` with the retry decorator
2. Then, fill in `call_gemini()` body: validate key, time the operation, call helper, format response
3. Run the unit tests to verify behavior with fake Gemini
4. Run the CLI test with real Gemini to verify integration
5. Run `check.py` to verify the full system
