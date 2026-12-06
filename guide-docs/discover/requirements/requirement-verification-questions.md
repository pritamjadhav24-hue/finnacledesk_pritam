# Requirements Verification Questions — Module 3b

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs in the message text. Should it match:
- A) Only exact format `E` followed by 3 digits (E012), case-insensitive (e012)
- B) `E` followed by 2 or more digits to catch E12 or E0012 too
- C) Any letter followed by 3 digits (A012, F033)
- D) Other (please describe)

**Recommended:** A — the employee CSV shows all IDs are exactly E plus 3 digits, and the tests check both E012 and e012.

**Why:** The tests explicitly check "E012's" and "e012's", and all employees in the CSV follow this exact pattern.

[Answer]:D. Match the letter E (capital or lowercase) followed by three or four digits, as a whole word (e.g., \b[Ee]\d{3,4}\b). Both "E012" and "e012" are caught, and harmless text is not refused.

## Question 2: Matching staff IDs in natural text
When someone writes "Show me E012's claims" or "What did E013 claim?", the guard needs to extract the ID from the sentence. Should it:
- A) Use a regular expression that finds the pattern anywhere in the text
- B) Split the text into words and check each word exactly
- C) Check only if the ID appears as a standalone word with word boundaries
- D) Other (please describe)

**Recommended:** A — a regex with case-insensitive matching handles both "E012's" (with possessive) and "E012" (standalone).

**Why:** Natural language may include IDs with punctuation attached (possessives, in lists). Word boundaries would miss "E012's".

[Answer]:C. Use a case-insensitive regex with word boundaries (\b[Ee]\d{3,4}\b). Word boundaries still match "E012's" and "E013?" because punctuation is a word boundary, while avoiding false matches inside other words.

## Question 3: Multiple staff IDs in one message
If someone writes "Compare E012's claims with E013's claims", should the guard:
- A) Refuse if ANY mentioned ID is not the asker's
- B) Refuse only if ALL mentioned IDs are different from the asker's
- C) Allow it if the asker's own ID is among those mentioned
- D) Other (please describe)

**Recommended:** A — if the message mentions another employee's ID at all, refuse it. This is the safest interpretation of "names a staff ID other than the asker's".

**Why:** The requirement says "a message naming another employee's staff ID" (singular), implying any occurrence should trigger refusal. The guardrail is about privacy.

[Answer]:A. Refuse if ANY staff ID in the message is not the asker's own. Use the exact refusal title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." Do not repeat the other person's ID.

## Question 4: LangGraph state structure
The agent needs to track the conversation, AI calls, tokens, tool results and steps. Should the state:
- A) Use TypedDict with all fields (conversation, ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results, reply)
- B) Use a plain dict and add keys as needed
- C) Use a Pydantic model for type safety
- D) Other (please describe)

**Recommended:** A — TypedDict gives type hints for the IDE and is the LangGraph convention, while staying simple.

**Why:** The workflow guide emphasizes simplicity for learning. TypedDict documents the state shape without adding Pydantic overhead.

[Answer]:A. Use a TypedDict keeping the conversation, counters, steps, tool results, and reply so everything answer() returns is built step by step. If a tool fails, tell the model (tool_reply() and tool_step() already handle it). No conversation memory in this module.

## Question 5: Stopping condition in the routing edge
The agent should stop after 4 AI calls or when the model gives a text answer. Should the edge logic:
- A) Check `ai_calls >= MAX_AI_CALLS` first, then check if `tool_calls` is empty
- B) Check if `tool_calls` is empty first, then check the call limit
- C) Always go to tool step if calls remain, and let the tool step decide to skip
- D) Other (please describe)

**Recommended:** A — the call limit is a hard guardrail that must be checked first to prevent runaway costs.

**Why:** Safety guardrails should be checked before deciding to continue. If we hit the limit, we stop regardless of what the model wants.

[Answer]:A. The model step counts the AI calls in the state. The edge runs right after the model step and only reads the state (never changes it): go to the tool step if the model asked for tools and fewer than 4 AI calls have been made, otherwise end. After the tool step, always go back to the model step.

## Question 6: When the agent hits the 4-call limit
If the agent stops because it reached 4 AI calls and the model never gave a text answer, should it:
- A) Return an empty reply (""), letting handler.py substitute the Finance team message
- B) Return a specific message like "I couldn't complete this within the call limit"
- C) Take the last AI response's text even if it's empty
- D) Other (please describe)

**Recommended:** A — `handler.py` already has the fallback logic to show "I couldn't answer that here. Please contact the Finance team." when reply is empty.

**Why:** The existing code handles this case. The agent should just return the state as-is, keeping the architecture simple.

[Answer]:A. Stop and return an empty reply (""), letting handler.py show the Finance team message.

---

## Assumptions

1. The MCP tools (`search_handbook`, `get_my_expense_claims`) work correctly as given in module 2 and 3a.
2. The `model_tools.py` helpers are correct and complete; we don't need to modify them.
3. Gemini's response structure (Content, Parts, FunctionCall) is handled correctly by the fake model in tests and the real model in production.
4. The agent runs in an async context provided by `mcp_runtime.py`; we write async functions.
5. LangGraph 1.2.16 has the `StateGraph` API we need (`.add_node()`, `.add_edge()`, `.add_conditional_edges()`, `.set_entry_point()`, `.compile()`).
6. The refusal format `{"title": "...", "reason": "..."}` is sufficient for the UI to display.
