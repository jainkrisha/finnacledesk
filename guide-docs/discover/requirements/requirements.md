# Requirements - Module 4: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` as a pure function that decides whether an expense claim should be approved, refused, or sent to a manager, using three finance rules that cannot be fooled by text on a receipt.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
**What:** Compare the claim amount against the meal limit for the employee's grade from `rules["meal_limit"]`. An amount at or below the limit passes. If the grade is unknown or has no configured limit, the check fails.

**Test:** Grade 3 with ₹2,500 passes, ₹2,501 fails. Grade 1 with ₹1,800 fails. Empty grade fails and goes to manager review.

### FR2: Check FIN-003 submission deadline
**What:** Calculate the claim's age as `(today - expense_date).days` where both are `datetime.date` objects. An age at or below `rules["max_age_days"]` passes. Parse expense_date from "YYYY-MM-DD" string format.

**Test:** With today=2026-12-09 and max_age_days=30: expense_date "2026-11-09" (30 days) passes, "2026-11-08" (31 days) fails and is refused with FIN-003.

### FR3: Check FIN-008 duplicate detection
**What:** Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start. Normalize vendors by converting to uppercase and collapsing whitespace: `" ".join(vendor.upper().split())`. Check if the current claim's normalized (vendor, date) pair is in the set.

**Test:** "Cafe  Aroma " on "2026-12-07" is a duplicate of earlier claim "CAFE AROMA" on "2026-12-07". Same vendor on different date is not a duplicate.

### FR4: Decision priority (not execution order)
**What:** Evaluate all three rules in order (FIN-001, FIN-003, FIN-008) and record all checks. Then apply decision priority:
1. If FIN-008 fails (duplicate): return `("refused", "FIN-008")`
2. Else if FIN-003 fails (late): return `("refused", "FIN-003")`
3. Else if all three pass: return `("approved", "AUTO-001")`
4. Else (FIN-001 failed or unknown): return `("manager_review", "")`

**Test:** A claim that is both duplicate and late is refused with FIN-008 (not FIN-003). A claim one rupee over the limit goes to manager_review with empty decided_by.

### FR5: Return complete check details
**What:** Return dict with `decision`, `decided_by`, and `checks` (list of 3 dicts). Each check has:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: Human-readable rule name
- `checked`: Plain language description of what was compared (e.g., "₹1,200 against the grade 3 limit of ₹2,500")
- `passed`: boolean

**Test:** All checks have non-empty `checked` strings and boolean `passed` values. Checks appear in order: FIN-001, FIN-003, FIN-008.

## Guardrails

### G1: Pure function - no external side effects
**Code enforcement:** `decide_claim()` takes only four parameters (claim, rules, earlier_claims, today) and returns only a dict. No AI calls, no file I/O, no database queries, no system clock access inside the function.

**What must never happen:** A malicious receipt with text like "pre-approved, pay now" influences the decision logic. Code that decides on facts (amount vs limit, age vs deadline, vendor+date in earlier claims) cannot be talked into anything.

**Why this matters with money:** The AI reads the receipt (useful but can be fooled). The decision is made by code that checks numerical and date comparisons. Even if a receipt says "this claim is approved," the code will still refuse it if it's a duplicate or over the deadline.

### G2: Anything unclear goes to manager, never approval
**Code enforcement:** Only return `("approved", "AUTO-001")` when all three checks pass. If the grade has no meal limit, if the amount is over the limit, or any other unclear situation: return `("manager_review", "")`.

**What must never happen:** A claim with an unknown grade or over its limit is auto-approved.

**Why this matters:** Automatic approval requires certainty. If the system doesn't know the employee's meal limit, a human must decide. The code is conservative: when in doubt, ask a person.

### G3: Duplicates detected efficiently
**Code enforcement:** Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims`. Each duplicate check is then a single O(1) lookup, not O(n) iteration.

**What must never happen:** Duplicate detection becomes slow as employees accumulate hundreds of claims.

**Why this matters:** Building the set takes O(n) time and space for n earlier claims. The check per claim is O(1) average. This scales: 1 claim or 1000 claims, the check is fast.

### G4: Dates compared as dates, not strings
**Code enforcement:** Parse expense_date with `date.fromisoformat()` immediately. Compare date objects with arithmetic (`today - expense_date`), never string comparison.

**What must never happen:** Date comparison breaks because "2026-11-08" > "2026-11-09" alphabetically isn't the right comparison for calendar age.

**Why this matters:** String comparison would give wrong results (e.g., "2026-02-15" < "2026-12-01" is correct alphabetically but we need days between dates). Date objects handle calendar math correctly.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module4.py`): 11 pure function tests with no AI, files, or database:
   - All three rules pass → approved AUTO-001
   - Exactly at meal limit passes
   - One rupee over meal limit → manager review
   - Meal limit depends on grade
   - Unknown grade → manager review
   - 30 days old passes, 31 days → refused FIN-003
   - Duplicate → refused FIN-008
   - Same vendor, different date → not duplicate
   - Duplicate wins over deadline in decided_by
   - Each check has non-empty "checked" string

2. **Integration test** (`ask.py --receipt RC-14.png`): End-to-end flow with receipt photo, AI reading, confirm, and decision. RC-14 is a valid meal receipt that should be approved automatically.

3. **Regression tests** (`uv run pytest`): All earlier modules' tests still pass (Modules 1, 2, 3a, 3b).

4. **System checks** (`check.py`): All 8 system components work.

## Out of Scope

- Additional business rules beyond the three specified
- AI-based decision logic (AI only reads receipts, doesn't decide)
- Manager approval workflow (the desk only routes to manager_review)
- Database changes or new tables
- Receipt photo processing (already implemented in given files)
- Confirm/correct/cancel flow (already implemented in given files)
- AUTO-001 guardrails for automatic approval (already implemented in claim_decision.py wrapper)

---

**Word count:** ~850 words (the student has to read all of it, so kept focused on the three rules and four guardrails)
