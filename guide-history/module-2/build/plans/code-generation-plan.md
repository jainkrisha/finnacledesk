# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Part A: split_into_rules() in build_index.py

#### Step 1: Find all rule headings using the given pattern
- [ ] Use `RULE_ID_PATTERN.finditer(text)` to find all matches in the cleaned markdown
- [ ] Store matches in a list to access their positions and groups
- [ ] Each match has: match.group(1) = rule_id, match.group(2) = title, match.end() = end position of heading

**Why finditer:** Returns match objects with positions, which we need to extract text between headings.

#### Step 2: Extract rule text for each heading
- [ ] For each match, calculate the start position of text: `match.end()`
- [ ] Calculate the end position: start of next match (or end of document for last rule)
- [ ] Extract text slice: `text[start:end]`
- [ ] Trim whitespace: `extracted_text.strip()`

**Why use positions:** A rule's text runs from its heading's end to the next heading's start. Position-based slicing ensures clean boundaries.

#### Step 3: Build rule dictionaries
- [ ] For each rule, create dict with:
  - `"rule_id"`: match.group(1)
  - `"title"`: match.group(2)
  - `"text"`: trimmed text from step 2
  - `"full_content"`: `f"{rule_id} {title}\n\n{text}"`
- [ ] Append dict to results list

**Why this structure:** Matches the docstring and what embed_passages() and build_index() expect.

#### Step 4: Return the list of rules
- [ ] Return the list of rule dicts in handbook order

**Why return list:** build_index.py iterates over rules to embed and store them.

### Part B: search() in handbook_search.py

#### Step 5: Open collection first (fail fast)
- [ ] Call `collection = open_collection()` before anything else
- [ ] If index doesn't exist, this raises FileNotFoundError with helpful message

**Why first:** Avoids wasting an API call to embed_question() if the index is missing.

#### Step 6: Embed the question
- [ ] Call `embedding = embed_question(question)` to get the question vector
- [ ] This returns a list of floats representing the question's meaning

**Why after open_collection:** Only embed if we have an index to search.

#### Step 7: Query the Chroma collection
- [ ] Call `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [ ] Chroma returns a dict with keys: "ids", "distances", "metadatas", "documents"
- [ ] Extract: ids[0], distances[0], metadatas[0] (first query result, since we sent one query)

**Why query_embeddings:** Chroma expects a list of embedding vectors. We send one query, so we wrap in a list.

#### Step 8: Build passage dictionaries with scores
- [ ] For each result (zip ids, distances, metadatas):
  - Calculate score: `max(0, min(1, 1 - distance))`
  - Extract metadata fields: rule_id, title, text, source
  - Build dict: `{"rule_id": ..., "title": ..., "text": ..., "source": ..., "score": score}`
- [ ] Append to results list

**Why clamp score:** Ensures score is always between 0 and 1, handling any edge cases.

#### Step 9: Return the passages
- [ ] Return the list of passage dicts
- [ ] If query returned no results, return empty list []

**Why list:** handler.py iterates over passages to build context.

### Part C: found_rule_ids() in handbook_search.py

#### Step 10: Build set of found rule IDs
- [ ] Extract rule_id from each dict in passages: `{p["rule_id"] for p in passages}`
- [ ] Store in a set for fast lookup

**Why set:** Checking `id in found_set` is O(1) vs O(n) for a list.

#### Step 11: Extract rule IDs from reply
- [ ] Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text
- [ ] This returns a list of strings matching the pattern (e.g., ["FIN-001", "FIN-099", "FIN-001"])

**Why findall:** Extracts all matches at once. The pattern is case-sensitive by default.

#### Step 12: Filter and deduplicate
- [ ] Iterate through extracted IDs in order
- [ ] For each ID: if it's in found_set and not yet in result list, add it to result
- [ ] This preserves order of first occurrence and removes duplicates

**Why this approach:** Maintains insertion order while deduplicating. Python dicts preserve insertion order (3.7+), or we can use a seen set.

#### Step 13: Return filtered IDs
- [ ] Return the list of verified, deduplicated rule IDs

**Why list:** handler.py iterates over IDs to build citations.

## Verification Steps

### After writing the code:
- [ ] Run `uv run pytest tests/test_module2.py` - all tests must pass (live test skipped)
- [ ] Run `uv run build_index.py` - must end with "Rules indexed: 12"
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099
- [ ] Run `uv run check.py` - all checks must pass

## Code Changes Summary

**Files:** `build_index.py` (split_into_rules body), `handbook_search.py` (search and found_rule_ids bodies)  
**What's preserved:** All imports, constants (RULE_ID_PATTERN, RULE_ID, TOP_K), given helpers (open_collection, embed_question, download, clean_markdown, embed_passages, build_index), handler.py, tests  
**What changes:** Only the three function bodies, replacing NotImplementedError

## Implementation Details

**split_into_rules algorithm:**
```python
# Pseudocode
matches = list(RULE_ID_PATTERN.finditer(text))
rules = []
for i, match in enumerate(matches):
    rule_id = match.group(1)
    title = match.group(2)
    text_start = match.end()
    text_end = matches[i+1].start() if i+1 < len(matches) else len(text)
    text = text[text_start:text_end].strip()
    full_content = f"{rule_id} {title}\n\n{text}"
    rules.append({"rule_id": rule_id, "title": title, "text": text, "full_content": full_content})
return rules
```

**search algorithm:**
```python
# Pseudocode
collection = open_collection()  # Fail fast if missing
embedding = embed_question(question)
result = collection.query(query_embeddings=[embedding], n_results=TOP_K)
passages = []
for id, distance, metadata in zip(result["ids"][0], result["distances"][0], result["metadatas"][0]):
    score = max(0, min(1, 1 - distance))
    passages.append({
        "rule_id": metadata["rule_id"],
        "title": metadata["title"],
        "text": metadata["text"],
        "source": metadata["source"],
        "score": score
    })
return passages
```

**found_rule_ids algorithm:**
```python
# Pseudocode
found_set = {p["rule_id"] for p in passages}
all_ids = RULE_ID.findall(reply)
result = []
seen = set()
for id in all_ids:
    if id in found_set and id not in seen:
        result.append(id)
        seen.add(id)
return result
```

## Constraints Confirmed
✓ Only function bodies change  
✓ All given helpers, patterns, constants preserved  
✓ No changes to handler.py, tests, other files  
✓ Case-sensitive rule ID matching  
✓ open_collection() called before embed_question()  
✓ Dynamic extraction (no hardcoded 12)  
✓ Plain Python for found_rule_ids (no AI calls)
