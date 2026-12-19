# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py` - Function: `split_into_rules(text)`
**What changes:** Fill the body of `split_into_rules(text)`.

**Current state:** The function raises `NotImplementedError`. The given parts (download, clean_markdown, embed_passages, build_index, main) are complete and working.

**Changes needed:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings in the cleaned markdown
- For each match, extract rule_id (group 1), title (group 2)
- Calculate text boundaries: from end of current heading to start of next heading (or end of document for last rule)
- Extract and trim the text for each rule
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Lines affected:** Approximately lines 90-100 (the function body only).

### 2. `handbook_search.py` - Function: `search(question)`
**What changes:** Fill the body of `search(question)`.

**Current state:** The function raises `NotImplementedError`. The given helpers `open_collection()` and `embed_question()` are complete and working.

**Changes needed:**
- Call `open_collection()` FIRST (before embed_question) to fail fast if index is missing
- Call `embed_question(question)` to get the question vector
- Query the collection with the embedding: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results and calculate scores: `max(0, min(1, 1 - distance))`
- Build result dicts with rule_id, title, text, source (from metadata) and score
- Return list of passage dicts

**Lines affected:** Approximately lines 60-75 (the function body only).

### 3. `handbook_search.py` - Function: `found_rule_ids(reply, passages)`
**What changes:** Fill the body of `found_rule_ids(reply, passages)`.

**Current state:** The function raises `NotImplementedError`.

**Changes needed:**
- Build a set of rule_ids from the passages list for fast lookup
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply (case-sensitive)
- Filter to keep only IDs that are in the passages set
- Deduplicate while preserving order of first occurrence
- Return filtered list

**Lines affected:** Approximately lines 78-85 (the function body only).

## Tests

### Existing tests (locked file - will not change)
`tests/test_module2.py` contains 7 tests:
1. `test_the_handbook_splits_into_its_12_rules` - verifies 12 rules extracted with unique IDs
2. `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 has correct fields, no overlap with FIN-003
3. `test_the_closest_rule_comes_first` - verifies best match has highest score near 1
4. `test_passages_are_best_first_with_all_their_fields` - verifies ordering, score range, all fields present
5. `test_only_rule_ids_the_search_found_are_kept` - verifies FIN-099 is filtered out
6. `test_a_made_up_rule_is_never_shown_as_a_source` - verifies made-up IDs never appear in citations
7. `test_live_the_meal_question_finds_fin_001` - calls real API (skipped unless RUN_LIVE=1)

All tests use a fake embedder and throwaway collection except the live test.

### New tests (optional)
None planned. The existing tests cover the requirements completely.

## Integration Points

### Input to split_into_rules
`build_index.py` calls `split_into_rules(cleaned_content)` where `cleaned_content` is the handbook markdown after `clean_markdown()` has removed Google Docs artifacts.

### Output from split_into_rules
Returns list of dicts used by `embed_passages()` to generate embeddings and by `build_index()` to store in Chroma.

### Input to search
`handler.py` calls `search_handbook(message_text)` (which wraps `handbook_search.search()`) with the user's question.

### Output from search
Returns list of passage dicts used by `handler.py` to build context for Gemini and to call `found_rule_ids()`.

### Input to found_rule_ids
`handler.py` calls `found_rule_ids(reply, passages)` where `reply` is Gemini's response and `passages` is the search result.

### Output from found_rule_ids
Returns filtered list of rule IDs used by `handler.py` to build the citations list (only rules that appear in both reply and passages).

## What We Will Not Do

1. **Not changing any other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `gemini_client.py`, and `tests/test_module2.py` remain unchanged.

2. **Not modifying given helpers:** `open_collection()`, `embed_question()`, `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in build_index.py stay as they are.

3. **Not changing patterns or constants:** `RULE_ID_PATTERN` in build_index.py, `RULE_ID` in handbook_search.py, `TOP_K`, `COLLECTION_NAME`, `CHROMA_DATA_DIR` remain unchanged.

4. **Not changing chromadb version:** Keep chromadb pinned at 1.5.9 in pyproject.toml.

5. **Not making AI calls in found_rule_ids:** Use only plain Python regex and list operations.

6. **Not hardcoding rule count:** Don't assume exactly 12 rules; extract all valid rules dynamically.

7. **Not adding logging of API keys:** Use keys but never print or log them.

8. **Not adding extra tests:** The locked test file covers everything.

## Order of Work

1. Implement `split_into_rules()` in build_index.py
   - Use RULE_ID_PATTERN.finditer() to find all headings
   - Extract rule boundaries and text
   - Build and return rule dicts

2. Implement `search()` in handbook_search.py
   - Call open_collection() first (fail fast on missing index)
   - Embed question
   - Query Chroma collection
   - Calculate scores and build result dicts

3. Implement `found_rule_ids()` in handbook_search.py
   - Extract IDs from reply using RULE_ID.findall()
   - Filter to keep only IDs in passages
   - Deduplicate preserving order

4. Run `uv run pytest tests/test_module2.py` to verify all tests pass

5. Run `uv run build_index.py` to verify it completes with "Rules indexed: 12"

6. Run `uv run ask.py "What is my meal limit?" --as E012` to test integration

7. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify no citation for made-up IDs

8. Run `uv run check.py` to verify full system integration

## Implementation Notes

**Why open_collection() first in search():** If the index doesn't exist, we want to fail immediately with the helpful FileNotFoundError message asking the user to run build_index.py. Calling embed_question() first would waste time and API quota before discovering the index is missing.

**Why case-sensitive matching:** The handbook uses uppercase rule IDs (FIN-001, AUTO-001, etc.) and the RULE_ID pattern matches uppercase only. Gemini is instructed to cite rule IDs, so it should use the correct case. Case-sensitive matching is simpler and matches the existing pattern.

**Why deduplicate rule IDs:** If Gemini mentions "FIN-001" three times, we don't want three identical citations. Deduplicating gives one citation per rule, which is clearer for users.

**Why use regex for rule boundaries:** The handbook has a consistent structure with `###` headings for rules. Using RULE_ID_PATTERN to find boundaries ensures we extract exactly what the pattern defines as a rule, nothing more or less.
