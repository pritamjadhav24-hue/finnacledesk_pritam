"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state tracked through the LangGraph workflow."""
    conversation: list[types.Content]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Define the model step as a closure so it can access session
    async def model_step(state: State) -> State:
        """Call the AI model with the current conversation and available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Append the model's response to the conversation
        state["conversation"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Record the AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update the reply with the model's text
        state["reply"] = result["text"]
        
        return state
    
    # Define the tool execution step as a closure so it can access session and asker_id
    async def run_tools(state: State) -> State:
        """Execute the tools the model requested."""
        # Get the last message (the model's response with tool calls)
        last_message = state["conversation"][-1]
        
        # Extract tool calls from the message
        tool_calls = []
        if last_message.parts:
            for part in last_message.parts:
                if part.function_call:
                    tool_calls.append(part.function_call)
        
        # Execute each tool call
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                seconds = time.time() - start
                
                # Record the tool result and step
                state["tool_results"].append({"name": call.name, "data": result})
                state["steps"].append(tool_step(call.name, result, seconds))
            except Exception as e:
                calls_and_results.append((call, e))
                seconds = time.time() - start
                
                # Record the error
                state["tool_results"].append({"name": call.name, "data": e})
                state["steps"].append(tool_step(call.name, e, seconds))
        
        # Append tool results to the conversation for the model's next turn
        if calls_and_results:
            state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define the routing edge
    def should_continue(state: State) -> str:
        """Decide whether to continue to tools or end."""
        # Check the AI call limit first (hard guardrail)
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = False
        if last_message.parts:
            for part in last_message.parts:
                if part.function_call:
                    has_tool_calls = True
                    break
        
        return "tools" if has_tool_calls else END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", run_tools)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
