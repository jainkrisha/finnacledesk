# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a message to Google's Gemini API, returning the reply with accurate token counts for cost tracking. The function must handle temporary service issues by retrying failed calls.

## Functional Requirements

### FR1: Call Gemini API
Call `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with:
- `model=MODEL_NAME` (the string `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt telling Gemini it's FinnacleDesk)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, contents, and config are passed correctly.

### FR2: Return reply and accurate token counts
Return a dict with three keys:
- `reply`: the text from `response.text`, or empty string if none
- `usage_metadata`: a dict mapping Gemini's token counts to standard names:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- `duration`: total elapsed seconds from start to finish, including all retry delays

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_returns_the_real_token_counts` verifies token counts come from `usage_metadata`, not invented values. `test_it_reports_how_long_the_call_took` checks the duration is a non-negative number.

### FR3: Retry on failure
If `generate_content()` raises any exception, retry the call. Make at most 3 attempts total, using tenacity's retry decorator with:
- `stop_after_attempt(3)` - stop after the third attempt
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1 second before the second attempt, 2 seconds before the third

If all 3 attempts fail, raise `GeminiAPIError` with a brief message such as "Failed to reach Gemini after 3 attempts".

**Test:** `test_a_failure_is_retried` verifies a single failure triggers a retry that succeeds. `test_it_gives_up_after_three_attempts` verifies we stop after 3 attempts and raise `GeminiAPIError`.

## Guardrails

### G1: Never expose the API key
The key is read from the environment variable `GEMINI_API_KEY` only. It must never be printed to logs, written to files, or included in error messages.

**How enforced:** Use `os.getenv("GEMINI_API_KEY")` to pass the key directly to `genai.Client()`. No logging or printing of the key variable. The Finish stage's key check will scan staged files to confirm no key was committed.

### G2: Use real token counts only
Token counts drive LangSmith's cost tracking. Never estimate, calculate, or invent token values. If `usage_metadata` is missing, let the code fail rather than returning zeros.

**How enforced:** Read counts directly from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`. No fallback or default values.

### G3: Preserve the tracing decorator
The `@traceable` line above `call_gemini()` must remain unchanged so LangSmith receives the token counts and cost data.

**How enforced:** Only edit the function body. The decorator, imports, and `MODEL_NAME` are given and must not change.

## Testing Strategy
- **Unit tests:** `tests/test_module1.py` runs with a fake Gemini client (no API key needed). Tests verify the reply, token counts, retry logic, and that we stop after 3 attempts.
- **Live test:** `test_live_gemini_answers` calls the real API when `RUN_LIVE=1`. Skipped by default.
- **Integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question and prints the response with token counts.
- **System check:** `uv run check.py` verifies the entire flow from handler through Gemini and back.
