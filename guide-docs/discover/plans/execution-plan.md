# Execution Plan - Module 4: Claim Decision in Code

## File to Change

### `claim_rules.py`
**Current state:** Contains empty `decide_claim()` function that raises `NotImplementedError`

**Changes:**
Implement `decide_claim(claim, rules, earlier_claims, today)` with the following logic:

1. **Parse expense date** - Convert claim's expense_date string to `datetime.date` object
2. **Build duplicate detection set** - Create set of (normalized_vendor, date) pairs from earlier_claims
3. **Evaluate FIN-001** - Check amount against meal limit for grade
4. **Evaluate FIN-003** - Check age against deadline
5. **Evaluate FIN-008** - Check if (normalized_vendor, date) is in duplicate set
6. **Apply decision priority** - Return appropriate decision based on which checks failed
7. **Format check descriptions** - Create readable "checked" strings with formatted amounts

**Why this order:** The function is pure (no side effects), so we can implement and test it completely in isolation. All tests are in test_module4.py and need no AI, files, or database.

---

## Implementation Steps

### Step 1: Set up data structures
- Parse `claim["expense_date"]` with `date.fromisoformat()`
- Extract `rules["meal_limit"]` and `rules["max_age_days"]`
- Build set of `(normalized_vendor, date)` pairs from `earlier_claims`

**Helper needed:** Normalize vendor function:
```python
def normalize_vendor(vendor: str) -> str:
    return " ".join(vendor.upper().split())
```

---

### Step 2: Evaluate FIN-001 (meal limit)
- Get grade-specific limit from `rules["meal_limit"].get(claim["grade"])`
- If limit is None (unknown grade), mark check as failed
- Compare `claim["amount"] <= limit`
- Create check dict with formatted amounts

**Example checked strings:**
- Pass: "₹1,200 against the grade 3 limit of ₹2,500"
- Fail: "₹2,600 against the grade 3 limit of ₹2,500"
- Unknown: "grade '' has no configured meal limit"

---

### Step 3: Evaluate FIN-003 (deadline)
- Calculate age: `(today - expense_date).days`
- Compare `age <= rules["max_age_days"]`
- Create check dict with age description

**Example checked strings:**
- Pass: "2 days old against a maximum of 30 days"
- Fail: "31 days old against a maximum of 30 days"

---

### Step 4: Evaluate FIN-008 (duplicate)
- Normalize current claim's vendor
- Create pair `(normalized_vendor, expense_date)`
- Check if pair is in duplicate set
- Create check dict describing comparison

**Example checked strings:**
- Pass: "CAFE AROMA on 2026-12-07 compared against 5 earlier claims"
- Fail: "CAFE AROMA on 2026-12-07 matches an earlier claim"

---

### Step 5: Apply decision priority
Decision logic after evaluating all three checks:

```python
if not dup_check["passed"]:
    return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
elif not deadline_check["passed"]:
    return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
elif limit_check["passed"] and deadline_check["passed"] and dup_check["passed"]:
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
else:
    return {"decision": "manager_review", "decided_by": "", "checks": checks}
```

**Key insight:** Duplicate refusal beats deadline refusal. Deadline refusal beats manager review. Only approve when all three pass.

---

## Tests to Run

### Unit tests (locked)
`uv run pytest tests/test_module4.py`

**What they check:**
- All three rules pass → approved AUTO-001
- Exactly at meal limit → passes
- One rupee over meal limit → manager review
- Meal limit depends on grade (₹1,800 for grade 1 fails, grade 2 passes)
- Unknown grade → manager review
- 30 days old → passes, 31 days → refused FIN-003
- Duplicate vendor+date → refused FIN-008
- Same vendor, different date → not duplicate
- Duplicate beats deadline when both fail → FIN-008 in decided_by
- Each check has non-empty "checked" string

Expected: All 11 tests pass

---

### Integration test
```bash
uv run ask.py --receipt receipts/RC-14.png --as E012
# (Review the parsed receipt, optionally correct)
uv run ask.py "Yes, file it" --as E012
```

Expected: "Approved automatically (AUTO-001)"

**Why RC-14:** RC-01 is reserved for the student's manual verification. Using RC-01 here would make it a duplicate for their later check.

---

### Regression tests
`uv run pytest`

Expected: All tests from earlier modules still pass (Modules 1, 2, 3a, 3b, 4)

---

### System checks
`uv run check.py`

Expected: All 8 checks pass

---

## What We Will NOT Do

Following the module's scope:

- ❌ **Additional business rules** - Only FIN-001, FIN-003, FIN-008 (the three in the docstring)
- ❌ **AI-based decision logic** - AI reads receipts, code decides claims
- ❌ **Manager approval workflow** - We route to manager_review; someone else builds the manager UI
- ❌ **Database changes** - Use existing claims_store as-is
- ❌ **Receipt processing** - Already implemented in receipt_reader.py
- ❌ **Confirm/correct/cancel flow** - Already implemented in receipt_flow.py
- ❌ **AUTO-001 guardrails** - Already implemented in claim_decision.py wrapper (category check, receipt text check, auto-approval limit)
- ❌ **Modify given files** - Keep claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py, tests/test_module4.py unchanged

The full FinnacleDesk implementation includes manager approval workflows and receipt categorization logic. This module focuses on the three core rules that can't be fooled.

---

## Architecture Diagram

```
Receipt photo
     ↓
AI reads receipt (Gemini) ← Can be fooled by text like "pre-approved"
     ↓
Show to employee, let them correct
     ↓
Employee confirms "Yes, file it"
     ↓
claim_decision.py (gathers inputs)
     ↓
decide_claim() ← Pure function, cannot be fooled
  │
  ├─ FIN-001: amount ≤ meal_limit[grade]?
  ├─ FIN-003: age ≤ 30 days?
  ├─ FIN-008: (vendor, date) in earlier_claims?
  │
  └─ Decision priority:
       1. Duplicate → refused FIN-008
       2. Late → refused FIN-003
       3. All pass → approved AUTO-001
       4. Unclear → manager_review
     ↓
claim_decision.py (adds AUTO-001 guardrails)
     ↓
Save to database or return decision
```

**Security boundary:** The AI-human boundary is where errors can creep in (misread text, typos). Once the employee confirms, the decision logic is pure code checking facts (numbers, dates, prior claims) that can't be talked into anything.

---

## Code Structure

The implementation will be ~80-100 lines:

1. **Helper function** (5 lines): `normalize_vendor(vendor)` returns uppercase with collapsed spaces
2. **Date parsing** (1 line): `expense_date = date.fromisoformat(claim["expense_date"])`
3. **Duplicate set** (5 lines): Build set from earlier_claims
4. **FIN-001 check** (15 lines): Get limit, compare, format description
5. **FIN-003 check** (10 lines): Calculate age, compare, format description
6. **FIN-008 check** (10 lines): Normalize vendor, check set, format description
7. **Decision logic** (15 lines): Apply priority, return result
8. **Helper for formatting amounts** (5 lines): Format as "₹1,200" or "₹2,500.50"

**Total:** ~65 lines of logic + ~15 lines of formatting/documentation

---

## Summary

**One file, one function:** `claim_rules.py` - `decide_claim()`

**Testing:** 11 unit tests (pure function, fast), 1 integration test (end-to-end with receipt), regression tests, system checks

**Guardrails enforced in code:**
- Pure function (no AI, files, DB, clock)
- Unclear goes to manager (never auto-approve without certainty)
- Efficient duplicate detection (O(1) lookup with set)
- Dates compared as dates (not strings)
