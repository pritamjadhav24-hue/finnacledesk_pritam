# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting rules, the handbook has sections like "### **FIN-001 Meals**" followed by text, then "### **FIN-003 Submission deadline**". Should FIN-001's text include everything up to (but not including) the "### **FIN-003" line?

**Options:**
A. Yes, capture all text between consecutive headings, including blank lines  
B. Yes, but trim leading/trailing whitespace from the text  
C. Capture text until the next heading, excluding the section break before it  
D. Other (please describe)

**Recommended:** B - Trim whitespace so each rule's text is clean, making embeddings more focused on actual content.

[Answer]: B. Capture the rule text from the end of its heading (using the given RULE_ID_PATTERN) to the start of the next rule heading, or to the end of the handbook, and trim whitespace. Skip any section that has no valid rule ID.

---

## Question 2: Handling the last rule
The last rule (AUTO-001) has text that continues until the "How to claim" section. Should we:

**Options:**
A. Include all remaining text after the last rule heading until end of document  
B. Stop at any heading that doesn't match RULE_ID_PATTERN (like "## How to claim")  
C. Include everything to the end, then trim  
D. Other (please describe)

**Recommended:** B - Non-rule headings like "How to claim" aren't part of the rule itself, so we stop there.

[Answer]: C. Include the text up to the next rule heading, or to the end of the handbook, and trim whitespace.

---

## Question 3: Score calculation safety
ChromaDB's cosine distance is typically 0 (identical) to 2 (opposite). Should the score formula `1 - distance` be clamped?

**Options:**
A. Yes, use `max(0, min(1, 1 - distance))` to handle any edge cases  
B. No, just `1 - distance` since cosine is always 0-2  
C. Yes, but only clamp the minimum at 0  
D. Other (please describe)

**Recommended:** A - Defensive programming ensures scores stay in [0, 1] even if distance calculations have unexpected values.

[Answer]: A. Yes, use 1 minus the cosine distance and keep it between 0 and 1, so a higher score always means a closer match.

---

## Question 4: Rule ID extraction order
When finding rule IDs the reply mentions, if the reply says "See FIN-001 and FIN-003, also FIN-001 again", should we:

**Options:**
A. Return ["FIN-001", "FIN-003"] - each ID once, in order of first mention  
B. Return ["FIN-001", "FIN-003", "FIN-001"] - preserving all mentions  
C. Return ["FIN-001", "FIN-003"] - deduplicated and sorted  
D. Other (please describe)

**Recommended:** A - "Order the reply first names them" means first occurrence only, maintaining that order.

[Answer]: A. Plain Python only, no AI call. Return each rule ID once, in the order the reply first names it, using a case-sensitive exact match, and only keep IDs that the search actually returned so a made-up rule ID can never become a source.

---

## Question 5: Passage structure validation
The tests show passages need `rule_id`, `title`, `text`, `source`, and `score`. Should `search()`:

**Options:**
A. Return exactly these five fields, copying from metadata and adding score  
B. Include additional fields from metadata if present  
C. Return only what tests require  
D. Other (please describe)

**Recommended:** A - Return exactly what's needed: the four metadata fields plus the computed score.

[Answer]: A. Return those five fields, with the best match first in the order Chroma returns them.

---

## Question 6: Empty search results handling
If ChromaDB returns fewer than TOP_K results (e.g., collection has only 4 rules but TOP_K=5):

**Options:**
A. Return whatever ChromaDB gives us (fewer than TOP_K is okay)  
B. Pad with empty passages to always return TOP_K  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - Return actual results only. The test says "len(passages) <= handbook_search.TOP_K", confirming fewer is acceptable.

[Answer]: A. Return whatever Chroma gives us, and return an empty list only when the search finds nothing. If the index has not been built yet, the given open_collection() raises a clear error asking to run build_index.py, and search() should not catch or hide that error.

---

## Assumptions

1. **RULE_ID_PATTERN is correct**: The given pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches all handbook rule headings.

2. **Cleaned text is input**: `split_into_rules()` receives text already processed by `clean_markdown()`, so bold markers are cleaned.

3. **One passage per rule**: Each rule becomes exactly one chunk for embedding, not split further by paragraph or size.

4. **Case-sensitive rule IDs**: "FIN-001" and "fin-001" are different. We match uppercase IDs only as defined by RULE_ID pattern.

5. **Gemini embedding is stable**: The same question text always produces the same (or very similar) embedding vector.

6. **Metadata persists**: ChromaDB preserves all metadata fields we store during indexing, available during search.
