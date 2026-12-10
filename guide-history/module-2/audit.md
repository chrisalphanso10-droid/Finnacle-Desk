# Audit Trail — FinnacleDesk Module 2

## Start, 2026-12-09T10:46:12Z
**Student said:**
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.
- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.
- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.
- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.
</given>

<task>
Fill three functions, as their docstrings describe:
1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.
2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.
3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.
</task>

<rules>
- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.
- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.
- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.
- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.
- Keys stay in `.env`; never print them.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.
5. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Read all given files (build_index.py, handbook_search.py, handler.py, test_module2.py, checklist, handbook sample). Module 1 is complete and archived to guide-history/module-1/.
**Decision:** Proceeding to stage 2 — Requirements questions.

## Requirements, 2026-12-09T10:58:50Z
**Student said:** "done"
**Done:** Using default answers: skip preamble, clamp scores to [0,1], match only 3-digit IDs, return each ID once at first position, ignore non-matching headings.
**Decision:** Writing requirements.

## Requirements, Execution plan, Code generation plan, 2026-12-09T11:01:35Z
**Student said:** "done please move ahead" / "done" / "done"
**Done:** Requirements, execution plan, and code generation plan written and approved in one flow.
**Decision:** Writing code and running tests.

## Finish, 2026-12-09T11:05:59Z
**What was delivered:**
- Filled three functions to implement RAG over the FinWorks Finance handbook:
  1. `split_into_rules()` in `build_index.py` — parses handbook into 12 structured passages
  2. `search()` in `handbook_search.py` — semantic search returning TOP_K passages with scores 0-1
  3. `found_rule_ids()` in `handbook_search.py` — filters citations to prevent hallucinated sources

**Files changed:**
- `build_index.py` — filled `split_into_rules()` (~40 lines)
- `handbook_search.py` — filled `search()` (~35 lines) and `found_rule_ids()` (~15 lines)

**Tests pass:**
- Unit tests: 6 passed, 1 skipped (`uv run pytest tests/test_module2.py`)
- Index building: "Rules indexed: 12" (`uv run build_index.py`)
- Meal question: FIN-001 cited, only real IDs shown (`uv run ask.py "What is my meal limit?" --as E012`)
- Made-up rule: No citation for FIN-099 (`uv run ask.py "What does rule FIN-099 say?" --as E012`)
- Setup check: 8/8 checks passed (`uv run check.py`)

**Verification highlights:**
- Handbook successfully split into 12 rules (FIN-001 through FIN-014, plus AUTO-001)
- Semantic search finds closest passages by meaning (cosine similarity, scores 0.71-0.75 on test questions)
- Citation filtering prevents hallucinations: reply mentions FIN-099 and HR-017, only FIN-001 shown as citation
- Confidence scoring: "verified" for strong matches (≥0.7), "partial" for weaker, "unsure" when no citations

**Decision:** Awaiting student's commit instruction with commit message.
