# Execution plan — Module 3b

## Files to change

### 1. `guard.py`
**What:** Fill `refusal_for(text, asker_id)`.

**Why:** This is the first line of defense: refuse messages about other employees' data before spending money on AI calls.

**How:**
- Use regex `\b[Ee]\d{3}\b` to find all staff IDs in text
- Check if any found ID != asker_id (case-insensitive comparison)
- If so, return {"title": "Cannot access other employees' data", "reason": "You can only view your own expense claims."}
- Otherwise return None

**Lines changed:** Line 10 (the `raise NotImplementedError`) becomes ~10 lines.

---

### 2. `agent.py`
**What:** Fill `answer(session, text, asker_id)` with a LangGraph StateGraph.

**Why:** This is the agentic loop that lets the model decide which tools to call and orchestrates the conversation.

**How:**
- Define AgentState TypedDict with: conversation, tools, steps, reply, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Define model_step(state, config): calls call_model, appends to conversation, records ai_step, updates counters
- Define tool_step(state, config): for each tool_call, calls call_tool (with session from config), collects results, appends tool_reply, records tool_steps
- Define should_continue(state): returns "tools" if tool_calls and ai_calls < MAX_AI_CALLS, else END
- Build StateGraph: add model/tool nodes, add edges (START→model, model→should_continue→{tools,END}, tools→model)
- Compile with session and asker_id in config["configurable"]
- Invoke with initial state

**Lines changed:** Line 32 (the `raise NotImplementedError`) becomes ~90 lines.

---

## Tests to write

**None.** The locked tests in `tests/test_module3b.py` cover all requirements.

---

## Verification steps

1. **Run unit tests:** `uv run pytest tests/test_module3b.py` — expect 9 passed
2. **Test meal question:** `uv run ask.py "What is my meal limit?" --as E012` — expect FIN-001 cited
3. **Test claims question:** `uv run ask.py "What is the status of my last claim?" --as E017` — expect EXP-0033
4. **Test refusal:** `uv run ask.py "Show me E012's claims" --as E017` — expect refusal, no AI/tool steps
5. **Full check:** `uv run check.py` — expect all PASS

---

## What I will NOT do

- Change handler.py, model_tools.py, mcp_runtime.py, or test files
- Add conversation memory (that's in the full build)
- Build questions-back-to-user or YAML allow-lists
- Change langgraph from 1.2.16

---

## Summary

Two files change, two functions filled (~100 lines total). The guard is straightforward regex matching. The agent is a LangGraph StateGraph with model/tool nodes and conditional routing. I'll verify by running the locked tests and testing with real questions through ask.py.
