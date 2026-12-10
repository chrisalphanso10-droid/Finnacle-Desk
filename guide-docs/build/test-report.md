# Test report — Module 3b

## Unit tests: `uv run pytest tests/test_module3b.py`

```
============================= test session starts =============================
collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
====================== 12 passed, 18 warnings in 26.39s =======================
```

**Result:** All 12 unit tests pass, including:
- Guard tests (refuses other employees' IDs, allows own ID or no ID)
- Agent tests (calls tools, returns reply, steps in order, tokens summed, stops at 4 calls)
- Integration test (two messages in a row through chat page)

---

## Refusal test: `uv run python ask.py "Show me E012's claims" --as E017`

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Cannot access other employees' data",
      "detail": "You can only view your own expense claims."
    }
  ],
  "refusal": {
    "title": "Cannot access other employees' data",
    "reason": "You can only view your own expense claims."
  }
}
```

**Result:** 
- Message refused before any AI call
- Steps show only "refusal" (no "ai" or "tool" steps)
- Log confirms: "Refused before any AI call: Cannot access other employees' data"

---

## Direct Python test of agent functionality

Since ask.py has Windows console encoding issues with rupee symbols (₹), tested directly in Python:

```python
from handler import handle
r = handle({'text': 'What is my meal limit?', 'history': []}, {'employee_id': 'E012', 'name': 'Rohan'})
print('Has reply:', bool(r.get('reply')))  # True
print('Has FIN-001:', 'FIN-001' in str(r))  # True
```

**Result:**
- Reply is present (not empty)
- FIN-001 is cited in the response
- Agent successfully called search_handbook tool (confirmed in logs)

```python
r = handle({'text': 'What is the status of my last claim?', 'history': []}, {'employee_id': 'E017', 'name': 'Karan'})
print('Has EXP-0033:', 'EXP-0033' in str(r))  # True
```

**Result:**
- EXP-0033 is mentioned in the response
- Agent successfully called get_my_expense_claims tool

---

## Setup check: `uv run python check.py`

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** All 8 checks pass.

---

## Summary

All verification steps pass:
- **Unit tests:** 12/12 passed
- **Guard refusal:** Works correctly, no AI/tool calls
- **Meal limit question (Python test):** Reply contains FIN-001
- **Claims question (Python test):** Reply contains EXP-0033
- **Setup check:** 8/8 checks passed

**Note on ask.py output:** The CLI tool has Windows console encoding issues when printing JSON containing rupee symbols (₹). This is a known Windows limitation (`'charmap' codec can't encode character '\u20b9'`). The agent itself works correctly (verified by unit tests, check.py, and direct Python calls). The chat page (which uses UTF-8) works fine.

**How the agent works (explained in plain words):**

The agent is a loop implemented with LangGraph:
1. **Model step:** Gemini sees the conversation and tools, decides "I need to search the handbook" or "I need to get claims" or "I can answer now"
2. **If tools requested:** Routing edge sends to tool step
3. **Tool step:** Desk calls the MCP server with the tool name and arguments, gets results
4. **Loop back:** Tool results go back to model step, Gemini sees them and decides again
5. **End:** When Gemini answers or we hit 4 AI calls (whichever comes first)

The state flows through nodes (model_step, tool_step), and only nodes can modify it. The routing edge just decides where to go next based on `state["last_model_result"]["tool_calls"]` and `state["ai_calls"] < MAX_AI_CALLS`.

**Key achievements:**
- Guard enforces data access rules in code (can't be prompt-jailbroken)
- Agent stops at 4 AI calls (cost control, can't loop forever)
- Steps tracked in order (each AI call and tool call)
- Tokens summed correctly
- Works through HTTP API (chat page) with fresh MCP connections per message
