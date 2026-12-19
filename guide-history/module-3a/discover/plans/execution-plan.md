# Execution Plan - Module 3a: The Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Current state:** The file has the FastMCP server setup, `asker_id_from()` helper, `SearchHandbookInput` Pydantic model, and the `search_handbook` tool. A comment marks where to add the new tool.

**Changes needed:**
- Import `csv` and `Path` modules for reading the CSV file
- Define `GetMyExpenseClaimsInput` Pydantic model (empty, with `extra='forbid'`)
- Implement `get_my_expense_claims` tool function with `@mcp.tool()` decorator
- Read employee ID from `asker_id_from(ctx)`
- Raise error if asker ID is missing
- Read `data/expense_claims.csv` and filter by employee ID
- Sort by expense_date descending
- Convert amount to integer
- Return JSON string with all 9 fields per claim

**Lines affected:** Approximately lines 15-20 (imports), 40-80 (new tool implementation).

## Tests

### Existing tests (locked file - will not change)
`tests/test_module3a.py` contains 7 tests:
1. `test_the_tool_exists` - verifies the tool is registered with the MCP server
2. `test_an_employee_sees_only_their_own_claims` - verifies E017 sees only EXP-0033
3. `test_claims_come_newest_first` - verifies E012's claims ordered by expense_date
4. `test_each_claim_has_the_described_fields` - verifies all 9 fields present and date format
5. `test_the_tool_takes_no_inputs` - verifies inputSchema has no properties
6. `test_a_call_with_no_asker_is_refused` - verifies error when asker missing
7. `test_an_unknown_employee_gets_no_claims` - verifies E999 gets empty list

All tests call the real MCP server through `mcp_runtime.py`.

### New tests (optional)
None planned. The existing tests cover the requirements completely.

## Integration Points

### Input to get_my_expense_claims
The tool is called via MCP with:
- Tool name: "get_my_expense_claims"
- Arguments: {} (empty dict - no user inputs)
- Metadata: `{"asker_id": "E017"}` (or other employee ID, set by mcp_runtime.py)

### Output from get_my_expense_claims
Returns a JSON string containing a list of claim dicts. Each claim has 9 fields:
```json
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

### Error case
If asker_id is missing, the tool raises an exception with message "No asker_id in request metadata". MCP converts this to `isError=True` in the result.

## What We Will Not Do

1. **Not changing any other files:** `mcp_runtime.py`, `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module3a.py` remain unchanged.

2. **Not modifying existing tools:** `search_handbook` and `asker_id_from()` stay as they are.

3. **Not adding AI agent logic:** Module 3b will implement the agent that decides when to call this tool. This module only implements the tool itself.

4. **Not integrating with chat page:** The chat page can't use this tool yet (no agent). Test with `tools_check.py` instead.

5. **Not changing library versions:** Keep `mcp` at 1.30.0 and all other dependencies as pinned.

6. **Not caching CSV data:** Read the CSV fresh on each tool call.

7. **Not adding database:** Use the CSV file directly.

8. **Not exposing employee ID as parameter:** The tool takes zero user-supplied inputs.

9. **Not logging to stdout:** Use `logger` only (stderr), never `print()`.

10. **Not inventing data:** Return exactly what's in the CSV, with only the amount converted to integer.

## Order of Work

1. Add imports to `server.py`
   - Import `csv` from standard library
   - Import `Path` from pathlib

2. Define empty Pydantic input model
   - Create `GetMyExpenseClaimsInput` with no fields
   - Set `model_config = ConfigDict(extra='forbid')`

3. Implement the tool function
   - Add `@mcp.tool()` decorator
   - Define function: `def get_my_expense_claims(ctx: Context) -> str:`
   - Write comprehensive docstring for the AI model

4. Get asker ID and validate
   - Call `asker_id = asker_id_from(ctx)`
   - If None, raise error: "No asker_id in request metadata"
   - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

5. Read and filter CSV
   - Open `data/expense_claims.csv` with `csv.DictReader`
   - Filter rows where `row["employee_id"] == asker_id`
   - Convert amount to int: `int(row["amount"])`
   - Collect matching claims in a list

6. Sort claims
   - Sort by `expense_date` in descending order
   - Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

7. Return JSON
   - Use `json.dumps(claims, ensure_ascii=False)` like search_handbook
   - Return the JSON string

8. Run tests
   - `uv run pytest tests/test_module3a.py` - all must pass
   - `uv run tools_check.py --as E017` - must list EXP-0033 only
   - `uv run tools_check.py --as E012` - must list E012's claims only
   - `uv run check.py` - all checks must pass

## Implementation Notes

**Why read asker from metadata:** The desk's `mcp_runtime.py` sets `meta={"asker_id": employee_id}` when calling the tool. This comes from the user's session, which is authenticated. The AI model never sees or writes this value.

**Why zero parameters:** If the tool accepted parameters like `employee_id`, the AI model would write that parameter. A malicious prompt could trick the AI into requesting someone else's data. With zero parameters, there's no attack surface.

**Why sort by expense_date:** The requirement says "newest first". In expense tracking, "newest" typically means the most recent expense occurrence (expense_date), not when it was submitted (submitted_on).

**Why convert amount to integer:** The requirement specifies "amounts in rupees" as integers, not strings or floats. The CSV has whole rupee amounts like "1840", which we convert to `1840` (integer).

**Why preserve empty decided_by:** Pending claims haven't been approved yet, so `decided_by` is empty in the CSV. We keep it as an empty string `""`, not `null` or omit it.

**Why use ConfigDict(extra='forbid'):** This explicitly prevents any unexpected fields in the input validation, making it crystal clear the tool accepts nothing from the AI model.

## Security Architecture

```
User question → handler.py → mcp_runtime.py → MCP Server → get_my_expense_claims
                     ↓                            ↓
              Gets employee_id         Passes as meta={"asker_id": "E012"}
              from session                        ↓
                                          Tool reads from meta (trusted)
                                          Tool has 0 parameters (untrusted inputs)
                                          Tool filters: row["employee_id"] == asker_id
                                                      ↓
                                          Returns only E012's claims
```

The key insight: The tool never trusts AI-generated content (tool arguments) with security decisions. The employee identity is a security context that flows through trusted system channels (session → handler → mcp_runtime → meta).
