# Test Report: Module 2

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
======================== 6 passed, 1 skipped in 2.46s =========================
```

All unit tests passed. The skipped test is the live test which requires `RUN_LIVE=1`.

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 has correct content and boundaries
- `test_the_closest_rule_comes_first` - Verified semantic search returns best match first
- `test_passages_are_best_first_with_all_their_fields` - Verified score range [0, 1] and all fields present
- `test_only_rule_ids_the_search_found_are_kept` - Verified filtering of made-up IDs
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified FIN-099 is filtered out from citations

---

## Index Build

**Command:** `uv run build_index.py`

**Result:**
```
2026-12-05 16:58:06,575 - __main__ - INFO -   - Rules indexed: 12
```

The handbook was successfully split into 12 rules, embedded with Gemini, and stored in ChromaDB.

---

## Live Query Test 1: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:**
✅ **PASS** - Response cites FIN-001

**Citations returned:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Verification:** The reply mentions FIN-001 multiple times ("FIN-001" appears in reply). The citations list contains only FIN-001, which the search found. No made-up rules appear.

**Confidence:** "verified" with score 0.72 (above 0.7 threshold)

---

## Live Query Test 2: Non-existent Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
✅ **PASS** - No citation for FIN-099

**Reply:**
```
"The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this question."
```

**Citations:** None returned (no "citations" key in response)

**Confidence:** "unsure" with note "The answer cites no handbook rule."

**Verification:** Gemini correctly stated that FIN-099 is not covered. The handler did not add FIN-099 to the citations list because `found_rule_ids()` filtered it out (it wasn't in the search results).

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

All checks passed:
- Environment variables configured
- Web routes functional
- Gemini API working
- LangSmith tracing configured
- Handler returns replies with correct structure
- Handbook index exists and is queryable

---

## Summary

✅ All 6 unit tests passed  
✅ Index built successfully with 12 rules  
✅ Live query finds and cites FIN-001 correctly  
✅ Made-up rule FIN-099 is never shown as a citation  
✅ All 8 quality checks passed  

**Module 2 is complete and working correctly.** The RAG system searches the handbook by semantic similarity, provides relevant rules to Gemini as context, and filters citations to show only verified sources.
