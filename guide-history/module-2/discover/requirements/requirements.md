# Requirements: Module 2 - RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk must search the handbook, find relevant rules, provide them to Gemini as context, and show only verified sources—never citing rule IDs that Gemini invents.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the handbook markdown into 12 individual rules, each identified by its rule ID (FIN-001, FIN-003, AUTO-001, etc.).

**Why:** Each rule becomes one passage for embedding and search. Smaller, focused chunks improve search relevance compared to searching the entire document.

**Details:**
- Use the given `RULE_ID_PATTERN` regex: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`
- Extract rule_id (e.g., "FIN-001"), title (e.g., "Meals"), and text (the paragraph(s) following the heading)
- Text runs from the end of the heading to the start of the next rule heading, or to the end of the document
- Trim leading/trailing whitespace from each rule's text
- Create full_content as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` confirm 12 rules are found, each with correct boundaries (FIN-001 text doesn't include FIN-003's heading).

---

### FR2: Search handbook by semantic similarity
**What:** Given a question, find the TOP_K (5) most relevant handbook passages using embeddings and cosine similarity.

**Why:** Semantic search finds rules by meaning, not just keywords. "What can I claim for lunch?" should find FIN-001 (Meals) even though "lunch" isn't in the rule text.

**Details:**
- Call `embed_question()` to convert the question into a vector (uses Gemini with RETRIEVAL_QUERY task type)
- Call `open_collection()` to access the ChromaDB index (cosine distance metric)
- If the index hasn't been built, `open_collection()` raises a clear error; `search()` does not catch or hide it
- Use ChromaDB's `query()` method to find the closest passages
- Return passages best-match-first, each with five fields: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
- Score = `max(0, min(1, 1 - distance))` where distance is ChromaDB's cosine distance
- Return whatever ChromaDB finds (may be fewer than TOP_K if the index is small)

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify correct ordering, score range [0, 1], and all required fields present.

---

### FR3: Show only verified sources
**What:** Extract rule IDs that Gemini mentions in its reply, keeping only those that the search actually found.

**Why:** Gemini sometimes invents plausible-sounding rule IDs (like FIN-099). The Finance team must trust that every cited source is real and was used to generate the answer.

**Details:**
- Find all rule IDs in the reply using regex `\b[A-Z]+-\d{3}\b` (case-sensitive, uppercase only)
- Keep only IDs that appear in the passages list (by checking `passage["rule_id"]`)
- Return IDs in the order they first appear in the reply (deduplicate: each ID once)
- This is plain Python string matching—no AI call

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` confirm that made-up IDs like FIN-099 are filtered out.

---

## Guardrails: What Must Never Happen

### G1: Never cite a rule ID the search didn't find
**Risk:** If Gemini invents "FIN-099" and we show it as a source, the Finance team may try to look it up and lose trust in the system.

**Enforcement:** `found_rule_ids()` acts as a whitelist filter. Only IDs present in the search's `passages` list can be returned. The handler's citations list is built from this filtered set.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that FIN-099 (which Gemini mentions but the search never found) does not appear in citations.

---

### G2: Never break rule boundaries
**Risk:** If FIN-001's text includes FIN-003's heading and content, search results will be confusing and inaccurate.

**Enforcement:** `split_into_rules()` stops each rule's text at the next rule heading. The regex finds all rule headings, and we slice text between consecutive matches.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text does not contain "FIN-003".

---

### G3: Never alter given code
**Risk:** Changing `embed_question()`, `open_collection()`, or the embedding process could break compatibility with the index or introduce untested behavior.

**Enforcement:** Only three functions are modified: `split_into_rules()`, `search()`, and `found_rule_ids()`. All other code remains unchanged.

**Test:** Code review during execution plan approval and at finish.

---

## How Each Requirement Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module2.py` must pass. These tests use:
   - The saved handbook file (no download needed)
   - A fake embedder (no API key needed)
   - A throwaway ChromaDB collection (no real index needed)

2. **Index build:** `uv run build_index.py` must end with "Rules indexed: 12", confirming all 12 rules were found and stored.

3. **Live search test 1:** `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001, and the citations list must contain only rules that Gemini actually named.

4. **Live search test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099 (since it doesn't exist).

5. **Code quality:** `uv run check.py` must pass (runs Ruff linter/formatter checks on all Python files).

---

## Summary

This module implements retrieval-augmented generation (RAG): the handbook is embedded once (build_index.py), then each question triggers a semantic search (handbook_search.py) that finds relevant rules. Those rules become context for Gemini's answer, and the handler filters Gemini's citations to show only rules the search actually found. This ensures every source is verifiable and traceable.
