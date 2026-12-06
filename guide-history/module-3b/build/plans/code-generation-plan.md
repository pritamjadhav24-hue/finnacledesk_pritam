# Code Generation Plan — Module 3b

## Step 1: Implement the guard function in `guard.py`
- [x] Import `re` module at the top
- [x] Define the regex pattern for staff IDs: `r'\b[Ee]\d{3,4}\b'`
- [x] In `refusal_for()`, use `re.findall()` to extract all staff IDs from the text
- [x] Normalize both the found IDs and the asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) doesn't match the asker's ID (uppercased), return the refusal dict
- [x] If no IDs found or all match, return `None`
- [x] Remove the `NotImplementedError` line

## Step 2: Set up imports and state structure in `agent.py`
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the five helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` as a TypedDict with eight fields: `conversation`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps`, `tool_results`, `reply`

## Step 3: Implement the model step
- [x] Define `async def model_step(state: State) -> State`
- [x] Get the MCP session from state (wait, session isn't in state—it's passed to `answer()` which will need to be accessible)
- [x] Actually, restructure: the graph nodes can't access `session` directly. We need to either pass session in state or use closures. Use a closure: define `model_step` inside `answer()` so it can access `session`
- [x] In `model_step`: call `await list_tools(session)` to get available tools
- [x] Call `await call_model(state["conversation"], tools)` and store the result
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]` token counts to state's token counters
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Update `state["reply"]` with `result["text"]`
- [x] Return the modified state

## Step 4: Implement the tool execution step
- [x] Define `async def run_tools(state: State) -> State` inside `answer()` (named `run_tools` to avoid shadowing the imported `tool_step` helper)
- [x] Get the last message from `state["conversation"]` (the model's response)
- [x] Extract tool calls from that message: iterate through `content.parts` and collect `part.function_call` for parts that have one
- [x] For each tool call: call `await call_tool(session, call.name, call.args, asker_id)` wrapped in try/except to catch errors, measuring time with `time.time()`
- [x] Collect pairs of `(call, result_or_exception)` for all tool calls
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] For each tool call, append `{"name": call.name, "data": result}` to `state["tool_results"]` (store the result even if it's an exception)
- [x] For each tool call, append `tool_step(call.name, result, seconds)` to `state["steps"]` (using the imported `tool_step` helper)
- [x] Return the modified state

## Step 5: Implement the routing edge
- [x] Define `def should_continue(state: State) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return `END`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any tool calls (iterate parts looking for `function_call`)
- [x] If tool calls exist, return `"tools"` (the name of the tool step node)
- [x] Otherwise return `END`

## Step 6: Build and run the graph
- [x] Create a `StateGraph(State)` instance
- [x] Add two nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", run_tools)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add unconditional edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Create initial state with the user's message: `initial_state = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "ai_calls": 0, ...}` (initialize all fields)
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required fields: `reply`, `steps`, `ai_calls`, token counts, `tool_results`
- [x] Remove the `NotImplementedError` line

## Step 7: Verify the code compiles
- [x] Run `uv run python -m py_compile guard.py agent.py` to check for syntax errors
- [x] Fix any import or syntax errors that appear

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py -v` to see detailed test results
- [x] Fix any failing tests by adjusting the implementation
- [x] Ensure all tests pass before proceeding

## Step 9: Run the success criteria checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears in output
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 appears and no other claim IDs
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool calls in the steps
- [x] Run `uv run check.py` and verify every check passes

## Notes
- State changes must happen only inside the step functions (nodes), never in the routing edge function
- The session object needs to be accessible to both model_step and run_tools, so define them as closures inside `answer()`
- Import `time` module in agent.py for measuring tool call duration
- When extracting tool calls from a message, handle the case where `content.parts` might be None or empty
- The node function is named `run_tools` to avoid shadowing the imported `tool_step` helper from model_tools
