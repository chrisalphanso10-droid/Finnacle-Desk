# Requirements — Module 2

## Goal
Build retrieval-augmented generation (RAG) over the FinWorks Finance handbook so FinnacleDesk answers questions from company policy instead of Gemini's memory. The desk must cite only real sources — a rule ID that Gemini invents (like FIN-099) never appears as a citation.

## Functional requirements

### FR1: Split the handbook into one passage per rule
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of dictionaries, one per rule, in handbook order. Each dict has:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule's title (e.g., "Meals")
- `text`: the rule's body text (from after the heading to before the next heading, whitespace trimmed)
- `full_content`: `f"{rule_id} {title}\n\n{text}"` — the complete text that gets embedded

The function uses the given `RULE_ID_PATTERN` to find headings matching `### **[A-Z]+-\d{3} Title**`. Content before the first rule heading (preamble) is skipped. The handbook has exactly 12 rules.

**Tested by:** `test_the_handbook_splits_into_its_12_rules` (12 rules found, all with valid IDs), `test_each_rule_has_its_id_title_and_text` (FIN-001 has correct title and text, text stops at next heading).

### FR2: Search the handbook by meaning
`search(question)` in `handbook_search.py` embeds the question using `embed_question()`, queries the ChromaDB collection using `open_collection()`, and returns the TOP_K (5) closest passages, sorted best-first. Each passage is a dict with:
- `rule_id`, `title`, `text`, `source`: from the passage's metadata
- `score`: how close the passage is to the question, from 0 (unrelated) to 1 (identical meaning)

The score is calculated as `1 - cosine_distance` from Chroma's query results, clamped to [0, 1].

**Tested by:** `test_the_closest_rule_comes_first` (closest passage has highest score), `test_passages_are_best_first_with_all_their_fields` (sorted descending, scores in [0,1], all fields present, at most TOP_K results).

### FR3: Show only rule IDs that the search found
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs the reply mentions (using the `RULE_ID` regex `\b[A-Z]+-\d{3}\b`), filters to only those IDs that appear in the passages, and returns them in the order the reply first mentions them (duplicates removed). This is plain Python — no AI call.

**Tested by:** `test_only_rule_ids_the_search_found_are_kept` (FIN-099 mentioned but not found → not returned), `test_a_made_up_rule_is_never_shown_as_a_source` (integration test with handler: reply mentions FIN-099, only FIN-001 shown as citation).

## Guardrails

### GR1: No hallucinated sources
The desk shows as citations only rule IDs that the search actually found. If Gemini invents a rule ID (like FIN-099) that wasn't in the search results, `found_rule_ids()` filters it out, so it never appears in the response's `citations` list.

**How it's enforced:** `found_rule_ids()` builds a set of IDs from the passages, then keeps only reply IDs in that set.

**Tested by:** `test_a_made_up_rule_is_never_shown_as_a_source` — the reply mentions FIN-099, but only FIN-001 (which the search found) appears in citations.

### GR2: Don't modify the given code
The download logic, the embedding logic, `embed_passages()` and `build_index()` in `build_index.py` remain unchanged. The helpers `open_collection()` and `embed_question()` in `handbook_search.py` remain unchanged. `handler.py`, `main.py`, `ui/`, and the locked test file `tests/test_module2.py` are not modified. The `chromadb` version stays at 1.5.9.

**How it's enforced:** Only the three function bodies (`split_into_rules`, `search`, `found_rule_ids`) are filled.

**Tested by:** All tests pass with the given infrastructure unchanged.

### GR3: Keys stay in .env
API keys are read from the environment, never printed or written to files.

**How it's enforced:** No code changes touch key handling.

**Tested by:** Key check at Finish finds no keys in staged files.

## How each requirement will be tested

| Requirement | Test method | Pass criterion |
|-------------|-------------|----------------|
| FR1 — Split into rules | Unit tests with saved handbook | 12 rules returned, each with correct ID/title/text, text stops at next heading |
| FR2 — Search by meaning | Unit tests with fake embedder and throwaway index | Closest passage first, scores descending and in [0,1], all fields present |
| FR3 — Filter to found IDs | Unit tests and integration test with handler | Made-up IDs filtered out, only search results shown as citations |
| GR1 — No hallucinated sources | Integration test | Reply mentions FIN-099, citations list only FIN-001 |
| GR2 — Only function bodies change | Tests pass with given code | All 6 unit tests pass, 1 live test skipped |
| GR3 — Keys stay in .env | Key check on staged files | Grep finds no keys in staged files |

## Verification steps (success criteria)

1. `uv run pytest tests/test_module2.py` — 6 passed, 1 skipped
2. `uv run build_index.py` — ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001, citations list only rules the reply names
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — no citation for FIN-099
5. `uv run check.py` — all checks PASS

---

## Summary
This module delivers three functions that implement RAG: parsing the handbook into embeddable chunks, searching by semantic similarity, and filtering citations to prevent hallucinations. The key insight for a finance team: the desk can cite its sources, and those sources are verified — if Gemini invents a rule number, it won't appear in the citations list.
