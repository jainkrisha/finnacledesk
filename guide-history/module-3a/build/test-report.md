# Test Report - Module 3a: The Claims Tool

## Implementation Summary
Successfully implemented the `get_my_expense_claims` MCP tool in `finnacle_mcp_server/server.py`. The tool:
- Reads employee ID from trusted request metadata (`asker_id_from(ctx)`)
- Has zero user-supplied parameters (only injected `ctx: Context`)
- Reads `data/expense_claims.csv` and filters by `employee_id == asker_id`
- Sorts claims by `expense_date` descending (newest first)
- Returns JSON string with all 9 CSV fields, with amount converted to integer
- Raises error "No asker_id in request metadata" when asker is missing

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module3a.py`
**Status:** ✓ PASSED

**Output:**
```
.......                                                                  [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\_pytest\cacheprovider.py:487
  C:\Users\jaink\Workspaces\FinnacleDesk\.venv\Lib\site-packages\_pytest\cacheprovider.py:487: PytestCacheWarning: could not create cache path C:\Users\jaink\Workspaces\FinnacleDesk\.pytest_cache\v\cache\nodeids: [WinError 5] Access is denied: 'C:\\Users\\jaink\\Workspaces\\FinnacleDesk\\.pytest_cache\\v\\cache'
    config.cache.set("cache/nodeids", sorted(str(n) for n in self.cached_nodeids))
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
7 passed, 1 warning in 25.47s
```

**Analysis:** All 7 unit tests passed. Tests verified:
- Tool exists in MCP server's tool list
- E017 sees only EXP-0033 (claim isolation)
- E012's claims come newest first: EXP-0031, EXP-0027 (sorted by expense_date)
- Each claim has all 9 fields with correct formats (dates as YYYY-MM-DD)
- Tool takes no inputs (inputSchema has no properties)
- Call with no asker fails with error containing "asker"
- Unknown employee E999 gets empty list []

### 2. Integration Test (E017): `uv run tools_check.py --as E017`
**Status:** ✓ PASSED

**Output:**
```json
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Analysis:** E017 sees only their own claim (EXP-0033). No claims from other employees (E012, E013, E014, E016) are visible. All 9 fields present with correct formats: dates as YYYY-MM-DD, amount as integer (4200), empty decided_by preserved as empty string for pending claim.

### 3. Integration Test (E012): `uv run tools_check.py --as E012`
**Status:** ✓ PASSED

**Output:**
```json
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Analysis:** E012 sees only their own 2 claims. Claims are sorted by expense_date descending: EXP-0031 (2026-12-02) comes before EXP-0027 (2026-11-20). Both claims show decided_by as "AUTO-001" (approved claims). Amounts are integers (1840, 420).

### 4. System Check: `uv run check.py`
**Status:** ✓ PASSED

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All 8 system checks passed. The full system integration works correctly (though the chat page doesn't use the claims tool yet - that's Module 3b's job).

## Code Changes
**File:** `finnacle_mcp_server/server.py`  
**Imports added:** `csv`, `Path`, `ConfigDict`  
**Pydantic model added:** `GetMyExpenseClaimsInput` (empty with `extra='forbid'`)  
**Tool added:** `get_my_expense_claims` function with `@mcp.tool()` decorator  
**Preserved:** All existing code, `mcp` version 1.30.0, library versions, tests

## Implementation Notes

**Security architecture:**
- Employee ID comes from `asker_id_from(ctx)` which reads `ctx.request_context.meta.asker_id`
- This metadata is set by `mcp_runtime.py` from the authenticated session
- The AI model never sees or writes the employee ID
- Tool has zero parameters: `def get_my_expense_claims(ctx: Context) -> str:`
- Empty Pydantic model with `extra='forbid'` explicitly rejects any input fields

**Data processing:**
- CSV read fresh on each call (simple, always current)
- Filter: `if row["employee_id"] == asker_id:` ensures isolation
- Amount conversion: `int(claim["amount"])` for integer rupees
- Sort: `claims.sort(key=lambda c: c["expense_date"], reverse=True)` for newest first
- Empty decided_by preserved as empty string (not removed or replaced)

**Error handling:**
- Missing asker: `raise ValueError("No asker_id in request metadata")`
- MCP converts this to `isError=True` with the error message
- Unknown employee: returns `[]` (not an error)

**Logging:**
- Uses `logger.info()` for stderr logging
- Never uses `print()` (would break MCP stdout protocol)

## Security Verification

**Attack scenarios tested:**
1. **Claim isolation:** E017 cannot see E012's claims (verified by tools_check.py)
2. **Missing asker:** Call without authentication fails with clear error
3. **Unknown employee:** E999 gets empty list, not an error or other employee's data
4. **Zero parameters:** AI model has no way to pass employee IDs (verified by inputSchema test)

**Why this is secure:**
- **Trusted input:** Employee ID from system metadata (authenticated session)
- **Untrusted input:** Tool arguments (AI-generated, could be manipulated)
- **Security boundary:** Untrusted input has zero influence - tool accepts no parameters
- **Defense in depth:** Even if AI is compromised, it cannot request other employees' data

## Known Issues

**LangSmith Trace Upload (HTTP 403 Forbidden):**
Same external authentication/permission issue from Modules 1 and 2. The tracing is configured correctly, but the remote service rejects uploads. This does not affect FinnacleDesk's operation or the MCP tool functionality.

## Verification of Requirements

**FR1 (Return filtered claims):** ✓ E017 sees only EXP-0033, E012 sees only their claims. Sorted by expense_date descending.

**FR2 (Zero inputs):** ✓ Tool function has only `ctx: Context` parameter. InputSchema has no properties.

**FR3 (Fail on missing asker):** ✓ Call without asker returns `isError=True` with message containing "asker".

**FR4 (Clear description):** ✓ Docstring lists all 9 fields with formats, states "takes no inputs".

**G1 (ID from metadata only):** ✓ Uses `asker_id_from(ctx)`, tool has zero parameters, filter by `employee_id == asker_id`.

**G2 (No stdout output):** ✓ Uses `logger.info()`, never `print()`. MCP tests pass (stdout not corrupted).

**G3 (Accurate field values):** ✓ All 9 CSV fields returned, dates preserved as YYYY-MM-DD, amount as integer.

**G4 (Preserve existing code):** ✓ Only server.py changed, mcp stays at 1.30.0.

## Conclusion
Module 3a implementation is complete and verified. All unit tests pass, integration tests confirm claim isolation and correct sorting, and the full system check passes. The tool enforces data isolation through its security architecture: employee identity comes from trusted system metadata, never from AI-generated arguments. Even if the AI model is compromised or given malicious instructions, it cannot access another employee's claims.
