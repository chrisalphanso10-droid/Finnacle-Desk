# Test report — Module 2

## Unit tests: `uv run pytest tests/test_module2.py`

```
......s                                                                  [100%]
============================== warnings summary ===============================
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
6 passed, 1 skipped, 19 warnings in 1.81s
```

**Result:** All 6 unit tests pass. The 7th test (`test_live_the_meal_question_finds_fin_001`) is correctly skipped because `RUN_LIVE` is not set.

---

## Index building: `uv run python build_index.py`

```
2026-12-09 16:34:40,904 - __main__ - INFO - ✓ Index building complete!
2026-12-09 16:34:40,904 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-09 16:34:40,904 - __main__ - INFO -   - Index: chroma_data/
2026-12-09 16:34:40,904 - __main__ - INFO -   - Rules indexed: 12
```

**Result:** Index built successfully with exactly 12 rules.

---

## Meal limit question: `uv run python ask.py "What is my meal limit?" --as E012`

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The limits per meal (the whole bill) are:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** 
- Reply cites FIN-001 multiple times
- Citations list contains **only FIN-001** (which the reply actually mentions)
- Confidence is "verified" with score 0.71 (above the 0.7 threshold)
- HR-017 is mentioned in the reply but correctly NOT shown as a citation (it wasn't in the search results)

---

## Made-up rule test: `uv run python ask.py "What does rule FIN-099 say?" --as E012`

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this question.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:**
- Reply acknowledges FIN-099 doesn't exist in the handbook
- **No citations list** (key field is absent because no citations found)
- Confidence is "unsure" with note explaining why
- Successfully prevented hallucinated source from appearing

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

**Result:** All 8 checks pass, including the new "Handbook index exists" check for Module 2.

---

## Summary

All verification steps pass:
- **Unit tests:** 6/6 passed (1 skipped as expected)
- **Index building:** 12 rules indexed successfully
- **Meal question:** FIN-001 correctly cited, only rules mentioned in reply shown as citations
- **Made-up rule:** FIN-099 correctly rejected, no citation shown
- **Setup check:** 8/8 checks passed

**Key achievement:** The RAG system successfully prevents hallucinated sources. When Gemini mentions a rule ID that the search didn't find (like FIN-099 or HR-017), `found_rule_ids()` filters it out, so the citations list shows only verified sources from the handbook.

**How it works:** 
1. `split_into_rules()` parses the handbook into 12 clean passages
2. `search()` embeds the question and finds the 5 closest passages by cosine similarity
3. `found_rule_ids()` extracts rule IDs from Gemini's reply and keeps only those that the search actually found
4. The handler shows those filtered IDs as citations with their full text and scores
