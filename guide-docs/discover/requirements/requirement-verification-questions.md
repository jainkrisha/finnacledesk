# Requirement Verification Questions - Module 1

## Question 1: Retry behavior when Gemini returns no text
If Gemini's response has no text (empty string or None), should we:
- **A) Return an empty string as the reply (recommended)** - The response succeeded; handler.py can check if the reply is empty
- B) Treat it as an error and retry
- C) Raise GeminiAPIError immediately
- D) Other (please describe)

**Recommendation:** A - A successful response with no text is still a success. The retry is for connection failures and 503 errors, not for empty responses. `handler.py` already handles the response, so it can check if needed.

[Answer]:Return the empty string as it is. Do not retry a successful response just because the text is empty.

---

## Question 2: What exceptions should trigger a retry?
Which errors should cause a retry (vs. failing immediately)?
- A) Only network errors (connection timeout, DNS failure)
- B) Only server errors (503, 500)
- **C) Any exception at all (recommended)** - Simplest: if `generate_content()` raises anything, retry it
- D) Other (please describe)

**Recommendation:** C - The docstring says "if a call fails" without listing specific errors. Retrying any exception is simpler and handles both network issues and server overload. After 3 attempts, we raise `GeminiAPIError` anyway.

[Answer]:Retry any exception from the call. Make at most 3 attempts in total, waiting 1 second and then 2 seconds between attempts using tenacity's exponential backoff.

---

## Question 3: Timing duration measurement
Should `duration` include:
- **A) Only the final successful call (recommended)** - Clearest for performance tracking
- B) All attempts, including failed retries - Shows the actual wait time the user experienced
- C) Other (please describe)

**Recommendation:** B - The user waits through all retry delays, so the total time (from first attempt to final success) is more honest. This is what `handler.py` will show as "seconds" in the usage report.

Actually, changing recommendation to **B** because it better represents the real user experience.

[Answer]:Include the total elapsed time, including all attempts, retries and waiting periods. Start the timer before the first attempt.

---

## Question 4: GeminiAPIError message after retries fail
What message should `GeminiAPIError` contain?
- **A) "Failed after 3 attempts" (recommended)** - Brief, doesn't expose internal details
- B) Include the last exception's message - Helps debugging but might confuse users
- C) "AI service unavailable" - Even more user-friendly
- D) Other (please describe)

**Recommendation:** A - Short and clear. `handler.py` already turns this into a friendly message for the user, so we don't need to make it too detailed.

[Answer]:After the third failed attempt, raise GeminiAPIError with a short message such as "Failed to reach Gemini after 3 attempts". The existing handler.py will convert it into a friendly response. Never log or print the API key or settings.

---

## Question 5: Token count field names in returned dict
The response's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, `total_token_count`. Should the returned dict use:
- **A) "input_tokens", "output_tokens", "total_tokens" (recommended)** - Matches what `handler.py` expects and standard industry terms
- B) Keep Gemini's names: "prompt_token_count", "candidates_token_count", "total_token_count"
- C) Other (please describe)

**Recommendation:** A - Looking at `handler.py`, it reads `tokens["input_tokens"]`, `tokens["output_tokens"]`, and `tokens["total_tokens"]`, so we must use those names.

[Answer]:Use standard field names, mapped directly from Gemini's response.usage_metadata:

prompt_token_count -> input_tokens
candidates_token_count -> output_tokens
total_token_count -> total_tokens

Never estimate or invent token counts. Do not handle missing usage_metadata specially.

---

## Assumptions

1. **The API key is always present in the environment** - If `GEMINI_API_KEY` is missing or empty, `genai.Client()` will handle the error (we don't check in advance).

2. **Tenacity's retry decorator wraps the actual API call** - We'll use `@retry` on a helper function that makes the call, so the duration measurement includes all retry time.

3. **The response always has `usage_metadata`** - Gemini's API returns token counts for successful responses. If it's missing, we let the code fail (don't invent zeros).

4. **`response.text` gives the reply** - Based on the fake client in the tests returning `SimpleNamespace(text="...")`, we read `response.text` for the answer.

5. **No streaming** - We use `generate_content()` and wait for the complete response, not streaming chunks.
