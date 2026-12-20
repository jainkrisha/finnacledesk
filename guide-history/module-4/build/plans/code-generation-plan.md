# Code Generation Plan - Module 4: Claim Decision in Code

## Implementation: decide_claim() in claim_rules.py

### Step 1: Parse inputs and set up data structures
- [x] Parse expense_date string to date object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Extract meal_limit dict: `meal_limit = rules["meal_limit"]`
- [x] Extract max_age_days: `max_age_days = rules["max_age_days"]`
- [x] Extract claim fields: `employee_grade = claim["grade"]`, `amount = claim["amount"]`, `vendor = claim["vendor"]`

**Why:** Get all data in the right types (date object, not string) and local variables for clarity.

**Pseudocode:**
```python
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    expense_date = date.fromisoformat(claim["expense_date"])
    meal_limit = rules["meal_limit"]
    max_age_days = rules["max_age_days"]
    employee_grade = claim["grade"]
    amount = claim["amount"]
    vendor = claim["vendor"]
    # ... continue
```

---

### Step 2: Build duplicate detection set
- [x] Define helper function `normalize_vendor(v: str) -> str` that returns `" ".join(v.upper().split())`
- [x] Build set of (normalized_vendor, date) pairs from earlier_claims
- [x] Parse each earlier claim's expense_date to date object

**Why:** Build the set once at O(n) cost. Each duplicate check is then O(1) lookup.

**Pseudocode:**
```python
def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase and collapse whitespace."""
    return " ".join(vendor.upper().split())

# Inside decide_claim:
earlier_set = set()
for earlier in earlier_claims:
    earlier_vendor_norm = normalize_vendor(earlier["vendor"])
    earlier_date = date.fromisoformat(earlier["expense_date"])
    earlier_set.add((earlier_vendor_norm, earlier_date))
```

---

### Step 3: Evaluate FIN-001 (meal limit check)
- [x] Get grade-specific limit: `limit = meal_limit.get(employee_grade)`
- [x] Check if limit exists (not None)
- [x] If limit exists, check if `amount <= limit`
- [x] Format amount helper: `def format_amount(amt: float) -> str` returns "₹1,200" or "₹2,500.50"
- [x] Create check dict with rule_id, name, checked description, passed boolean

**Why:** Grade might not be in meal_limit dict (unknown grade). Handle that case explicitly.

**Pseudocode:**
```python
def format_amount(amt: float) -> str:
    """Format amount as rupees with comma separator."""
    if float(amt).is_integer():
        return f"₹{int(amt):,}"
    return f"₹{amt:,.2f}"

# Inside decide_claim:
limit = meal_limit.get(employee_grade)
if limit is not None:
    limit_passed = amount <= limit
    limit_checked = f"{format_amount(amount)} against the grade {employee_grade} limit of {format_amount(limit)}"
else:
    limit_passed = False
    limit_checked = f"grade '{employee_grade}' has no configured meal limit"

limit_check = {
    "rule_id": "FIN-001",
    "name": "Meal limit for grade",
    "checked": limit_checked,
    "passed": limit_passed
}
```

---

### Step 4: Evaluate FIN-003 (deadline check)
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= max_age_days`
- [x] Create check dict with description including age and limit

**Why:** Date arithmetic gives us days between dates. Compare against max_age_days from rules.

**Pseudocode:**
```python
age_days = (today - expense_date).days
deadline_passed = age_days <= max_age_days
deadline_checked = f"{age_days} days old against a maximum of {max_age_days} days"

deadline_check = {
    "rule_id": "FIN-003",
    "name": "Submission deadline",
    "checked": deadline_checked,
    "passed": deadline_passed
}
```

---

### Step 5: Evaluate FIN-008 (duplicate check)
- [x] Normalize current claim's vendor
- [x] Create pair `(normalized_vendor, expense_date)`
- [x] Check if pair is in `earlier_set`
- [x] Create check dict with description of comparison

**Why:** The duplicate check is now O(1) lookup in the set we built in Step 2.

**Pseudocode:**
```python
vendor_norm = normalize_vendor(vendor)
current_pair = (vendor_norm, expense_date)
is_duplicate = current_pair in earlier_set

if is_duplicate:
    dup_checked = f"{vendor_norm} on {expense_date} matches an earlier claim"
else:
    dup_checked = f"{vendor_norm} on {expense_date} compared against {len(earlier_claims)} earlier claims"

dup_check = {
    "rule_id": "FIN-008",
    "name": "Duplicate claim",
    "checked": dup_checked,
    "passed": not is_duplicate
}
```

---

### Step 6: Collect checks in order
- [x] Create checks list with three check dicts in order: FIN-001, FIN-003, FIN-008

**Why:** The return dict requires checks in this specific order per the docstring and tests.

**Pseudocode:**
```python
checks = [limit_check, deadline_check, dup_check]
```

---

### Step 7: Apply decision priority and return result
- [x] Check if duplicate failed (FIN-008): return refused
- [x] Else check if deadline failed (FIN-003): return refused
- [x] Else check if all three passed: return approved
- [x] Else return manager_review

**Why:** Decision priority is FIN-008 > FIN-003 > manager_review > AUTO-001. This logic implements that priority.

**Pseudocode:**
```python
if not dup_check["passed"]:
    # Duplicate wins over everything
    return {
        "decision": "refused",
        "decided_by": "FIN-008",
        "checks": checks
    }
elif not deadline_check["passed"]:
    # Late claim (and not a duplicate)
    return {
        "decision": "refused",
        "decided_by": "FIN-003",
        "checks": checks
    }
elif limit_check["passed"] and deadline_check["passed"] and dup_check["passed"]:
    # All three rules pass
    return {
        "decision": "approved",
        "decided_by": "AUTO-001",
        "checks": checks
    }
else:
    # Something unclear (over limit, unknown grade, etc.)
    return {
        "decision": "manager_review",
        "decided_by": "",
        "checks": checks
    }
```

---

## Testing After Implementation

### After completing all steps:
Run unit tests to verify the logic:
```bash
uv run pytest tests/test_module4.py -v
```

Expected: All 11 tests pass

**Test breakdown:**
1. All three rules pass → approved AUTO-001
2. Exactly at meal limit → approved
3. One rupee over limit → manager_review
4. Limit depends on grade
5. Unknown grade → manager_review
6. 30 days old → approved
7. 31 days old → refused FIN-003
8. Duplicate → refused FIN-008
9. Same vendor, different date → not duplicate
10. Duplicate wins over deadline → FIN-008 in decided_by
11. Each check has non-empty "checked" string

---

### Then run integration test:
```bash
uv run ask.py --receipt receipts/RC-14.png --as E012
# Review parsed data, then:
uv run ask.py "Yes, file it" --as E012
```

Expected: "Approved automatically (AUTO-001)"

---

### Then run all tests (regression):
```bash
uv run pytest
```

Expected: All tests from Modules 1, 2, 3a, 3b, 4 pass

---

### Finally run system checks:
```bash
uv run check.py
```

Expected: 8/8 checks pass

---

## Common Pitfalls to Avoid

1. **Comparing dates as strings** - Use `date.fromisoformat()` to parse, then compare date objects
2. **Wrong age calculation** - Use `(today - expense_date).days`, not date arithmetic without `.days`
3. **Case-sensitive vendor comparison** - Normalize to uppercase before comparing
4. **Not collapsing whitespace** - `" ".join(vendor.split())` handles multiple spaces
5. **Wrong decision priority** - Duplicate must win over deadline when both fail
6. **Early return** - Evaluate all three checks before deciding; don't return early
7. **Approving when unclear** - Only approve when all three pass; unknown grade → manager_review
8. **Wrong checks order** - Must be [FIN-001, FIN-003, FIN-008] in that order
9. **Empty "checked" strings** - Every check must have a readable description
10. **Hardcoding limits** - Get limits from `rules["meal_limit"]` dict, not hardcoded values

---

## Checklist Verification

Before marking complete, verify:
- [ ] Duplicates found with set of (normalized_vendor, date) pairs built once from earlier_claims
- [ ] Vendors compared ignoring capitals and extra spaces (uppercase + collapsed whitespace)
- [ ] Dates compared as date objects (datetime.date), not text
- [ ] Each check records rule_id, name, checked (readable description), passed (boolean)
- [ ] Only claim_rules.py modified
- [ ] All given files unchanged

---

## Code Structure Overview

**Total implementation: ~90 lines**

1. Helper: `normalize_vendor()` - 2 lines
2. Helper: `format_amount()` - 3 lines
3. Parse inputs - 6 lines
4. Build duplicate set - 5 lines
5. FIN-001 check - 10 lines
6. FIN-003 check - 8 lines
7. FIN-008 check - 10 lines
8. Collect checks - 1 line
9. Decision logic - 20 lines (4 return statements with structure)
10. Docstring already exists - 0 lines

**Clean, testable, pure function:** No side effects, easy to test, all logic visible in one place.
