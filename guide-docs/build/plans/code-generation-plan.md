# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Define the nested retry helper function
- [x] Inside `call_gemini()`, define a nested function `_call_with_retry()` that takes no parameters
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This helper will access `message_text` and `system_instruction` from the outer function's scope

**Why nested:** The constraint requires only the function body to change. A nested function keeps all changes inside `call_gemini()` without adding module-level functions.

### Step 2: Implement the API call in the helper
- [x] Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object
- [x] No error handling in the helper - let exceptions propagate so tenacity can retry them

**Why no error handling:** Tenacity's `@retry` decorator catches any exception and retries. We want all exceptions to trigger retries.

### Step 3: Extract reply text from the response
- [x] Read `response.text` to get the reply
- [x] If `response.text` is None or missing, use empty string `""`
- [x] Store in a variable `reply_text`

**Why handle None:** The response might not have text. We return empty string as agreed in the requirements.

### Step 4: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` → `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` → `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` → `total_tokens`
- [x] Build the `usage_metadata` dict with these three keys

**Why no defaults:** Guardrail G2 requires real counts only. If `usage_metadata` is missing, we let the code fail.

### Step 5: Measure duration and call the helper
- [x] At the start of `call_gemini()`, record `start_time = time.time()`
- [x] Wrap the call to `_call_with_retry()` in a try/except block
- [x] In the try block: call `response = _call_with_retry()`
- [x] After getting the response, extract reply and token counts (steps 3-4)
- [x] Calculate `duration = time.time() - start_time`

**Why measure at the outer level:** Duration must include all retry delays. Starting the timer before calling the helper and stopping after success captures the total time.

### Step 6: Handle retry exhaustion
- [x] In the except block, catch `Exception` (tenacity raises `RetryError` when retries are exhausted, but we catch broadly)
- [x] Raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`
- [x] The duration is not returned on failure (exception propagates immediately)

**Why catch Exception:** Tenacity wraps failures in `RetryError`. Catching `Exception` is simpler and handles unexpected errors too.

### Step 7: Return the result dict
- [x] Return a dict with three keys:
  - `"reply"`: the reply text string
  - `"usage_metadata"`: the dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: the float representing seconds elapsed

**Why this structure:** `handler.py` expects exactly these keys and field names.

## Verification Steps

### After writing the code:
- [x] Run `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a reply with token counts
- [x] Run `uv run check.py` - all checks must pass

## Code Changes Summary

**File:** `gemini_client.py`  
**Lines:** ~32-37 (the function body only)  
**What's preserved:** All imports, `MODEL_NAME`, `GeminiAPIError` class, `@traceable` decorator, function signature  
**What changes:** Only the function body, replacing `raise NotImplementedError(...)`

## Constraints Confirmed
✓ Retry helper is a nested function inside `call_gemini()`  
✓ No changes outside the function body  
✓ All existing imports, decorators, constants preserved  
✓ No changes to test files  
✓ No changes to handler.py, main.py, ask.py, check.py, ui/
