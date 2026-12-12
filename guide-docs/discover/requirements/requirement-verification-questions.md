# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed response
If Gemini returns a response object but with empty text or missing usage_metadata fields, should we:

**A) Treat it as a successful call and return what we got (even if reply is empty)**  
**B) Retry it like a failure (the response is not useful)**  
**C) Return empty string for reply, but zero for missing token counts**  
**D) Other (please describe)**

**Recommended:** A  
**Why:** The tests expect us to return whatever Gemini gives us. If Gemini says it used tokens but has no text, that's still a valid response we should report.

[Answer]: C. Return empty string for reply, but zero for missing token counts

---

## Question 2: What exceptions should trigger a retry?
When calling `client.models.generate_content()`, which exceptions should we catch and retry?

**A) All exceptions (RuntimeError, ValueError, network errors, everything)**  
**B) Only exceptions that look like temporary failures (503, timeout, rate limit)**  
**C) Any exception from genai or httpx libraries, but let other exceptions fail immediately**  
**D) Other (please describe)**

**Recommended:** A  
**Why:** The test uses `RuntimeError("503 The model is overloaded")` to simulate a retry scenario. For a student project, catching all exceptions and retrying is simpler and matches what the tests expect.

[Answer]: A. All exceptions (RuntimeError, ValueError, network errors, everything)

---

## Question 3: GeminiAPIError message after 3 failed attempts
When all 3 attempts fail, what message should `GeminiAPIError` contain?

**A) A generic message like "Gemini API unavailable after 3 attempts"**  
**B) The last exception's message (e.g., "503 The model is overloaded")**  
**C) A count of attempts plus the last error (e.g., "Failed after 3 attempts: 503 The model is overloaded")**  
**D) Other (please describe)**

**Recommended:** C  
**Why:** Gives the student and the logs the most useful information: how many times we tried and what went wrong. Handler.py will turn this into a friendly message for the user.

[Answer]: C. A count of attempts plus the last error (e.g., "Failed after 3 attempts: 503 The model is overloaded")

---

## Question 4: Duration measurement
The function returns `duration` in seconds. Should this include:

**A) Only the time of the final successful call**  
**B) The total time including all retry waits and failed attempts**  
**C) The sum of all attempt durations, excluding the wait time between retries**  
**D) Other (please describe)**

**Recommended:** B  
**Why:** Total elapsed time (including retries and waits) tells us the real user-facing latency. That's the number we care about for a help desk.

[Answer]: B. The total time including all retry waits and failed attempts

---

## Question 5: Should we log each retry attempt?
When a call fails and we retry, should `call_gemini()` log it?

**A) Yes, log each attempt with INFO level (e.g., "Attempt 1 failed, retrying...")**  
**B) Yes, but only log at WARNING or ERROR level**  
**C) No, stay silent and let tenacity handle it**  
**D) Other (please describe)**

**Recommended:** A  
**Why:** Logging helps the student see retries happening during development. The logger is already set up at INFO level in gemini_client.py.

[Answer]: A. Yes, log each attempt with INFO level (e.g., "Attempt 1 failed, retrying...")

---

## Question 6: Validating the API key
Should `call_gemini()` check that `GEMINI_API_KEY` exists before calling Gemini?

**A) Yes, raise GeminiAPIError immediately if the key is missing**  
**B) No, let genai.Client() fail naturally and catch that in the retry logic**  
**C) Yes, but only log a warning and try anyway**  
**D) Other (please describe)**

**Recommended:** B  
**Why:** Simpler code. If the key is missing, genai.Client() will raise an exception, the retry logic will catch it, and after 3 attempts we'll raise GeminiAPIError. The end result is the same.

[Answer]: A. Yes, raise GeminiAPIError immediately if the key is missing

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The `@traceable` decorator stays untouched** - LangSmith reads `usage_metadata` from the dict we return, so we just need to include it in the right format.

2. **Token field names match LangSmith's expectations** - The dict we return uses `input_tokens`, `output_tokens`, `total_tokens` (as seen in handler.py), read from Gemini's `prompt_token_count`, `candidates_token_count`, `total_token_count`.

3. **Tenacity decorator goes on a helper function, not on `call_gemini()` itself** - Because `call_gemini()` has the `@traceable` decorator and measures total duration, we'll wrap the actual Gemini call in a separate function that tenacity can retry.

4. **We time the whole operation, not individual attempts** - Using `time.time()` before and after the retry loop, so `duration` reflects the real user experience.

5. **The test's FakeClient is the contract** - It returns `SimpleNamespace` with `.text` and `.usage_metadata`, so that's the shape we expect from the real genai.Client.

Please fill in [Answer]: under each question with A, B, C, D, or your own description.
