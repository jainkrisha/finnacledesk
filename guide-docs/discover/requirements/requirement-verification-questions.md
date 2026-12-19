
# Requirement Verification Questions - Module 3a

## Question 1: Return format for empty claims list

If an employee has no expense claims, should the tool return:

- **A) An empty list [] (recommended)**
- B) A message like "No claims found"
- C) Raise an error
- D) Other (please describe)

**Recommendation:** A - An empty list is the standard representation of no results in JSON.

[Answer]: A. Return an empty JSON list [] when an employee has no expense claims or when the employee ID is unknown, such as E999.

An unknown employee with no matching records is different from a missing asker identity. Missing asker identity must raise an error.

---

## Question 2: Sorting order for claims

The requirement says "newest first". Should we sort by:

- **A) submitted_on date (recommended)**
- B) expense_date
- C) Other (please describe)

**Recommendation:** A - submitted_on reflects when the employee filed the claim.

[Answer]: B. Sort claims by expense_date in descending order, newest first, as explicitly required by the student guide.

Do not sort by submitted_on. The regression test expects EXP-0031 before EXP-0027 for E012, but this does not require sorting by submission date.

All date values must remain in YYYY-MM-DD format, as provided in the CSV.

---

## Question 3: Error message when asker_id is missing

When asker_id is None (no asker in _meta), what should the error say?

- **A) "No asker_id in request metadata" (recommended)**
- B) "Authentication required"
- C) "Missing employee ID"
- D) Other (please describe)

**Recommendation:** A - The regression test checks that the error contains "asker".

[Answer]: A. Raise an error with the message "No asker_id in request metadata" when the asker identity is missing or empty.

The error must contain the word "asker".

Obtain the employee identity from the trusted MCP request context using the existing asker_id_from(ctx) helper, which reads:

getattr(ctx.request_context.meta, "asker_id", None)

The metadata is an object, not a dictionary.

Never obtain the employee ID from an AI-generated tool argument, user message, hardcoded value or default employee.

---

## Question 4: Empty Pydantic model pattern

To enforce "no inputs", should we:

- **A) Create an empty Pydantic model with no fields (recommended)**
- B) Use None for the input parameter
- C) Other (please describe)

**Recommendation:** A - An empty Pydantic model explicitly defines that the tool takes no arguments.

[Answer]: A. Create an empty Pydantic input model with no fields, configured to forbid unexpected fields.

The MCP tool function must have only the injected ctx: Context parameter.

Do not expose the Pydantic model itself as a function parameter. Use it internally so the tool's advertised input schema contains no user-defined properties.

The AI model must have no way to supply an employee ID, date range or any other input.

Read the asker exclusively from trusted request metadata and return only claims whose employee_id exactly matches that asker.

---

## Question 5: CSV reading approach

Should we:

- **A) Read the CSV file fresh on each call (recommended)**
- B) Cache the CSV data in memory on server startup
- C) Use a database instead
- D) Other (please describe)

**Recommendation:** A - The CSV is small, so fresh reads are simple and ensure current data.

[Answer]: A. Read data/expense_claims.csv fresh on every tool call using Python's standard CSV library.

Do not introduce caching, databases or unnecessary persistence layers.

Resolve the CSV file relative to the project root using a reliable file path rather than relying exclusively on the current working directory.

Filter by the trusted asker ID before returning any records.

---

## Question 6: Field name mapping in returned JSON

Should the returned JSON use:

- **A) The exact CSV column names (recommended)**
- B) Camel case names
- C) Other (please describe)

**Recommendation:** A - Preserve the existing snake_case field names.

[Answer]: A. Return every column from data/expense_claims.csv using its original field name.

Each claim must contain all nine fields:

- claim_id
- employee_id
- expense_date
- vendor
- category
- amount
- status
- decided_by
- submitted_on

Preserve both date fields in YYYY-MM-DD format.

Convert amount to a whole number representing Indian rupees, without adding a currency symbol or returning it as a string.

Preserve status values as provided in the CSV.

An empty decided_by field for a pending claim must remain an empty string. Do not remove the field or replace it with an invented value.

The tool description must explain all nine fields, their formats and that the tool takes no inputs.

Return a JSON string containing the list of matching claims, sorted by expense_date descending.

---

## Assumptions

1. **CSV file location:** The expense claims file is located at data/expense_claims.csv relative to the project root.

2. **CSV format:** The supplied CSV is valid and includes headers. No extensive malformed-data handling is required for this module.

3. **Employee identity:** Each employee_id identifies an employee, but multiple claim records can belong to the same employee.

4. **Trusted identity:** The employee identity comes exclusively from MCP request metadata through asker_id_from(ctx) or the equivalent getattr expression.

5. **Date format:** expense_date and submitted_on are already formatted as YYYY-MM-DD. Preserve these values.

6. **Sorting:** Sort claims by expense_date in descending order, not submitted_on.

7. **Amounts:** Convert the CSV amount to an integer representing whole rupees, without a currency symbol.

8. **Status values:** Return status values exactly as stored in the CSV.

9. **Empty decided_by:** Preserve an empty decided_by value as an empty string for pending claims.

10. **Returned fields:** Include every CSV column. Do not omit fields or rename them.

11. **Tool name:** The tool must be named exactly get_my_expense_claims.

12. **Tool signature:** The tool function must have only ctx: Context as its parameter. Context is injected by the MCP framework and is not an AI-supplied input.

13. **Pydantic validation:** Use an empty Pydantic model with unexpected fields forbidden. Do not expose this model as an additional tool parameter.

14. **Return type:** Return a JSON string containing a list, using json.dumps(), following the existing search_handbook tool pattern.

15. **No matching claims:** Return an empty JSON list for an employee with no claims or an unknown employee ID.

16. **Missing asker:** Raise an error containing the word "asker" if trusted asker metadata is absent.

17. **Logging:** Use the existing logger for appropriate logging to standard error only. Never use print() in the MCP server because standard output is reserved for MCP communication.

18. **Library versions:** Preserve mcp 1.30.0 and all existing dependency versions.

19. **Implementation scope:** Modify only finnacle_mcp_server/server.py to add the new tool and its required imports or input model.

20. **Existing code:** Preserve search_handbook, asker_id_from, handler.py, mcp_runtime.py and all existing regression tests.

21. **API key security:** Never open, print, log or expose the API key values stored in .env.

22. **Module boundary:** Do not implement an AI agent or integrate the new claims tool into the chat interface yet. That is the responsibility of Module 3b.

All assumptions are approved with the clarifications above.
