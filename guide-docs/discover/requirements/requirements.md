# Requirements: Module 5 — Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that protect manager approval links with cryptographic signatures and ensure only the first decision is recorded, even when two requests arrive at the same moment.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a signature using HMAC-SHA256. The payload is treated as UTF-8 text, and the result is 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for "EXP-0035.approve.1800172800" with a known key matches the expected hex string, that different inputs produce different signatures, and that all characters are valid hex.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works` checks that a token has exactly four dot-separated parts and that `check_token` accepts it.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` if the token is well-formed and the signature is correct. A well-formed token has four parts: a claim ID matching "EXP-" followed by digits, a decision of "approve" or "reject", an expiry as digits, and a signature of 64 hex characters. If the structure is wrong or the signature doesn't match, return `("invalid", "", "")`. Compare signatures with `hmac.compare_digest` to prevent timing attacks.

**Test:** `test_a_changed_letter_is_refused` changes one character in the claim ID, decision, expiry, or signature, and all are refused. `test_a_link_signed_with_another_key_is_refused` checks that a token made with a different key is invalid. `test_a_badly_formed_token_is_refused` checks empty strings, tokens with too few parts, wrong decision values, and nonsense.

### FR4: Check expiry
If the token is well-formed and the signature is correct, but `now >= expires_at`, return `("expired", claim_id, decision)` instead of "ok".

**Test:** `test_an_expired_link_is_refused` checks that a token with an expiry in the past returns "expired", and that a token whose expiry equals `now` is also expired.

### FR5: Record the manager's decision atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to 'manager', but only if the claim's current status is 'manager_review'. It returns `True` if a row was updated (this click was first) and `False` if no row changed (the claim was already decided or doesn't exist). The function uses one UPDATE with a WHERE clause that includes `status = 'manager_review'`, and checks the row count to decide the return value. It does not commit; the caller owns the transaction.

**Test:** `test_the_first_click_records_the_decision` calls `record_decision` once and checks that the status and decided_by are updated. `test_a_second_click_changes_nothing` calls it twice with different decisions; the second returns False and the status stays at the first decision. `test_a_claim_that_is_not_waiting_is_never_changed` sets the status to 'refused' first; calling `record_decision` returns False and the status stays 'refused'.

## Guardrails

**G1: Signatures cannot be forged.** Changing any character in the claim ID, decision, expiry, or signature makes the token invalid. The signature is HMAC-SHA256 made with a secret key that only the desk holds.

**Enforcement:** `check_token` validates the structure with a regex and recomputes the signature, comparing with `hmac.compare_digest`. If the check fails, the link is refused.

**G2: The first decision is permanent.** If two requests arrive at the same moment (one clicking Approve, one clicking Reject), only the first one records a decision; the second changes nothing.

**Enforcement:** `record_decision` uses one SQL UPDATE whose WHERE clause includes `status = 'manager_review'`. The database handles concurrency. The first request changes the status from 'manager_review' to 'approved' or 'rejected', so the second request's WHERE clause matches zero rows.

**G3: The secret key never leaves the system.** The key is never logged, printed, or committed to version control.

**Enforcement:** `links.py` receives the key as a parameter and uses it only for `hmac.new()`. It never prints or returns it. `data/approval.key` is already in `.gitignore`.

## How Each Requirement Will Be Tested

- **FR1, FR2, FR3, FR4:** Run `uv run pytest tests/test_module5.py`. Every test must pass.
- **FR5:** The same test suite includes three tests for `record_decision` with an in-memory database.
- **Integration test:** Run `uv run approvals.py list` to see a waiting claim with links, then `uv run approvals.py decide "<approve link>"` to record the decision. Running the same command again prints "Decision already recorded".
- **Code quality:** Run `uv run check.py` to verify no linting errors.
- **Key safety:** Run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. It should find nothing (or print nothing if grep exits with no matches).
