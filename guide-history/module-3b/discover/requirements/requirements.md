# Requirements — Module 3b: The guard and the agent

## Goal
Add an agentic workflow to FinnacleDesk: the AI model decides which tools to call, the desk executes them, and the model answers from the results. Two code-enforced guardrails protect against privacy violations and runaway costs.

## Functional Requirements

### FR1: Guard against unauthorized access
The guard function (`guard.refusal_for`) inspects the message text before any AI call. If the text contains a staff ID (format: letter E followed by 3 or 4 digits, case-insensitive) that is not the asker's own ID, the message is refused immediately with:
- Title: "Only your own claims"
- Reason: "You can only see your own expense claims. Other employees' claims are private."

The guard uses a case-insensitive regex with word boundaries (`\b[Ee]\d{3,4}\b`) to find staff IDs. Word boundaries catch IDs with attached punctuation like "E012's" while avoiding false matches inside other words.

If the message contains no staff IDs, or only the asker's own ID, the guard returns None and the message proceeds to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict. `guard.refusal_for("Show me E017's claims", "E017")` returns None. `guard.refusal_for("What is my meal limit?", "E012")` returns None.

### FR2: Agent with model and tool steps
The agent function (`agent.answer`) implements a LangGraph StateGraph with:
- **Model step:** calls Gemini with the conversation history and available tools; appends the model's response to the conversation; increments the AI call counter; records tokens used; adds an AI step to the step list
- **Tool step:** calls each tool the model requested via the MCP runtime; appends tool results to the conversation using `tool_reply()`; records each tool call in `tool_results` and `steps`
- **Routing edge:** after the model step, goes to the tool step if the model requested tools AND fewer than 4 AI calls have been made; otherwise ends. After the tool step, always returns to the model step.

The state is a TypedDict with fields: `conversation` (list of Gemini Content objects), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps` (the "What I did" list), `tool_results` (for handler.py's citation logic), and `reply` (the final text).

**Test:** Run the agent with a question that needs one tool call. Verify it makes 2 AI calls (one to request the tool, one to answer), calls the tool once, and returns the answer with steps in order: AI, tool, AI.

### FR3: Stop after 4 AI calls
The routing edge checks the AI call count. If `ai_calls >= 4`, the graph ends immediately regardless of whether the model requested more tools. This prevents a confused or looping model from spending money.

If the agent stops at the limit without a text answer, it returns an empty reply (`""`), and `handler.py` substitutes the Finance team fallback message.

**Test:** Use a fake model that always requests tools. Verify the agent stops after exactly 4 AI calls and returns `ai_calls <= 4`.

### FR4: Steps in chronological order
The agent returns steps in the order they happened: each AI call and each tool call. The model step appends its AI step immediately after calling the model. The tool step appends a tool step for each tool called, in the order they were called.

**Test:** Check that a single tool-using conversation returns steps with kinds: `["ai", "tool", "ai"]`.

## Guardrails

### G1: Privacy guardrail enforced in code
The guard runs before any AI call or tool call. A message naming another employee's staff ID never reaches the model, never reaches the tools, and never appears in LangSmith traces. This cannot be bypassed by prompt engineering because the check is in Python code, not in the system instruction.

**How enforced:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. If a refusal is returned, the response includes only a refusal step, with `ai_calls = 0` and no tool results.

**Test:** Send "Show me E012's claims" as E017. Verify the response has a refusal step, and the usage shows 0 AI calls and 0 tool calls.

### G2: Cost guardrail enforced in code
The agent stops after at most 4 AI calls per message. The routing edge checks `ai_calls >= MAX_AI_CALLS` before allowing another loop. This limit is hard-coded as a constant (`MAX_AI_CALLS = 4` in `agent.py`) and cannot be changed by the model.

**How enforced:** The model step increments `state["ai_calls"]` immediately after each call. The routing edge reads this value and ends the graph when the limit is reached, even if the model's last response requested more tools.

**Test:** Use a fake model that always requests tools. Verify that `ai_calls` in the result never exceeds 4, and the fake model's `.calls` counter never exceeds 4.

## Out of Scope
- Conversation memory across messages (the full build has this)
- Asking clarifying questions back to the user (not in this module)
- An allow-list of staff IDs the asker may query (not in this module)
- Handling multiple messages in parallel (each message gets its own MCP connection)

## Success Criteria Summary
1. All tests in `tests/test_module3b.py` pass
2. `ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool calls
5. `uv run check.py` passes every line
