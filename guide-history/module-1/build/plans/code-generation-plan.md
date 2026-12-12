# Code Generation Plan - Module 1

## Steps

### Step 1: Create the retry-wrapped helper function `_make_gemini_call()`
- [x] Add a new function `_make_gemini_call(message_text: str, system_instruction: str, attempt_number: int)` above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] Inside the function:
  - Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call generate_content: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Return the response object
- [x] Wrap the entire function body in `try/except Exception as e` to log failures before re-raising for retry

**Why:** Tenacity's `@retry` decorator needs a function to wrap. By separating the actual API call into a helper, we can retry it while `call_gemini()` measures the total duration including all retries.

### Step 2: Add API key validation at the start of `call_gemini()`
- [x] At the very start of `call_gemini()`, add:
  ```python
  api_key = os.getenv("GEMINI_API_KEY")
  if not api_key or not api_key.strip():
      raise GeminiAPIError("GEMINI_API_KEY not found in environment")
  ```

**Why:** Your answer to Question 6 said to validate the key upfront. This fails fast before attempting any calls or retries if the key is missing.

### Step 3: Record start time and attempt the call
- [x] After key validation, record start time: `start_time = time.time()`
- [x] Add `attempt = 0` counter variable
- [x] Wrap the helper call in `try/except` to catch tenacity's final exception after 3 retries:
  ```python
  try:
      response = _make_gemini_call(message_text, system_instruction, attempt)
  except Exception as e:
      # All retries exhausted
      raise GeminiAPIError(f"Failed after 3 attempts: {str(e)}")
  ```

**Why:** We measure total time from start to finish. The try/except catches when tenacity gives up, and we convert it to `GeminiAPIError` with the message format from your answer to Question 3.

### Step 4: Extract response text with fallback for missing field
- [x] After successful call, extract text: `reply_text = getattr(response, "text", "")`
- [x] This handles both normal responses and cases where the text field is missing

**Why:** Your answer to Question 1 said to return empty string if the response has no text. Using `getattr` with a default is safer than accessing `.text` directly.

### Step 5: Extract token counts with fallbacks for missing fields
- [x] Get usage_metadata: `usage = getattr(response, "usage_metadata", None)`
- [x] Extract each count with fallback to 0:
  ```python
  input_tokens = getattr(usage, "prompt_token_count", 0) if usage else 0
  output_tokens = getattr(usage, "candidates_token_count", 0) if usage else 0
  total_tokens = getattr(usage, "total_token_count", 0) if usage else 0
  ```

**Why:** Your answer to Question 1 said to use 0 for missing token counts. This handles both missing usage_metadata and missing individual fields.

### Step 6: Calculate duration and return the result dict
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict:
  ```python
  return {
      "reply": reply_text,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why:** This matches the format that `handler.py` expects and that LangSmith reads for cost tracking.

### Step 7: Add logging for retry attempts in the helper function
- [x] In the helper's `except Exception as e` block, before re-raising:
  ```python
  logger.info(f"Gemini call attempt {attempt_number} failed: {e}, retrying...")
  ```
- [x] Update the helper signature to accept `attempt_number` parameter
- [x] In the `@retry` decorator, add `before=before_log(logger, logging.INFO)` to log each attempt

**Why:** Your answer to Question 5 said to log at INFO level. Tenacity has built-in logging support through `before_log`.

### Step 8: Run unit tests to verify
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass except the live test (skipped)

### Step 9: Run CLI test with real Gemini
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with real token counts > 0

### Step 10: Run full system check
- [x] Run `uv run check.py` and verify all 7 checks pass

## Implementation Notes

- The `@traceable` decorator on `call_gemini()` stays exactly as is - we don't touch that line
- The helper function `_make_gemini_call()` is private (starts with `_`) since it's only used internally
- Tenacity's `reraise=True` ensures the final exception reaches our try/except after 3 attempts
- Using `getattr()` with defaults is more robust than direct attribute access when fields might be missing
- The duration measurement wraps everything, so it includes retry waits (matching your answer to Question 4)
