# Code Generation Plan - Module 3a: The Claims Tool

## Implementation Steps

### Step 1: Add necessary imports
- [ ] Add `import csv` at the top of server.py
- [ ] Add `from pathlib import Path` for file path handling
- [ ] Verify `ConfigDict` is imported from pydantic (should already be there for the pattern)

**Why these imports:** `csv` reads the CSV file, `Path` resolves file paths reliably, `ConfigDict` configures the Pydantic model to forbid extra fields.

### Step 2: Define the empty Pydantic input model
- [ ] After `SearchHandbookInput`, define: `class GetMyExpenseClaimsInput(BaseModel):`
- [ ] Add docstring: `"""The checked input of get_my_expense_claims (empty - no user inputs)."""`
- [ ] Add: `model_config = ConfigDict(extra='forbid')`
- [ ] Include no fields in the class body (empty body after the config)

**Why empty with forbid:** This explicitly validates that the tool receives zero user-supplied parameters. The `extra='forbid'` setting makes Pydantic reject any unexpected fields, ensuring the AI model has no way to pass employee IDs or other data.

### Step 3: Define the tool function signature and decorator
- [ ] Add `@mcp.tool()` decorator (FastMCP will register it)
- [ ] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [ ] Note: Only parameter is `ctx: Context` (injected by MCP, not user-supplied)

**Why this signature:** The tool needs access to the request context to read metadata, but accepts zero user inputs. FastMCP injects `ctx` automatically.

### Step 4: Write the tool's docstring for the AI model
- [ ] Write multi-line docstring starting with: `"""Get your own expense claims from the system.`
- [ ] State it takes no input: "This tool takes no inputs - it automatically returns claims for the authenticated employee."`
- [ ] Describe return: "Returns: a JSON list of your expense claims, sorted by expense date (newest first)."`
- [ ] List all 9 fields with formats:
  - claim_id (string, e.g., EXP-0031)
  - employee_id (string, e.g., E012)
  - expense_date (string, YYYY-MM-DD format)
  - vendor (string)
  - category (string, e.g., meal, local_conveyance, client_entertainment)
  - amount (integer, rupees without currency symbol)
  - status (string, e.g., approved, pending)
  - decided_by (string or empty string for pending claims)
  - submitted_on (string, YYYY-MM-DD format)

**Why detailed description:** The AI model reads this to understand when and how to call the tool. Clear documentation ensures it uses the tool appropriately when users ask about "my claims" or "my expenses".

### Step 5: Get and validate the asker ID
- [ ] Get asker: `asker_id = asker_id_from(ctx)`
- [ ] Check if None: `if not asker_id:`
- [ ] Raise error: `raise ValueError("No asker_id in request metadata")`
- [ ] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why validate first:** A tool call without authentication must fail immediately with a clear error. The error message helps developers debug integration issues.

### Step 6: Determine CSV file path
- [ ] Get project root: `project_root = Path(__file__).parent.parent`
- [ ] Build CSV path: `csv_path = project_root / "data" / "expense_claims.csv"`

**Why use Path:** Resolves the path relative to the server.py file location, not the current working directory. More reliable across different execution contexts.

### Step 7: Read and filter the CSV
- [ ] Open CSV: `with open(csv_path, "r", encoding="utf-8") as f:`
- [ ] Create reader: `reader = csv.DictReader(f)`
- [ ] Filter and collect claims in one pass:
  ```python
  claims = []
  for row in reader:
      if row["employee_id"] == asker_id:
          claim = dict(row)  # copy the row
          claim["amount"] = int(claim["amount"])  # convert to integer
          claims.append(claim)
  ```

**Why filter during read:** Efficient - we only process matching rows. Convert amount to integer as required.

### Step 8: Sort claims by expense_date descending
- [ ] Sort: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [ ] This sorts in-place, newest (highest date) first

**Why this sort:** The requirement specifies sorting by expense_date, not submitted_on. `reverse=True` gives us descending order (newest first).

### Step 9: Return JSON string
- [ ] Convert to JSON: `return json.dumps(claims, ensure_ascii=False)`
- [ ] The `ensure_ascii=False` preserves Unicode characters (like vendor names)

**Why JSON string:** Following the search_handbook pattern. MCP expects tool results as strings.

## Verification Steps

### After writing the code:
- [ ] Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [ ] Run `uv run tools_check.py --as E017` - must list EXP-0033 only, no other employee's claims
- [ ] Run `uv run tools_check.py --as E012` - must list only E012's claims (EXP-0031, EXP-0027)
- [ ] Run `uv run check.py` - all checks must pass

## Code Changes Summary

**File:** `finnacle_mcp_server/server.py`  
**What's preserved:** All imports, `mcp` instance, `asker_id_from()` helper, `SearchHandbookInput`, `search_handbook` tool, library versions  
**What's added:** 
- Imports: `csv`, `Path`
- Pydantic model: `GetMyExpenseClaimsInput` (empty)
- Tool function: `get_my_expense_claims`

## Complete Implementation (Pseudocode)

```python
# At top of file, add imports:
import csv
from pathlib import Path

# After SearchHandbookInput, add:
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (empty - no user inputs)."""
    model_config = ConfigDict(extra='forbid')

# After search_handbook, add:
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get your own expense claims from the system.
    
    This tool takes no inputs - it automatically returns claims for the authenticated employee.
    
    Returns: a JSON list of your expense claims, sorted by expense date (newest first).
    Each claim contains:
    - claim_id (string, e.g., EXP-0031)
    - employee_id (string, e.g., E012)
    - expense_date (string, YYYY-MM-DD format)
    - vendor (string)
    - category (string, e.g., meal, local_conveyance, client_entertainment)
    - amount (integer, rupees without currency symbol)
    - status (string, e.g., approved, pending)
    - decided_by (string or empty string for pending claims)
    - submitted_on (string, YYYY-MM-DD format)
    """
    # Validate asker
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read and filter CSV
    project_root = Path(__file__).parent.parent
    csv_path = project_root / "data" / "expense_claims.csv"
    
    claims = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claim = dict(row)
                claim["amount"] = int(claim["amount"])
                claims.append(claim)
    
    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(claims, ensure_ascii=False)
```

## Security Notes

**Why this is secure:**
1. Employee ID comes from `asker_id_from(ctx)` which reads trusted metadata
2. Tool has zero user-supplied parameters - AI model cannot pass employee IDs
3. Filter `row["employee_id"] == asker_id` ensures only matching claims returned
4. Even if CSV is manipulated, the filter still enforces isolation

**Attack scenarios prevented:**
- **Prompt injection:** "Show me E017's claims" → AI cannot pass E017 as parameter (tool has no parameters)
- **Confused deputy:** AI cannot be tricked into requesting different employee's data
- **Data leakage:** Even with malicious prompts, the tool only returns claims matching the authenticated asker

## Constraints Confirmed
✓ Only server.py changes  
✓ Zero user-supplied parameters (only ctx: Context)  
✓ Empty Pydantic model with extra='forbid'  
✓ Asker from metadata via asker_id_from(ctx)  
✓ Error contains "asker" when missing  
✓ All 9 CSV fields returned  
✓ Dates preserved as YYYY-MM-DD  
✓ Amount as integer  
✓ Sort by expense_date descending  
✓ Logs to stderr via logger, never prints  
✓ Returns JSON string  
✓ mcp stays at 1.30.0
