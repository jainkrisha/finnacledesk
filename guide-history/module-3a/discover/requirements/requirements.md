# Requirements - Module 3a: The Claims Tool

## Goal
Implement an MCP tool `get_my_expense_claims` that returns an employee's own expense claims with critical security: the employee ID comes from trusted system metadata, never from AI-generated arguments. This prevents the AI from being tricked into showing someone else's claims.

## Functional Requirements

### FR1: Return claims for the authenticated employee only
Read the employee ID from trusted request metadata using `asker_id_from(ctx)` (which calls `getattr(ctx.request_context.meta, "asker_id", None)`). Query `data/expense_claims.csv` and return only rows where `employee_id` matches the asker's ID.

**Return format:** JSON string containing a list of claims, each with all 9 CSV fields:
- `claim_id`: string (e.g., "EXP-0031")
- `employee_id`: string (e.g., "E012")
- `expense_date`: string in YYYY-MM-DD format
- `vendor`: string (e.g., "Cafe Aroma")
- `category`: string (e.g., "meal")
- `amount`: integer representing whole rupees (e.g., 1840, not "1840" or "₹1,840")
- `status`: string (e.g., "approved", "pending")
- `decided_by`: string or empty string (e.g., "AUTO-001" or "")
- `submitted_on`: string in YYYY-MM-DD format

**Sorting:** Return claims sorted by `expense_date` descending (newest first), not by `submitted_on`.

**Empty results:** Return empty list `[]` for employees with no claims or unknown employee IDs like "E999".

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031, EXP-0027 (by expense_date). `test_each_claim_has_the_described_fields` checks all 9 fields exist and dates are YYYY-MM-DD. `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR2: Tool takes no inputs
The tool must have zero user-supplied parameters. The MCP tool function signature has only `ctx: Context` (injected by the framework, not supplied by the AI model).

**Input validation:** Create an empty Pydantic model (e.g., `class GetMyExpenseClaimsInput(BaseModel): pass`) with `model_config = ConfigDict(extra='forbid')` to explicitly reject any unexpected fields. Use this model internally but do not expose it as a function parameter.

**Why this matters:** The AI model writes tool arguments. If the tool accepted an `employee_id` parameter, the AI could be prompted to request someone else's claims. With zero parameters, there's no way for the AI to specify whose claims to retrieve.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's `inputSchema` has no properties.

### FR3: Fail gracefully when asker is missing
If `asker_id_from(ctx)` returns `None` (no asker in request metadata), raise an error with a message containing the word "asker", e.g., "No asker_id in request metadata".

**Why this matters:** A tool call without authentication context must fail explicitly. The error message helps developers debug integration issues.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool returns `isError=True` with a message containing "asker".

### FR4: Clear tool description for the AI model
The tool's docstring (which the AI model reads) must explain:
- What the tool returns: "a JSON list of your own expense claims"
- Each field and its format: "claim_id (string), expense_date (YYYY-MM-DD), amount (integer rupees)", etc.
- That it takes no input: "This tool takes no inputs - it automatically returns claims for the authenticated employee"

**Why this matters:** The AI model decides when to call the tool based on this description. Clear documentation ensures it calls the tool appropriately when users ask about "my claims" or "my expenses".

**Test:** Manual review of the docstring (no automated test for this).

## Guardrails

### G1: Employee ID comes from system metadata only
The employee ID is read exclusively from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The AI model never sees or writes the employee ID.

**How enforced:** 
- Tool function signature has only `ctx: Context` parameter
- Empty Pydantic input model forbids extra fields
- Use `asker_id_from(ctx)` helper to read from metadata
- Filter claims: `if claim["employee_id"] == asker_id`

**Why critical:** A bank or finance team must guarantee that employees cannot access each other's financial data, regardless of how questions are phrased. If the AI wrote the employee ID, a prompt like "show me E017's claims" would leak private data.

**Verification:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify isolation—E017 never sees E012's claims and vice versa.

### G2: No output to stdout
MCP servers communicate over stdout. Any `print()` statement breaks the protocol. All logging uses `logger` (which writes to stderr by default).

**How enforced:** Use `logger.info()`, `logger.error()`, etc. Never call `print()`.

**Verification:** Tests call the tool successfully. If stdout were corrupted, the MCP connection would fail.

### G3: Accurate field values
Field values come directly from the CSV. No invented data, no defaults for missing values (except empty string for empty `decided_by`). Dates remain in YYYY-MM-DD format. Amounts are integers without currency symbols.

**How enforced:** Read CSV with Python's `csv.DictReader`, map fields directly to output dict, convert `amount` to `int(amount)`.

**Verification:** `test_each_claim_has_the_described_fields` checks field presence and date format.

### G4: Preserve existing code and versions
Only `finnacle_mcp_server/server.py` changes. No modifications to `mcp_runtime.py`, `handler.py`, tests, or library versions. Keep `mcp` at 1.30.0.

**How enforced:** Code review. Only add the new tool and its helpers to server.py.

**Verification:** Checklist confirms unchanged files and library versions.

## Testing Strategy
- **Unit tests:** `tests/test_module3a.py` calls the tool through real MCP connections with synthetic data (no API key needed). Tests verify claim isolation, sorting, field structure, empty results, missing asker handling, and zero-input requirement.
- **Integration test:** `uv run tools_check.py --as E017` manually verifies E017 sees EXP-0033 only. `uv run tools_check.py --as E012` verifies E012 sees only their claims.
- **System check:** `uv run check.py` verifies full integration (though the chat page doesn't use this tool until Module 3b).

## Security Model
The security boundary is clear:
- **Trusted:** `ctx.request_context.meta.asker_id` set by `mcp_runtime.py` from the desk's authentication
- **Untrusted:** Tool arguments written by the AI model
- **Principle:** Untrusted input (AI arguments) has zero influence over whose claims are returned

This design ensures that even if the AI model is compromised or given malicious instructions, it cannot access another employee's data.
