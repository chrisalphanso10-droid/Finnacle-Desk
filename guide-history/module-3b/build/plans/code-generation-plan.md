# Code generation plan — Module 3b

## Function 1: `guard.refusal_for()` in `guard.py`

- [x] **Step 1:** Import `re` and define the staff ID pattern: `\b[Ee]\d{3}\b`.

- [x] **Step 2:** Use `re.findall(pattern, text)` to extract all staff IDs from the message.

- [x] **Step 3:** Normalize both found IDs and asker_id to uppercase for comparison.

- [x] **Step 4:** Check if any found ID != asker_id. If so, return the refusal dict. Otherwise return None.

---

## Function 2: `agent.answer()` in `agent.py`

### Setup (Steps 5-6)

- [x] **Step 5:** Import TypedDict, StateGraph, END from langgraph, and helpers from model_tools.

- [x] **Step 6:** Define AgentState(TypedDict) with fields: conversation, tools, steps, reply, ai_calls, input_tokens, output_tokens, total_tokens, tool_results.

### Model step (Steps 7-9)

- [x] **Step 7:** Define async `model_step(state, config)` function.

- [x] **Step 8:** Inside model_step: call `await call_model(state["conversation"], state["tools"])`, append result["content"] to conversation, create ai_step and append to steps, increment ai_calls, add tokens, store last_model_result for routing.

- [x] **Step 9:** Return dict updates (conversation, steps, ai_calls, tokens, last_model_result).

### Tool step (Steps 10-12)

- [x] **Step 10:** Define async `tool_step(state, config)` function.

- [x] **Step 11:** Get session and asker_id from config["configurable"]. For each tool_call in state["last_model_result"]["tool_calls"]: call await call_tool (wrapped in try/except), collect results as (call, result) tuples.

- [x] **Step 12:** Append tool_reply(calls_and_results) to conversation, create tool_step for each call, append to steps, store tool_results as list of dicts. Return updates.

### Routing edge (Step 13)

- [x] **Step 13:** Define `should_continue(state)` function: return "tools" if state.get("last_model_result", {}).get("tool_calls") and state["ai_calls"] < MAX_AI_CALLS, else END.

### Graph assembly (Steps 14-16)

- [x] **Step 14:** Create StateGraph(AgentState), add nodes ("model": model_step, "tools": tool_step).

- [x] **Step 15:** Add edges: set_entry_point("model"), add_conditional_edges("model", should_continue, {"tools": "tools", END: END}), add_edge("tools", "model").

- [x] **Step 16:** Compile graph with config schema for configurable keys.

### Execution (Steps 17-19)

- [x] **Step 17:** Call await list_tools(session) to get tools list.

- [x] **Step 18:** Build initial state with conversation containing the user's message, tools list, empty lists for steps/tool_results, zero counters.

- [x] **Step 19:** Invoke graph with state and config containing session/asker_id, extract final state, build return dict with reply/steps/counters/tool_results.

---

## Why this design

**TypedDict for state:** LangGraph wants typed state for validation. TypedDict gives us type hints without runtime overhead.

**Storing last_model_result in state:** The routing edge needs to check tool_calls, and the tool step needs the calls too. Storing it in state (not as a local variable) makes it accessible to both.

**Session in config:** LangGraph's recommended pattern for external dependencies like connections. Keeps state serializable.

**Try/except around tool calls:** Tools can fail (MCP server down, etc.). Catching exceptions and passing them to tool_reply() lets Gemini recover gracefully rather than crashing the whole message.

**Conditional edges syntax:** `add_conditional_edges(source, func, mapping)` where func returns a key from mapping. We return "tools" or END, and the mapping routes accordingly.

**Async throughout:** model_tools functions are async (they use aio.models.generate_content and await session.call_tool), so our steps must be async too.
