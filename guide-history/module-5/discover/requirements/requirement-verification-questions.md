# Requirement Verification Questions: Module 5

## Question 1: Token structure validation strictness
When validating a token's structure in `check_token()`, how strict should the claim ID pattern be?

**A. Accept only "EXP-" followed by exactly 4 digits (EXP-0001 to EXP-9999)** — Matches the pattern shown in tests and context  
**B. Accept "EXP-" followed by any number of digits** — More flexible for future growth  
**C. Accept any claim ID format, only checking that it has no dots** — Very flexible  
**D. Other (please describe)**

**Recommended: A** — The tests use EXP-0035, and being strict about the format prevents accepting malformed tokens.

[Answer]:The tests use EXP-0035, and being strict about the format prevents accepting malformed tokens.

---

## Question 2: Signature comparison edge cases
If the token is too short to have a signature (e.g., only three parts), how should `check_token()` handle it?

**A. Return ("invalid", "", "") immediately when parsing fails** — Clean early exit  
**B. Try to extract what's there and compare an empty signature** — Still goes through comparison  
**C. Raise an exception** — Fails loudly  
**D. Other (please describe)**

**Recommended: A** — The docstring says "wrong form" returns invalid, and an early exit is clearest.

[Answer]:The docstring says "wrong form" returns invalid, and an early exit is clearest.

---

## Question 3: Expiry boundary behavior
The test shows that a token is expired when `now >= expires_at`. Should we confirm this is "at or after" (not just "after")?

**A. Yes, expired when now >= expires_at (at or after)** — Matches the test  
**B. No, expired only when now > expires_at (strictly after)** — Gives an extra second  
**C. Other (please describe)**

**Recommended: A** — The test explicitly checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, so a token expires at its expiry time, not after.

[Answer]:The test explicitly checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, so a token expires at its expiry time, not after.

---

## Question 4: record_decision return value when no row exists
If the claim_id doesn't exist in the database at all, what should `record_decision()` return?

**A. False (same as "already decided")** — Treats missing and already-decided the same  
**B. Raise an exception** — Caller should know the claim exists  
**C. True (pretend it worked)** — Not honest  
**D. Other (please describe)**

**Recommended: A** — The row count will be 0, so the function naturally returns False. The test checks "not waiting" with status 'refused', which returns False.

[Answer]:The row count will be 0, so the function naturally returns False. The test checks "not waiting" with status 'refused', which returns False.

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **Token parts are always joined with a single dot** — The token format is exactly `claim_id.decision.expiry.signature` with single dots between parts.

2. **The decision in a token is always "approve" or "reject" (lowercase)** — The tests and `approvals.py` use these exact strings.

3. **The expiry is always a valid integer timestamp** — It represents seconds since Unix epoch (1970-01-01 UTC).

4. **The signature is always exactly 64 hexadecimal characters (lowercase)** — HMAC-SHA256 produces 32 bytes = 64 hex chars.

5. **record_decision updates only the status and decided_by columns** — It doesn't touch other claim fields.

6. **The connection in record_decision is already in a transaction** — The function doesn't call BEGIN or COMMIT.

Please fill in your answers and I'll write the requirements document.
