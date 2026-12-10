# Requirements — Module 3b

## Goal
Build the agent that powers FinnacleDesk: an agentic loop where the AI model decides which tool to call, the desk calls it, and the model answers from the results. Add a code-enforced guard that refuses questions about other employees' data before any AI call, and limit the agent to 4 AI calls per message to prevent runaway costs.

## Functional requirements

### FR1: Refuse messages naming other employees' IDs
`guard.refusal_for(text, asker_id)` searches the message for staff IDs matching the pattern `E###` (case-insensitive: E012, e012, etc.). If it finds an ID that isn't the asker's own, it returns `{"title": "Cannot access other employees' data", "reason": "You can only view your own expense claims."}`. Otherwise it returns `None` (message may proceed).

The guard runs before any AI call or tool call, enforced by `handler.py`'s control flow.

**Tested by:** `test_the_guard_refuses_another_employees_id` (E012, E013 refused when asked by E017), `test_the_guard_lets_through_no_id_or_the_askers_own` (no ID or E017 allowed for E017), `test_a_refused_message_makes_no_ai_call_and_no_tool_call` (integration: refused message has no model calls, only "refusal" step).

### FR2: Agent loops between model and tools
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with:
- **Model step:** calls `call_model(conversation, tools)`, appends result to conversation, records AI step, increments counters
- **Tool step:** for each tool_call, calls `call_tool(session, name, args, asker_id)`, collects results, appends tool_reply to conversation, records tool steps
- **Routing edge:** after model step, goes to tool step if tools requested AND under MAX_AI_CALLS, else END

The agent returns: reply (final text), steps (in order), ai_calls, token counts, tool_results.

**Tested by:** `test_the_agent_calls_the_tool_then_answers` (tool called, reply returned), `test_the_steps_are_in_the_order_they_happened` (order: ai, tool, ai), `test_the_tokens_are_added_up` (tokens summed correctly).

### FR3: Stop after 4 AI calls
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call. After the 4th call, the graph ends even if the model requested more tools. The reply might be empty (""), which handler.py converts to FINANCE_TEAM_REPLY.

**Tested by:** `test_the_agent_stops_after_four_ai_calls` (model that never stops asking for tools: at most 4 AI calls made).

### FR4: Return steps in order
Steps are appended to `state["steps"]` as they happen: `ai_step()` after each model call, `tool_step()` after each tool call. The final result preserves this order.

**Tested by:** `test_the_steps_are_in_the_order_they_happened` (order: ["ai", "tool", "ai"]).

### FR5: Work through the chat page
The agent runs with a fresh MCP connection for each message, managed by `mcp_runtime.run_with_mcp()`. Multiple messages in a row each get their own connection.

**Tested by:** `test_two_messages_in_a_row_through_the_chat_page` (POST /api/chat twice, both succeed).

## Guardrails

### GR1: Guard runs before model, enforced by code
`handler.py` calls `guard.refusal_for()` before `agent.answer()`. A refused message returns immediately with a refusal step, never reaching the AI model or tools. This cannot be bypassed by prompt injection.

**How it's enforced:** Control flow in `handler.py` (if refusal: return immediately).

**Tested by:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` (model.calls == 0, steps == ["refusal"]).

### GR2: AI call limit enforced by code
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another loop. After 4 calls, the graph ends. This cannot be bypassed by a confused model asking for tools forever.

**How it's enforced:** Conditional in routing edge, checked before every potential model call.

**Tested by:** `test_the_agent_stops_after_four_ai_calls` (model.calls <= 4).

### GR3: State changes only in nodes
LangGraph ignores state changes made in edges. All state modifications (appending to conversation, incrementing counters, adding steps) happen inside model_step and tool_step functions, not in the routing edge.

**How it's enforced:** Following LangGraph design patterns — edge is a pure function returning next node name.

**Tested by:** `test_the_agent_calls_the_tool_then_answers` warns "Is state being changed in an edge?" if reply is empty.

### GR4: Don't modify given code
`handler.py`, `model_tools.py`, `mcp_runtime.py`, and test files remain unchanged. Only `guard.py` and `agent.py` gain implementations. Library versions stay at langgraph 1.2.16.

**How it's enforced:** Only fill the two function bodies.

**Tested by:** All tests pass with unchanged infrastructure.

## How each requirement will be tested

| Requirement | Test method | Pass criterion |
|-------------|-------------|----------------|
| FR1 — Guard refuses other IDs | Unit tests with guard.refusal_for() | E012 refused for E017, E017 allowed for E017 |
| FR2 — Agent loops | Unit test with fake model | Model called, tool called, reply returned |
| FR3 — Stop at 4 calls | Unit test with model that loops forever | At most 4 calls made |
| FR4 — Steps in order | Unit test checks step kinds | ["ai", "tool", "ai"] |
| FR5 — Works through chat page | Integration test via TestClient | Two POSTs succeed |
| GR1 — Guard before model | Integration test counts model calls | Refused message: 0 calls |
| GR2 — Limit enforced | Unit test with looping model | Stops at MAX_AI_CALLS |
| GR3 — State in nodes only | Test checks reply is not empty | Reply present (not lost to edge) |
| GR4 — Only two files change | Tests run with given code | All 9 tests pass |

## Verification steps (success criteria)

1. `uv run pytest tests/test_module3b.py` — all 9 passed
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, no AI/tool steps
5. `uv run check.py` — all checks PASS

---

## Summary
This module delivers the core agent loop (about 100 lines total across two files): a guard that enforces data access rules before the model sees the message, and a LangGraph agent that orchestrates tool calls. The key insights: (1) code-enforced guardrails are tamper-proof, (2) agents are just loops with routing decisions, (3) LangGraph's pattern is state-in-nodes, routing-in-edges.
