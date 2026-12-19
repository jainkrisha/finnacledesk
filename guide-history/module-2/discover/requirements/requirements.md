# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG) over the FinWorks Finance Policy handbook. The desk will search the handbook for relevant rules, provide them as context to Gemini, and show only verified sources—never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into indexed passages (split_into_rules)
Extract all rules from the handbook markdown using the given `RULE_ID_PATTERN` regex. Each rule starts with a heading like `### **FIN-001 Meals**` where the pattern captures the rule ID (FIN-001) and title (Meals).

**Rule extraction logic:**
- Skip text before the first valid rule heading and any sections without a valid rule ID
- Extract rule text from the end of its heading to the start of the next valid rule heading
- For the final rule, extract until the end of the handbook
- Trim extracted text; include rules even if their body is empty after trimming

**Return format:** List of dicts in handbook order, each with:
- `rule_id`: string (e.g., "FIN-001")
- `title`: string (e.g., "Meals")
- `text`: string (the rule body, trimmed)
- `full_content`: string formatted as `f"{rule_id} {title}\n\n{text}"` (this is what gets embedded)

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies 12 rules are extracted with unique IDs matching the pattern. `test_each_rule_has_its_id_title_and_text` checks FIN-001 has correct fields and doesn't contain FIN-003's content.

### FR2: Search handbook by semantic similarity (search)
Given a question, find the TOP_K (5) most relevant handbook passages using vector similarity.

**Search process:**
1. Convert question to vector using the given `embed_question(question)`
2. Open the Chroma collection using the given `open_collection()`
3. Query the collection with the question embedding
4. Calculate score as `max(0, min(1, 1 - cosine_distance))` for each result
5. Return passages in order Chroma returns them (closest first)

**Return format:** List of dicts, each with:
- `rule_id`: from passage metadata
- `title`: from passage metadata
- `text`: from passage metadata
- `source`: from passage metadata
- `score`: float between 0 and 1

**Edge cases:**
- Empty results: return empty list `[]`
- Missing index: allow `open_collection()` to raise its `FileNotFoundError` without catching it

**Test:** `test_the_closest_rule_comes_first` verifies the best match has highest score near 1. `test_passages_are_best_first_with_all_their_fields` checks ordering, score range [0,1], and all required fields present.

### FR3: Filter citations to verified sources (found_rule_ids)
Extract rule IDs from Gemini's reply, keeping only IDs that the search actually found, in the order the reply first mentions them.

**Filtering logic:**
1. Find all rule IDs in the reply using the existing `RULE_ID` pattern (case-sensitive, exact match)
2. Keep only IDs that appear in the `passages` list (check each passage's `rule_id` field)
3. Deduplicate: each ID appears once, preserving order of first occurrence
4. No AI calls—plain Python only

**Example:** If reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)." and passages contain only FIN-001 and FIN-003, return `["FIN-001"]` (FIN-099 is filtered out, FIN-001 is deduplicated).

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies FIN-099 is filtered out. `test_a_made_up_rule_is_never_shown_as_a_source` confirms made-up IDs never appear in citations even when Gemini mentions them.

## Guardrails

### G1: No invented rule IDs in sources
A rule ID that Gemini invents (e.g., FIN-099) must never appear as a citation source. Only IDs returned by the search can be cited.

**How enforced:** `found_rule_ids()` checks each extracted ID against the passages list. IDs not in passages are silently filtered out. `handler.py` uses this filtered list to build the citations.

**Verification:** Manual test with `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099.

### G2: Accurate rule boundaries
Each rule's text must end before the next rule's heading, ensuring rules don't swallow each other's content.

**How enforced:** `split_into_rules()` uses regex to find each rule heading's position, then extracts text from current heading's end to next heading's start (or end of document).

**Verification:** `test_each_rule_has_its_id_title_and_text` checks FIN-001's text doesn't contain "FIN-003".

### G3: Scores reflect actual similarity
Scores must be between 0 and 1, calculated as 1 minus cosine distance, never estimated or hardcoded.

**How enforced:** `search()` reads distances from Chroma's query result and applies the formula `max(0, min(1, 1 - distance))`.

**Verification:** `test_the_closest_rule_comes_first` checks the best match has score > 0.99 (almost 1 for identical embeddings).

### G4: Dynamic extraction without hardcoded counts
The implementation must extract all valid rules dynamically, not hardcode the number 12.

**How enforced:** `split_into_rules()` uses `RULE_ID_PATTERN.finditer()` to find all matches, regardless of count.

**Verification:** Code review—no literal `12` appears in the extraction logic.

### G5: Preserve existing code and security
No changes to given helpers, embeddings, handler.py, tests, or chromadb version. API keys stay in `.env`.

**How enforced:** Only modify function bodies of `split_into_rules()`, `search()`, and `found_rule_ids()`. Never print or log API keys.

**Verification:** Key check at Finish stage scans staged files for API keys.

## Testing Strategy
- **Unit tests:** `tests/test_module2.py` runs with saved handbook, fake embedder, and throwaway Chroma collection (no API key needed). Tests verify parsing, search ordering, score calculation, and citation filtering.
- **Live test:** `test_live_the_meal_question_finds_fin_001` uses real index and API key when `RUN_LIVE=1`. Skipped by default.
- **Build test:** `uv run build_index.py` must end with "Rules indexed: 12".
- **Integration tests:** 
  - `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
  - `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099
- **System check:** `uv run check.py` verifies full integration with handler.

## Non-Functional Requirements
- **Maintainability:** Code uses existing patterns (open_collection, embed_question) without modification
- **Error handling:** Missing index raises clear FileNotFoundError asking user to run build_index.py
- **Performance:** Search returns TOP_K=5 results to limit token usage while providing sufficient context
