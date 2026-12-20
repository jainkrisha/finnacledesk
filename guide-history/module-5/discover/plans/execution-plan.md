# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`** — Compute HMAC-SHA256 and return as 64 hex characters
2. **`make_token(claim_id, decision, expires_at, key)`** — Join the parts with dots and append the signature
3. **`check_token(token, key, now)`** — Parse the token, validate structure with regex, verify signature with `hmac.compare_digest`, check expiry
4. **`record_decision(conn, claim_id, new_status)`** — Execute one UPDATE with a WHERE clause that includes `status = 'manager_review'`, return True if rowcount is 1

Each function is independent. I'll implement them in order: `sign` first (simplest), then `make_token` (uses `sign`), then `check_token` (most complex, uses `sign`), then `record_decision` (database operation).

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module (10 test functions)
2. **`uv run pytest`** — All tests including earlier modules
3. **`uv run approvals.py list`** — Show a waiting claim with links (file RC-10 as E013 if needed)
4. **`uv run approvals.py decide "<approve link>"`** — Record a decision and confirm it's idempotent
5. **`uv run check.py`** — Linting and code quality checks

## What Will Not Be Done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- No new web pages or terminal commands
- No changes to the database schema
- No logging or error messages beyond what the function contracts require
- No additional test files (the locked tests are sufficient)
