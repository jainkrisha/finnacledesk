# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for token validation pattern

## Step 2: Implement `sign(payload, key)`
- [x] Convert payload to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal (`.hexdigest()`)

## Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature

## Step 4: Implement `check_token(token, key, now)` structure validation
- [x] Split the token by "." into parts
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from parts
- [x] Use regex to validate claim_id matches pattern `^EXP-\d+$`
- [x] Check that decision is exactly "approve" or "reject"
- [x] Check that expiry_str is all digits
- [x] Check that provided_signature is exactly 64 characters and all hex (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement `check_token(token, key, now)` signature verification
- [x] Rebuild the payload from the first three parts (claim_id.decision.expiry_str)
- [x] Call `sign(payload, key)` to compute the expected signature
- [x] Compare expected and provided signatures using `hmac.compare_digest(expected, provided)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token(token, key, now)` expiry check
- [x] Convert expiry_str to int
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 7: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters are: (new_status, 'manager', claim_id, 'manager_review')
- [x] Get the cursor's rowcount
- [x] Return `True` if rowcount == 1, `False` otherwise

## Step 8: Remove the NotImplementedError lines
- [x] Remove the `raise NotImplementedError(...)` line from each function

## Step 9: Verify imports and formatting
- [x] Check that all imports are at the top of the file
- [x] Ensure proper indentation and formatting
