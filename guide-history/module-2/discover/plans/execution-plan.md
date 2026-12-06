# Execution Plan: Module 2

## Overview
Implement three functions to enable RAG (retrieval-augmented generation) over the Finance handbook. All work is in existing files; no new files are created except optional test files.

## Files to Modify

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError).

**Why:** Parse the cleaned handbook markdown into 12 individual rules for embedding and indexing.

**What it does:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (positions and groups)
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text: from end of current heading to start of next heading (or end of document)
- Trim whitespace from text
- Build full_content = f"{rule_id} {title}\n\n{text}"
- Return list of dicts: `[{"rule_id": "...", "title": "...", "text": "...", "full_content": "..."}, ...]`

**Dependencies:** Given `RULE_ID_PATTERN`, `clean_markdown()` output

---

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError).

**Why:** Find the TOP_K most relevant handbook passages for a given question using semantic search.

**What it does:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection (error propagates if index missing)
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"])`
- For each result, extract metadata fields (rule_id, title, text, source) and compute score
- Score = `max(0.0, min(1.0, 1.0 - distance))` for each distance in results
- Return list of passage dicts with five fields: rule_id, title, text, source, score
- Order: best match first (ChromaDB already returns them sorted by distance)

**Dependencies:** Given `embed_question()`, `open_collection()`, `TOP_K`

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError).

**Why:** Filter Gemini's cited rule IDs to show only those the search actually found.

**What it does:**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)` (returns list like ["FIN-001", "FIN-003", "FIN-099"])
- Build set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Keep only rule IDs that appear in both: iterate through findall results, check if each is in the valid set
- Deduplicate: add to result list only if not already present (maintains first-mention order)
- Return filtered list

**Dependencies:** Given `RULE_ID` regex pattern

---

## Tests to Run

### During development (after each function):
1. `uv run pytest tests/test_module2.py -k <test_name>` for specific test
2. `uv run pytest tests/test_module2.py` for all tests (live test skipped by default)

### Final verification:
1. `uv run pytest tests/test_module2.py` - all pass except live test skipped
2. `uv run build_index.py` - ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. `uv run check.py` - all pass

---

## What We Will NOT Do

- **No changes to given functions:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()`
- **No changes to handler.py, main.py, or ui/ files:** These already use our functions correctly
- **No changes to locked test file:** `tests/test_module2.py` remains untouched
- **No new dependencies:** Use only what's already pinned in pyproject.toml (chromadb==1.5.9)
- **No chunking or splitting strategies:** One passage per rule, as given
- **No optimization or caching:** Straightforward implementation following the requirements
- **No additional features:** Just the three functions as specified

---

## Implementation Order

1. **`split_into_rules()`** - Parse handbook into rules (enables index building)
2. **`search()`** - Query the index for relevant passages (enables handbook search)
3. **`found_rule_ids()`** - Filter rule IDs to verified sources only (completes the RAG pipeline)

Each function will be tested immediately after implementation using the relevant test from test_module2.py.

---

## Estimated Scope

- **Three functions:** ~60 lines of Python total
- **No new files:** Work only in existing build_index.py and handbook_search.py
- **Testing:** Existing test file covers all cases; no new tests required (optional tests can be added separately)
