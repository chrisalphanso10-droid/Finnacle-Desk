# Execution plan — Module 2

## Files to change

### 1. `build_index.py`
**What:** Fill the body of `split_into_rules(text)`.

**Why:** This is the parsing step that turns the handbook markdown into structured passages. Everything downstream (embedding, indexing, searching) depends on clean, well-structured rule data.

**How:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all headings that match `### **[A-Z]+-\d{3} Title**`
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, slice text from the end of its heading to the start of the next heading (or end of document)
- Strip whitespace and build the dict with rule_id, title, text, and full_content
- Return the list in handbook order

**Lines changed:** Line 68 (the `raise NotImplementedError`) becomes ~15 lines.

---

### 2. `handbook_search.py`
**What:** Fill the bodies of `search(question)` and `found_rule_ids(reply, passages)`.

**Why:** These are the core RAG operations: semantic search to find relevant passages, and citation filtering to prevent hallucinated sources.

**How for `search()`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results, calculate scores as `max(0, min(1, 1 - distance))`, build passage dicts
- Return sorted by score descending

**How for `found_rule_ids()`:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- Build a set of IDs from the passages
- Filter reply IDs to only those in the set, preserving order and removing duplicates
- Return the filtered list

**Lines changed:** 
- Line 72 (`raise NotImplementedError` in `search()`) becomes ~12 lines
- Line 82 (`raise NotImplementedError` in `found_rule_ids()`) becomes ~8 lines

---

## Tests to write

**None.** The locked tests in `tests/test_module2.py` cover all requirements:
- `test_the_handbook_splits_into_its_12_rules` — 12 rules, valid IDs
- `test_each_rule_has_its_id_title_and_text` — correct structure, text stops at next heading
- `test_the_closest_rule_comes_first` — search returns best match first
- `test_passages_are_best_first_with_all_their_fields` — sorted, all fields, scores in [0,1]
- `test_only_rule_ids_the_search_found_are_kept` — filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` — integration with handler
- `test_live_the_meal_question_finds_fin_001` — real index and embedding (skipped unless RUN_LIVE=1)

---

## Verification steps

After writing the code:

1. **Run unit tests:** `uv run pytest tests/test_module2.py` — expect 6 passed, 1 skipped
2. **Build the index:** `uv run build_index.py` — expect "Rules indexed: 12"
3. **Test meal question:** `uv run ask.py "What is my meal limit?" --as E012` — expect FIN-001 cited
4. **Test made-up rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012` — expect no citation for FIN-099
5. **Full check:** `uv run check.py` — expect all PASS

---

## What I will NOT do

- Change `download_handbook()`, `clean_markdown()`, `embed_passages()`, or `build_index()` in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Modify `handler.py`, `main.py`, `ui/`, or the locked test file
- Change the chromadb version from 1.5.9
- Add extra test files (the locked tests are sufficient)
- Build UI changes or add features beyond the three functions

---

## Summary

Two files change, three functions filled (~35 lines total). The code is straightforward string parsing, vector search, and list filtering. I'll verify by running the unit tests, building the index (should show 12 rules), and testing with real questions through `ask.py` and `check.py`.
