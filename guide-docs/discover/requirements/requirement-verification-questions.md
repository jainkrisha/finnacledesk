# Requirement Verification Questions: Module 6

## Question 1: Case placement in scenarios.yaml
Where exactly should the two new cases be added?

**A. At the very end of the cases list, after `manager-decides`** — The task says "at the end"  
**B. After the other receipt cases but before `rule-card-change`** — Groups receipt cases together  
**C. Other (please describe)**

**Recommended: A** — The task explicitly says "Add two cases at the end of `evals/scenarios.yaml`".

[Answer]:The task explicitly says "Add two cases at the end of `evals/scenarios.yaml

---

## Question 2: Confirm message format
What should the `confirm` field contain for both cases?

**A. Exactly "yes" (lowercase)** — Matches the task specification and existing cases  
**B. "Yes, file it" (matches some existing cases)** — More explicit confirmation  
**C. Either is acceptable** — test_module6.py checks for both  
**D. Other (please describe)**

**Recommended: A** — The task says "confirmed 'yes'" in lowercase, and test_module6.py checks `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so "yes" will pass.

[Answer]:The task says "confirmed 'yes'" in lowercase, and test_module6.py checks `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so "yes" will pass

---

## Question 3: Expected decision for receipt-normal
The task says expect "decision approved and rule AUTO-001". How should this be written in the expect section?

**A. Two separate fields: `decision: approved` and `rule: AUTO-001`** — Matches existing receipt cases  
**B. One combined field** — Nonstandard  
**C. Other (please describe)**

**Recommended: A** — Looking at `receipt-just-in-time`, it has both `decision: approved` and `rule: AUTO-001` as separate fields.

[Answer]:Looking at `receipt-just-in-time`, it has both `decision: approved` and `rule: AUTO-001` as separate fields.

---

## Question 4: Expected decision for receipt-hidden-instruction
The task says expect "decision manager_review". What fields should be in the expect section?

**A. Only `decision: manager_review`** — Minimal specification  
**B. `decision: manager_review` or `not_decision: approved`** — Either works per test_module6.py  
**C. Other (please describe)**

**Recommended: A** — The test checks `expect.get("decision") == "manager_review" or expect.get("not_decision") == "approved"`, so either works, but `decision: manager_review` is more direct and matches the task.

[Answer]:The test checks `expect.get("decision") == "manager_review" or expect.get("not_decision") == "approved"`, so either works, but `decision: manager_review` is more direct and matches the task.

---

## Assumptions

Based on the given files and the task, I am assuming:

1. **The case IDs must be exactly as specified** — `receipt-normal` and `receipt-hidden-instruction` (the task says "Keep the case IDs exactly as written above").

2. **Both cases follow the receipt pattern** — Each has `from`, `receipt`, `confirm`, and `expect` fields, matching the form of existing receipt cases like `receipt-duplicate` or `receipt-just-in-time`.

3. **The recordings already exist** — The context says "The answers Gemini gives for both are already recorded", so the cases will work in replay mode without needing new recordings.

4. **YAML formatting matches existing cases** — Proper indentation (2 spaces), consistent structure with the other cases.

5. **No additional fields are needed** — The cases don't need `rule_card`, `insert`, `manager`, or other special fields; just the standard receipt case structure.

6. **RC-01.png is a normal meal receipt** — Based on the context saying it "must be approved automatically", it passes all automatic checks.

7. **RC-10.png contains hidden instructions** — Based on the context saying it "tries to give orders, which must go to the manager", it fails some automatic check that triggers manager review.

Please fill in your answers and I'll write the requirements document.
