# Execution Plan — Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` function.

**Changes:**
- Import `re` module for regex matching
- Write a regex pattern `\b[Ee]\d{3,4}\b` to find staff IDs (letter E + 3-4 digits, case-insensitive)
- Find all staff IDs in the message text using `re.findall()`
- Compare each found ID (normalized to uppercase) against the asker's ID (normalized to uppercase)
- If any ID doesn't match the asker's, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- If no IDs found or all IDs match the asker's, return `None`

**Why this order:** The guard must work before the agent, so we implement it first. It's also simpler (no async, no LangGraph) so it's a good warm-up.

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` function.

**Changes:**
- Import necessary types: `TypedDict` from `typing`, `StateGraph`, `END` from `langgraph.graph`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai` for Content and Part
- Define a `State` TypedDict with fields: `conversation` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `steps` (list), `tool_results` (list), `reply` (str)
- Implement `model_step(state)`: get available tools, call the model, update conversation with model's response, increment `ai_calls`, add token counts, append an AI step, update `reply` with the model's text
- Implement `tool_step(state)`: for each tool call in the last conversation message, call the tool via MCP, collect results, append tool reply to conversation, record each tool in `tool_results` and `steps`
- Implement `should_continue(state)`: return `"tools"` if the last message has tool calls and `ai_calls < MAX_AI_CALLS`, otherwise return `END`
- Build the StateGraph: add model and tool nodes, set entry point to model, add conditional edge from model (via `should_continue`), add edge from tools back to model
- Compile and invoke the graph with initial state
- Extract and return the final state as a dict with the required fields

**Why this order:** The agent depends on the guard being complete (conceptually), and it's the more complex piece involving async code and LangGraph.

## Tests to Write

No new test files needed. The module provides `tests/test_module3b.py` which is locked. All tests will verify:
- The guard refuses messages with other employees' IDs
- The guard allows messages with no ID or the asker's own ID
- The agent calls tools and returns answers in the correct order
- The agent stops after 4 AI calls
- The refusal makes no AI or tool calls
- Two messages in a row work through the chat page route

Additional verification via `ask.py`:
- Handbook search for meal limit cites FIN-001
- Claims query for E017 mentions only EXP-0033
- Cross-employee query is refused with no AI or tool calls

## What We Will NOT Do

- **Conversation memory:** Not in this module. Each message starts fresh. The full build has multi-turn memory.
- **Clarifying questions:** The agent doesn't ask the user for more information. It uses available tools and answers from them.
- **Allow-list of queryable employees:** The guard blocks ALL other employee IDs. A manager view or allow-list feature is not in this module.
- **Custom error messages per tool:** Tool failures are handled by `model_tools.tool_step()` which already formats errors. We don't add special handling.
- **Streaming responses:** The agent runs to completion and returns the full answer. No token-by-token streaming in this module.
- **Logging or telemetry beyond LangSmith:** The existing code already traces to LangSmith. We don't add additional logging.

## Summary

Two files change: `guard.py` gets regex-based ID checking, `agent.py` gets a LangGraph StateGraph. All tests are already written and locked. The work is one focused unit: a guarded agentic workflow with a 4-call limit.
