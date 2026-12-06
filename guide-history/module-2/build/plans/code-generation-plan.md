# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store matches as a list to access positions and groups
- [x] Loop through matches, extracting rule_id and title from each match
- [x] For each rule, slice text from end of current match to start of next match (or end of text for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Test with: `uv run pytest tests/test_module2.py -k "test_the_handbook_splits"`

## Step 2: Implement `search()` in handbook_search.py
- [x] Call `embedding = embed_question(question)` to get question vector
- [x] Call `collection = open_collection()` to get ChromaDB collection (let errors propagate)
- [x] Query collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract results from query response (ids, metadatas, distances are parallel lists)
- [x] Loop through results, building passage dict for each
- [x] For each passage: extract rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Add score to passage dict
- [x] Return list of passage dicts (already sorted best-first by ChromaDB)
- [x] Test with: `uv run pytest tests/test_module2.py -k "test_the_closest_rule" -k "test_passages_are_best"`

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Initialize empty result list
- [x] Loop through extracted IDs in order
- [x] For each ID: if it's in valid_ids AND not already in result, append to result
- [x] Return result list (maintains order, deduplicated, only found IDs)
- [x] Test with: `uv run pytest tests/test_module2.py -k "test_only_rule_ids" -k "test_a_made_up"`

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test will be skipped)
- [x] Record test output showing passed count

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Confirm final line shows "Rules indexed: 12"

## Step 6: Test with live queries via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Verify citations list contains only rules mentioned in reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (Ruff linter/formatter)

## Step 8: Write test report
- [x] Document all test results with actual output
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed" line from build_index.py
- [x] Show relevant portions of the two ask.py outputs
- [x] Show check.py results

---

**Note:** Each checkbox will be ticked in the same response where the step is completed, not in advance.
