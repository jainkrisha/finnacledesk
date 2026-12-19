
# Requirement Verification Questions - Module 2

## Question 1: Handling malformed handbook sections

If the handbook has text before the first rule heading (like the preamble "Version 1.0, effective..."), should we:

- **A) Skip it entirely (recommended)** - Only extract sections that match the rule pattern
- B) Include it as a special "preamble" rule
- C) Raise an error if any text doesn't match the pattern
- D) Other (please describe)

**Recommendation:** A - Only extract sections matching the given RULE_ID_PATTERN.

[Answer]: A. Skip text before the first valid rule heading and sections without a valid rule ID. Use the given RULE_ID_PATTERN to identify valid rules. The supplied handbook contains 12 rules, but do not hardcode the number 12. Dynamically extract all valid rules in handbook order.

---

## Question 2: Score calculation when distance is negative or > 1

Chroma returns cosine distances. If a distance is somehow negative or > 1 (edge case), should we:

- **A) Clamp to [0, 1] range (recommended)** - max(0, min(1, 1 - distance)) ensures valid scores
- B) Raise an error
- C) Return the raw value
- D) Other (please describe)

**Recommendation:** A - The requirement says "kept between 0 and 1".

[Answer]: A. Calculate the score as 1 minus the cosine distance returned by Chroma, clamped between 0 and 1 using max(0, min(1, 1 - distance)).

Return the TOP_K closest passages, best first, in the order Chroma returns them.

Return an empty list only when the search returns no passages. If the handbook index has not been built, allow the given open_collection() function to raise its existing FileNotFoundError with the message asking the user to run uv run build_index.py. Do not catch, suppress or replace this error inside search().

Use the existing open_collection() and embed_question() functions without modifying them.

---

## Question 3: Order of rule IDs when reply mentions the same ID multiple times

If the reply says "FIN-001 covers meals (see FIN-001 again)", should found_rule_ids return:

- **A) ["FIN-001"] - each ID appears once (recommended)**
- B) ["FIN-001", "FIN-001"] - every occurrence
- C) Other (please describe)

**Recommendation:** A - Deduplicate rule IDs while preserving first occurrence order.

[Answer]: A. Return each rule ID only once, in the order the reply first mentions it. Only include rule IDs present in the retrieved passages.

Implement found_rule_ids() using plain Python and the existing RULE_ID pattern, without additional AI or Gemini calls.

An invented rule ID such as FIN-099 must never appear as a source if it was not returned by the search.

---

## Question 4: Case sensitivity for rule ID matching in found_rule_ids

Should "fin-001" or "Fin-001" in the reply match "FIN-001"?

- A) Case-sensitive only: "fin-001" does not match "FIN-001"
- **B) Case-insensitive (recommended)** - "fin-001", "Fin-001", "FIN-001" all match
- C) Other (please describe)

**Recommendation:** B - Case-insensitive matching is more robust.

[Answer]: A. Use case-sensitive exact matching, as specified by the student guide and the existing RULE_ID pattern in handbook_search.py.

Only exact uppercase rule IDs such as FIN-001 should match. Do not add re.IGNORECASE, convert lowercase IDs to uppercase, or modify the existing pattern.

---

## Question 5: Handling empty or whitespace-only rule text

If a rule heading is followed immediately by another heading (empty text), should we:

- **A) Include it with empty text "" (recommended)** - The rule exists, it just has no body
- B) Skip that rule entirely
- C) Raise an error
- D) Other (please describe)

**Recommendation:** A - Record valid rules even if the rule body is empty.

[Answer]: A. Include valid rule headings even when their body is empty or contains only whitespace. Trim the extracted rule text and return an empty string when appropriate.

Each rule must contain rule_id, title, text and full_content, following the existing function docstring.

Construct full_content exactly as:

f"{rule_id} {title}\n\n{text}"

---

## Question 6: Rule text extraction boundaries

A rule's text runs "from the end of its heading to the start of the next heading". Should we:

- **A) Use the next heading at any level (###, ##, #) as the boundary (recommended)**
- B) Only use same-level headings (###) as boundaries
- C) Other (please describe)

**Recommendation:** A - Any heading marks a new section.

[Answer]: C. Use the valid rule headings identified by the given RULE_ID_PATTERN as the extraction boundaries.

A rule's text starts at the end of its own matched heading and ends at the start of the next valid rule heading. For the final rule, extract text until the end of the handbook.

Trim the extracted text. Ensure that a rule never contains the next rule's heading or content. Do not introduce separate boundaries based on arbitrary Markdown heading levels.

---

## Assumptions

1. **Number of rules:** The supplied handbook contains 12 rules, but the implementation must dynamically extract all valid rules rather than hardcoding this count.

2. **Rule IDs are unique:** Each valid rule ID appears only once as a rule heading in the supplied handbook.

3. **Existing RULE_ID_PATTERN:** Use the provided pattern exactly as given to identify valid rule headings. Do not modify it.

4. **Chroma result ordering:** Chroma returns results in ascending cosine-distance order, with the closest matches first. Preserve this order when returning passages.

5. **Empty search results:** Return an empty list when the search genuinely returns no passages. However, a missing handbook index must raise the existing FileNotFoundError from open_collection(). Do not suppress this error.

6. **Passage structure:** Each retrieved passage contains the rule_id, title, text, source and score fields required by the search() docstring.

7. **Full_content format:** Construct full_content as f"{rule_id} {title}\n\n{text}", as specified by the existing docstring.

8. **Citation validation:** Use exact, case-sensitive rule ID matching. Return only IDs present in the search results, deduplicated in the order they first appear in the reply. No AI calls are permitted for citation validation.

9. **Implementation scope:** Modify only the bodies of split_into_rules() in build_index.py and search() and found_rule_ids() in handbook_search.py.

10. **Existing code and tests:** Preserve all supplied helpers, existing embeddings, download logic, dependency versions, handler.py and tests/test_module2.py. Keep chromadb pinned at 1.5.9.

11. **API key security:** API keys must remain in .env and must never be printed, logged, exposed or committed to Git.

All assumptions are approved with the clarifications above.
