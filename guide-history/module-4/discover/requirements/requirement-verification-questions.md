
# Requirement Verification Questions - Module 4

## Question 1: Rule execution order and priority

When multiple rules fail, which rule's ID should appear in decided_by?

- A. The first rule that failed
- B. The most severe rule
- C. All failed rule IDs joined together
- D. Other (please describe)

[Answer]: B. Evaluate and record all three rules in the required order:

1. FIN-001 - Meal limit
2. FIN-003 - Submission deadline
3. FIN-008 - Duplicate claim

However, evaluation order and final decision priority are different.

After evaluating all three checks, apply the following decision priority:

1. If the duplicate check fails, return decision="refused" and decided_by="FIN-008".
2. Otherwise, if the deadline check fails, return decision="refused" and decided_by="FIN-003".
3. Otherwise, if all three checks pass, return decision="approved" and decided_by="AUTO-001".
4. Otherwise, return decision="manager_review" and decided_by="".

If a claim is both a duplicate and late, FIN-008 must take precedence over FIN-003.

Do not return early while evaluating the individual rules. Always record all three checks.

---

## Question 2: Vendor normalization for duplicate detection

How should vendors be normalized for comparison?

- A. Convert to uppercase and collapse multiple spaces to a single space
- B. Remove all spaces completely
- C. Strip leading/trailing spaces only
- D. Other (please describe)

[Answer]: A. Normalize both the current claim's vendor and earlier claims' vendors by converting them to uppercase, removing leading and trailing whitespace, and collapsing consecutive whitespace into a single space.

Use the equivalent of:

" ".join(vendor.upper().split())

For example, "Cafe  Aroma " and "CAFE AROMA" must match.

Build a set of normalized (vendor, expense_date) pairs once from earlier_claims.

Use datetime.date objects for expense dates.

Determine whether the current claim is a duplicate using a single set membership lookup.

A claim is a duplicate only when both the normalized vendor and expense date match. The same vendor on a different date is not a duplicate.

Building the set takes O(n) time and O(n) space for n earlier claims. Each subsequent membership lookup takes O(1) time on average.

---

## Question 3: Date comparison for deadline check

How should the age calculation work?

- A. (today - expense_date).days <= max_age_days
- B. (today - expense_date).days < max_age_days
- C. Count calendar days inclusive of both dates
- D. Other (please describe)

[Answer]: A. Parse expense_date using datetime.date.fromisoformat() and calculate the age using the supplied today argument.

An expense exactly max_age_days old passes FIN-003.

For the supplied rule card:

- 30 days old passes.
- 31 days old fails and is refused under FIN-003, unless it is also a duplicate, in which case FIN-008 takes precedence.

Read max_age_days from the supplied rules dictionary. Do not hardcode the value 30.

Use the supplied course business date, never the system clock, date.today() or datetime.now().

Compare dates as datetime.date objects, never as strings.

---

## Question 4: Meal limit check for unknown grade

What happens when grade is an empty string or is not present in the rule card?

- A. Goes to manager_review with FIN-001 check marked failed
- B. Refused with FIN-001
- C. Approved if amount is under the lowest limit
- D. Other (please describe)

[Answer]: A. Obtain the grade-specific meal limit from rules["meal_limit"] using the claim's grade as a string key.

A claim with an amount at or below its grade-specific limit passes FIN-001.

A claim exactly at the limit passes.

A claim one rupee over the limit fails FIN-001 and goes to manager_review, unless another rule requires refusal.

If the grade is unknown, empty or has no configured limit, mark FIN-001 as failed and send the claim to manager_review, unless another rule requires refusal.

Never invent a default meal limit or automatically approve a claim when its grade-specific limit is unknown.

The actual meal limits must come from the supplied rules dictionary, not hardcoded constants.

---

## Question 5: Check structure for each rule

What should each check dictionary contain?

- A. rule_id, name, checked, passed
- B. Only rule_id and passed
- C. rule_id, description, result
- D. Other (please describe)

[Answer]: A. Each check must contain exactly the documented structure:

{
    "rule_id": "...",
    "name": "...",
    "checked": "...",
    "passed": True or False
}

The checked field must explain in plain language what was compared.

Amounts should be displayed as whole rupees with commas, as required by the student guide.

Examples:

- FIN-001: "₹1,200 against the grade 3 limit of ₹2,500"
- FIN-003: "2 days old against a maximum of 30 days"
- FIN-008: "CAFE AROMA on 2026-12-07 compared against earlier claims"

When a grade has no configured meal limit, explicitly explain that the limit is unknown.

Every checked description must be non-empty, and passed must be a boolean.

Always return the three check dictionaries in this order:

FIN-001, FIN-003, FIN-008.

---

## Question 6: Return structure for different outcomes

What should the return dictionary contain?

- A. Always: decision, decided_by, checks
- B. Additional fields depending on outcome
- C. Only decision and checks
- D. Other (please describe)

[Answer]: A. Return exactly the documented result structure:

{
    "decision": "...",
    "decided_by": "...",
    "checks": [...]
}

The checks list must always contain all three rule checks.

Valid outcomes and decided_by values:

- "refused", "FIN-008": Duplicate claim.
- "refused", "FIN-003": Late claim that is not a duplicate.
- "approved", "AUTO-001": All three checks passed.
- "manager_review", "": Claim requires human review and no refusal rule takes precedence.

Never approve a claim unless all three rules have passed.

The given claim_decision.py wrapper applies additional AUTO-001 approval guardrails. Do not move, duplicate or modify that wrapper logic.

---

## Assumptions

1. **Pure function:** decide_claim() must have no external side effects. No AI calls, file operations, database queries or system clock access are permitted.

2. **Function inputs:** All required information comes from claim, rules, earlier_claims and today.

3. **Date parsing:** Expense dates are provided as YYYY-MM-DD strings and must be converted to datetime.date objects.

4. **Rule evaluation order:** FIN-001, FIN-003 and FIN-008 are always evaluated and recorded in that order.

5. **Decision priority:** Duplicate refusal takes precedence over deadline refusal. Deadline refusal takes precedence over manager review. Approval is allowed only when all three checks pass.

6. **Duplicate detection:** Build a set of normalized (vendor, expense_date) pairs once from earlier_claims.

7. **Vendor normalization:** Convert names to uppercase and collapse consecutive whitespace while removing leading and trailing whitespace.

8. **Duplicate lookup complexity:** Building the set takes O(n) time and O(n) space. Membership lookup takes O(1) average time.

9. **Earlier claims:** The supplied earlier_claims already belong to the current employee. No additional database query is needed.

10. **Grade representation:** The grade is a string, such as "1", "2", "3" or an empty string.

11. **Meal limit:** Obtain the employee's grade-specific limit from rules["meal_limit"]. Do not invent defaults or hardcode the limits.

12. **Amount representation:** The amount field is numeric and represents rupees.

13. **Exact meal limit:** An amount equal to the grade-specific limit passes. An amount one rupee above the limit fails FIN-001.

14. **Unknown grade:** A grade without a configured limit fails FIN-001 and requires manager review unless another rule requires refusal.

15. **Deadline:** Obtain max_age_days from the supplied rules dictionary. An expense exactly at the deadline passes.

16. **Business date:** Use the supplied today argument. The course application obtains this date from its existing APP_NOW configuration.

17. **Same vendor, different date:** This is not a duplicate.

18. **Empty earlier_claims:** No earlier claims means the duplicate check passes.

19. **Check descriptions:** Every check must contain a readable, non-empty description of the values compared. Format amounts as whole rupees with commas.

20. **Valid decisions:** Only approved, refused and manager_review are permitted.

21. **Decision attribution:** AUTO-001 for approval, FIN-008 for duplicate refusal, FIN-003 for deadline refusal, and an empty string for manager review.

22. **Additional guardrails:** claim_decision.py already applies the remaining automatic approval requirements. Keep that logic unchanged.

23. **Implementation scope:** Modify only claim_rules.py to implement decide_claim().

24. **Regression tests:** Never modify tests/test_module4.py or any other existing test file.

25. **Integration test receipt:** Use RC-14 for the automated receipt integration check. Preserve RC-01 for the student's manual verification.

26. **API key security:** Never open, print, expose or log API keys.

27. **Out of scope:** Do not implement additional business rules, AI-based approval decisions, manager approval workflows or database changes.

All assumptions are approved with the corrections and clarifications above.
