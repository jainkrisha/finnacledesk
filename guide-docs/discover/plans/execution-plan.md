# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)`.

**Current state:** The function raises `NotImplementedError`. The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator are already in place.

**Changes needed:**
- Create a helper function decorated with `@retry` from tenacity
- Inside the helper: create `genai.Client`, call `generate_content()`, extract reply text and token counts
- In `call_gemini()`: record start time, call the helper, calculate duration, return the dict with reply, usage_metadata, and duration
- If all retries fail, catch tenacity's exception and raise `GeminiAPIError` with a brief message

**Lines affected:** Approximately lines 32-37 (the function body only).

## Tests

### Existing tests (locked file - will not change)
`tests/test_module1.py` contains 7 tests:
1. `test_it_returns_the_answer` - verifies the reply text
2. `test_it_returns_the_real_token_counts` - verifies token counts match usage_metadata
3. `test_it_sends_the_question_and_the_instruction` - verifies model, contents, config
4. `test_it_reports_how_long_the_call_took` - verifies duration is a number >= 0
5. `test_a_failure_is_retried` - verifies retry on failure
6. `test_it_gives_up_after_three_attempts` - verifies 3 attempts max
7. `test_live_gemini_answers` - calls real API (skipped unless RUN_LIVE=1)

All tests use a fake Gemini client except the live test.

### New tests (optional)
None planned. The existing tests cover the requirements completely.

## Integration Points

### Input
`handler.py` calls `call_gemini(message_text, system_instruction)` where:
- `message_text` is the user's question (string)
- `system_instruction` is the FinnacleDesk prompt (string)

### Output
Returns a dict:
```python
{
    "reply": str,  # response.text or ""
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float  # seconds
}
```

### Error handling
Raises `GeminiAPIError` after 3 failed attempts. `handler.py` catches this and returns a friendly message to the user.

### Tracing
The `@traceable` decorator on `call_gemini()` sends the returned dict to LangSmith. The decorator reads `usage_metadata` to calculate cost.

## What We Will Not Do

1. **Not changing any other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged.

2. **Not adding logging of the API key:** We'll use the key but never log or print it.

3. **Not handling missing usage_metadata:** If Gemini's response lacks token counts, we let the code fail rather than inventing zeros.

4. **Not implementing streaming:** We wait for the complete response from `generate_content()`.

5. **Not checking the API key before calling:** If the key is missing, `genai.Client()` will raise an error, which will be retried and eventually raise `GeminiAPIError`.

6. **Not adding extra tests:** The locked test file covers everything.

## Order of Work

1. Write the helper function with the `@retry` decorator that calls Gemini
2. Fill `call_gemini()` to measure duration, call the helper, and handle failures
3. Run `uv run pytest tests/test_module1.py` to verify all tests pass
4. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real API
5. Run `uv run check.py` to verify the full integration
