# Module 2 Audit Trail

## Start, 2026-12-05T16:30:50Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md, read the steering workflow and existing code.

**Decision:** Starting G.U.I.D.E. workflow for Module 2. Ready to write requirements questions.

## Requirements, 2026-12-05T16:39:35Z
**Student said:** "i have answered all questios continue next"

**Done:** Received answers to all six requirements questions.

**Decision:** Proceeding to write requirements.md with the confirmed design choices.

## Requirements (clarification), 2026-12-05T16:51:14Z
**Student said:** "Yes, that aligns with my expectations. Please add that one line to FR2 in requirements.md, then approve and continue to the execution plan."

**Done:** Added clarification to FR2 that search() does not catch or hide the FileNotFoundError from open_collection().

**Decision:** Requirements approved. Proceeding to execution plan.

## Execution plan, 2026-12-05T16:53:36Z
**Student said:** "approve and continue"

**Done:** Wrote execution-plan.md with three functions to modify, testing strategy, and what won't change.

**Decision:** Execution plan approved. Proceeding to code generation plan.

## Code generation plan, 2026-12-05T16:55:15Z
**Student said:** "approve and continue"

**Done:** Wrote code-generation-plan.md with 8 steps, each with detailed checkboxes.

**Decision:** Code generation plan approved. Beginning code implementation.

## Code and test run, 2026-12-05T17:13:01Z
**Student said:** "done checks passed. approved and proceed to finish"

**Done:** Implemented three functions (split_into_rules, search, found_rule_ids), ran all tests (6 passed), built index (12 rules), tested live queries (FIN-001 cited, FIN-099 rejected), ran check.py (8/8 passed), wrote test report.

**Decision:** Code and test run approved. Proceeding to Finish.

## Finish, 2026-12-05T17:13:14Z
**Done:** Module 2 complete. Implemented RAG over the Finance handbook with three functions:
- `split_into_rules()`: Parses 12 rules from handbook using regex, maintaining correct boundaries
- `search()`: Semantic search using Gemini embeddings and ChromaDB cosine similarity, returns passages with scores 0-1
- `found_rule_ids()`: Filters Gemini's citations to show only rules the search actually found

**Verification completed:**
- Unit tests: 6 passed, 1 skipped (live test)
- Index build: 12 rules embedded and stored
- Live test 1: "What is my meal limit?" correctly cites FIN-001
- Live test 2: "What does rule FIN-099 say?" shows no citation for made-up rule
- Code quality: 8/8 checks passed
- Student manual checks: passed

**Decision:** Ready for staging and commit. Awaiting student's commit message.
