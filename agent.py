"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as tool_step_func

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 6: Define the state structure
class AgentState(TypedDict):
    conversation: list[types.Content]
    tools: list[dict]
    steps: list[dict]
    reply: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    last_model_result: dict  # for routing


# Step 7-9: Model step
async def model_step(state: AgentState) -> dict:
    """Call the model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append model's response to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Record this AI call
    ai_calls = state["ai_calls"] + 1
    step = ai_step(ai_calls, result)
    steps = state["steps"] + [step]
    
    # Update token counts
    input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
    output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
    total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
    
    # Update reply if model gave text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "reply": reply,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "last_model_result": result,
    }


# Step 10-12: Tool step
async def tool_step(state: AgentState, *, session: ClientSession, asker_id: str) -> dict:
    """Call the requested tools and append their results to the conversation."""
    tool_calls = state["last_model_result"]["tool_calls"]
    calls_and_results = []
    steps = list(state["steps"])
    tool_results = list(state["tool_results"])
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            calls_and_results.append((call, result))
            # Store tool result for handler's citations
            tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            calls_and_results.append((call, e))
            result = e
        
        seconds = round(time.time() - start, 2)
        step = tool_step_func(call.name, result, seconds)
        steps.append(step)
    
    # Append tool results to conversation
    conversation = state["conversation"] + [tool_reply(calls_and_results)]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


# Step 13: Routing edge
def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end."""
    last_result = state.get("last_model_result", {})
    has_tool_calls = bool(last_result.get("tool_calls"))
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tools"
    return END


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
    # Step 17: Get tools list
    tools = await list_tools(session)
    
    # Step 18: Build initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "steps": [],
        "reply": "",
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_model_result": {},
    }
    
    # Step 14-16: Build and compile graph
    # Create partial functions that bind session and asker_id
    from functools import partial
    
    tool_step_bound = partial(tool_step, session=session, asker_id=asker_id)
    
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_bound)
    
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    compiled = graph.compile()
    
    # Step 19: Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
