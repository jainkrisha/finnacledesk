# Test Report - Module 2: RAG over the Handbook

## Implementation Summary
Successfully implemented three functions to enable retrieval-augmented generation (RAG) over the FinWorks Finance Policy handbook:

1. **`split_into_rules(text)` in `build_index.py`:** Parses the cleaned handbook markdown using the given RULE_ID_PATTERN to extract 12 rules. Each rule is returned with rule_id, title, text (extracted from heading end to next heading start), and full_content (formatted for embedding).

2. **`search(question)` in `handbook_search.py`:** Opens the Chroma collection first (fail-fast on missing index), embeds the question using Gemini, queries for the TOP_K=5 closest passages, calculates scores as `max(0, min(1, 1 - distance))`, and returns passages with all metadata fields.

3. **`found_rule_ids(reply, passages)` in `handbook_search.py`:** Extracts rule IDs from Gemini's reply using regex, filters to keep only IDs present in the search results, deduplicates while preserving order of first occurrence. Plain Python only, no AI calls.

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module2.py`
**Status:** ✓ PASSED

**Output:**
```
......s                                                                  [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\_pytest\cacheprovider.py:487
  C:\Users\jaink\Workspaces\FinnacleDesk\.venv\Lib\site-packages\_pytest\cacheprovider.py:487: PytestCacheWarning: could not create cache path C:\Users\jaink\Workspaces\FinnacleDesk\.pytest_cache\v\cache\nodeids: [WinError 5] Access is denied: 'C:\\Users\\jaink\\Workspaces\\FinnacleDesk\\.pytest_cache\\v\\cache'
    config.cache.set("cache/nodeids", sorted(str(n) for n in self.cached_nodeids))
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
6 passed, 1 skipped, 1 warning in 1.35s
```

**Analysis:** All 6 unit tests passed. The 7th test (`test_live_the_meal_question_finds_fin_001`) was skipped because `RUN_LIVE=1` was not set. Tests verified:
- Handbook splits into 12 rules with unique IDs matching the pattern
- FIN-001 has correct title, text (with meal limits), and doesn't include FIN-003's content
- Closest rule comes first with score > 0.99
- Passages are sorted best-first with scores in [0,1] range and all required fields
- Only rule IDs present in search results are kept (FIN-099 filtered out)
- Made-up rule IDs never appear in citations

### 2. Build Index Test: `uv run build_index.py`
**Status:** ✓ PASSED

**Output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Analysis:** Successfully downloaded handbook from Google Docs, cleaned markdown artifacts, split into 12 rules, generated embeddings for all passages using Gemini, and stored in ChromaDB with cosine distance metric. The index is ready for searches.

### 3. Integration Test (Meal Limit): `uv run ask.py "What is my meal limit?" --as E012`
**Status:** ✓ PASSED

**Output:**
```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade, as set out in FIN-001 and HR-017:\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal\n\nPlease refer to HR-017 to confirm your specific grade (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** The question correctly found FIN-001 (Meals rule) with a score of 0.71. The reply cites FIN-001 and HR-017. The citations list contains only FIN-001 (HR-017 wasn't in the search results, so it's correctly filtered out). Confidence level is "verified" because the score is ≥ 0.7.

### 4. Integration Test (Made-up Rule): `uv run ask.py "What does rule FIN-099 say?" --as E012`
**Status:** ✓ PASSED

**Output:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding this or need further assistance, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** No citations appear for FIN-099. The confidence level is "unsure" with a note explaining that no handbook rule was cited. This correctly prevents made-up rule IDs from appearing as sources.

### 5. System Check: `uv run check.py`
**Status:** ✓ PASSED

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All 8 system checks passed:
1. Environment variables are set
2. Chat page loads via GET /
3. Employees endpoint returns staff list
4. Chat endpoint processes messages with handbook search and returns reply, steps, usage
5. Gemini API responds to test questions
6. LangSmith tracing is configured
7. Handler function returns replies
8. Handbook index exists in chroma_data/

## Code Changes
**Files:** `build_index.py` (split_into_rules body), `handbook_search.py` (search and found_rule_ids bodies)  
**Preserved:** All imports, constants (RULE_ID_PATTERN, RULE_ID, TOP_K), given helpers (open_collection, embed_question, download, clean_markdown, embed_passages, build_index), handler.py, main.py, ui/, tests

## Implementation Notes

**split_into_rules algorithm:**
- Used `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extracted rule_id (group 1) and title (group 2)
- Calculated text boundaries: from match.end() to next match.start() (or end of text for last rule)
- Trimmed extracted text and built full_content as `f"{rule_id} {title}\n\n{text}"`
- Returned list of 12 rule dicts in handbook order

**search algorithm:**
- Called `open_collection()` FIRST to fail fast if index is missing (before wasting API quota on embedding)
- Called `embed_question(question)` to get the question vector
- Queried Chroma with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extracted ids[0], distances[0], metadatas[0] (Chroma returns nested lists for batch queries)
- Calculated scores as `max(0, min(1, 1 - distance))` to clamp to [0, 1] range
- Built passage dicts with rule_id, title, text, source from metadata, plus calculated score
- Returned list of passages (empty list if no results)

**found_rule_ids algorithm:**
- Built set of found rule IDs: `{p["rule_id"] for p in passages}` for O(1) lookup
- Extracted all rule IDs from reply: `RULE_ID.findall(reply)` (case-sensitive)
- Filtered and deduplicated: for each ID, if in found_set and not yet seen, added to result
- Returned list preserving order of first occurrence in reply

## Known Issues

**LangSmith Trace Upload (HTTP 403 Forbidden):**
During testing, LangSmith trace uploads consistently returned HTTP 403 Forbidden errors. This is the same external authentication/permission issue from Module 1. The tracing is configured correctly, but the remote service rejects uploads. This does not affect FinnacleDesk's operation.

## Verification of Requirements

**FR1 (Parse handbook):** ✓ Splits into 12 rules, each with rule_id, title, text, full_content. FIN-001 doesn't contain FIN-003's content.

**FR2 (Search by similarity):** ✓ Returns TOP_K=5 passages, best first, with scores in [0,1] calculated as 1 - distance. Best match has score 0.71 for meal question.

**FR3 (Filter citations):** ✓ FIN-001 appears in citations for meal question. FIN-099 does not appear for made-up rule question. Reply mentions HR-017 but it's filtered out (not in search results).

**G1 (No invented rule IDs):** ✓ FIN-099 never appears as a citation source.

**G2 (Accurate rule boundaries):** ✓ FIN-001's text stops before FIN-003's heading.

**G3 (Scores reflect similarity):** ✓ Scores calculated from Chroma's distances, clamped to [0,1]. Best match has score 0.71 (not estimated).

**G4 (Dynamic extraction):** ✓ Used finditer() to extract all matches, no hardcoded count of 12.

**G5 (Preserve existing code):** ✓ Only modified three function bodies. All helpers, constants, tests unchanged.

## Conclusion
Module 2 implementation is complete and verified. All unit tests pass, the index builds successfully with 12 rules, integration tests confirm correct citation behavior (real rule IDs only), and the full system check passes. The RAG implementation answers questions from the handbook with verified sources only.
