# Requirements questions — Module 3b

## Assumptions I am making (no answer needed)

1. **Staff IDs follow the pattern E### (capital E + 3 digits)**. The guard should match this case-insensitively: E012, e012, E012 all count.

2. **The guard uses a regex like `\b[Ee]\d{3}\b`** to find staff IDs in the message text. The word boundary `\b` ensures we don't match E0123 or BE012.

3. **The agent state (TypedDict) tracks:** `conversation` (list of Content objects), `tools` (list of tool dicts from list_tools), `steps` (list of step dicts), `reply` (final text), `ai_calls` (count), and token counts.

4. **The model step:** calls `call_model(state["conversation"], state["tools"])`, appends result["content"] to conversation, creates ai_step(), increments ai_calls, adds tokens.

5. **The tool step:** for each tool_call in the last model result, calls `call_tool(session, name, args, asker_id)`, collects results, appends `tool_reply(calls_and_results)` to conversation, creates tool_step() for each.

6. **The routing edge:** returns "tools" if model requested tools AND ai_calls < MAX_AI_CALLS, else END. This happens after the model step.

7. **LangGraph nodes (steps) can be async def functions** that take (state, config) and return dict updates. The edge is a function that returns the next node name or END.

8. **The agent returns immediately after MAX_AI_CALLS**, even if the model didn't give a text answer yet. The reply might be empty (""), which handler.py turns into FINANCE_TEAM_REPLY.

9. **Tool results are stored as list[dict]** with {"name": tool_name, "data": result} to match what handler.py expects for _add_citations().

10. **The first message in conversation** is `types.Content(role="user", parts=[types.Part(text=text)])`.

---

## Questions

### Q1 — Should the guard check only staff IDs, or also full names?

The requirement says "names a staff ID other than the asker's". Should it also refuse "Show me Rohan Gupta's claims"?

- **A** *(recommended)* Check only staff IDs (E012, e012 format), not full names.
- **B** Check both staff IDs and full names from employees.csv.
- **C** Other (please describe).

**Why I recommend A:** The requirement specifically says "staff ID", and checking names is complex (partial names, typos). The ID pattern is precise and unambiguous.

[Answer]:A,"Check only staff IDs (E012, e012 format), not full names."

---

### Q2 — What error message should the guard return?

When refusing "Show me E012's claims" asked by E017:

- **A** *(recommended)* Title: "Cannot access other employees' data", Reason: "You can only view your own expense claims."
- **B** Title: "Unauthorized", Reason: "Access to E012's claims is denied."
- **C** Title: "Privacy violation", Reason: "Requesting another employee's information is not allowed."
- **D** Other (please describe).

**Why I recommend A:** It's clear to the employee (explains *what* they can do, not just what they can't), doesn't expose the detected ID, and uses plain language.

[Answer]:A,"Title: "Cannot access other employees' data", Reason: "You can only view your own expense claims.""

---

### Q3 — Should the agent pass `session` into the LangGraph state?

The tool step needs the MCP session to call `call_tool(session, ...)`. How should it access the session?

- **A** Put `session` in the state dict (passed to all steps).
- **B** *(recommended)* Put `session` and `asker_id` in the graph's config (accessed via `config["configurable"]`), following LangGraph patterns for external dependencies.
- **C** Use a closure (define the tool step inside `answer()` where `session` is in scope).
- **D** Other (please describe).

**Why I recommend B:** LangGraph's recommended pattern is to put external dependencies (like sessions, database connections) in config["configurable"], not in state. This keeps state serializable and follows best practices. The closure (C) also works but is less standard.

[Answer]:B,"Put `session` and `asker_id` in the graph's config (accessed via `config["configurable"]`), following LangGraph patterns for external dependencies."

---

### Q4 — What should happen if a tool call fails (raises an exception)?

If `call_tool()` raises an exception (e.g., MCP server crashed):

- **A** *(recommended)* Catch the exception, store it as the tool result, let model_tools.tool_reply() turn it into an error response for Gemini (it already handles `isinstance(result, Exception)`).
- **B** Let the exception propagate, failing the whole message.
- **C** Replace the failed tool call with a synthetic "tool unavailable" message.
- **D** Other (please describe).

**Why I recommend A:** `tool_reply()` already has logic to handle exceptions (wraps them in `{"error": str(result)}`), and passing the error to Gemini lets it recover gracefully (e.g., "The claims tool is unavailable right now").

[Answer]:A,"Catch the exception, store it as the tool result, let model_tools.tool_reply() turn it into an error response for Gemini (it already handles `isinstance(result, Exception)`)."

---

### Q5 — Should the agent compile the graph once (module-level) or on every call?

Compiling a LangGraph StateGraph creates the runnable. Should we:

- **A** Compile once at module level: `graph = StateGraph(...).add_node(...).compile()`.
- **B** *(recommended)* Compile inside `answer()` each time (simpler for now, allows passing session in config).
- **C** Use a cached @lru_cache compiled graph.
- **D** Other (please describe).

**Why I recommend B:** For this module, compiling inside the function is simpler and lets us pass the session in config cleanly. Performance isn't critical (the AI call dominates time). We can optimize later if needed.

[Answer]:B,"Compile inside `answer()` each time (simpler for now, allows passing session in config)."

---

### Q6 — What if the model stops asking for tools but doesn't provide text?

If `result["text"]` is empty and `result["tool_calls"]` is also empty (edge case: model returns nothing useful):

- **A** *(recommended)* Treat it like a normal end: return reply="" and let handler.py turn it into FINANCE_TEAM_REPLY.
- **B** Go back to the model automatically (count it as still needing an answer).
- **C** Raise an error.
- **D** Other (please describe).

**Why I recommend A:** handler.py already has fallback logic (`result.get("reply") or FINANCE_TEAM_REPLY`), so returning empty reply is safe. The model might genuinely have nothing to say.

[Answer]:A,"Treat it like a normal end: return reply="" and let handler.py turn it into FINANCE_TEAM_REPLY."
