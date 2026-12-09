# Code generation plan — Module 2

## Function 1: `split_into_rules()` in `build_index.py`

- [x] **Step 1:** Use `RULE_ID_PATTERN.finditer(text)` to find all matches of `### **[A-Z]+-\d{3} Title**`. Store matches in a list.

- [x] **Step 2:** For each match, extract `rule_id` (group 1) and `title` (group 2).

- [x] **Step 3:** For each match, determine where the rule's text starts (end of the match) and ends (start of next match, or end of text if last rule).

- [x] **Step 4:** Slice the text for each rule, strip whitespace, build `full_content = f"{rule_id} {title}\n\n{text}"`.

- [x] **Step 5:** Append each rule dict to the results list and return it.

---

## Function 2: `search()` in `handbook_search.py`

- [x] **Step 6:** Call `embed_question(question)` to get the query vector.

- [x] **Step 7:** Call `open_collection()` to get the ChromaDB collection.

- [x] **Step 8:** Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`.

- [x] **Step 9:** Extract the results: `ids`, `metadatas`, `distances` from the query response (Chroma returns lists of lists, take index 0).

- [x] **Step 10:** For each result, calculate `score = max(0, min(1, 1 - distance))` and build a passage dict with metadata fields plus score.

- [x] **Step 11:** Return the passages list (already sorted by Chroma, best first).

---

## Function 3: `found_rule_ids()` in `handbook_search.py`

- [x] **Step 12:** Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply.

- [x] **Step 13:** Build a set of rule IDs from the passages: `{p["rule_id"] for p in passages}`.

- [x] **Step 14:** Filter the reply IDs to keep only those in the passages set, preserving order and removing duplicates (use a seen set or dict.fromkeys() trick).

- [x] **Step 15:** Return the filtered list.

---

## Why this design

**Parsing with regex finditer:** `finditer()` gives us both the matched text and its position in the string, so we can slice the text between consecutive headings cleanly. This avoids complex string splitting logic.

**Slicing between matches:** For each rule, its text runs from `match.end()` (end of its heading) to `next_match.start()` (start of next heading). For the last rule, it runs to the end of the text. This ensures no rule swallows another's content.

**Score clamping:** While cosine distance should be in [0, 2], floating-point precision can produce values slightly outside this range. Clamping to [0, 1] after `1 - distance` ensures scores stay in the documented range.

**Order preservation in `found_rule_ids()`:** The reply mentions IDs in a specific order (e.g., "Per FIN-003 and FIN-001..."), and we want citations in that order. Using `dict.fromkeys()` preserves first-occurrence order while removing duplicates.

**Filtering against passages:** Building a set from passages makes the lookup O(1) per ID, so the filtering is fast even if the reply mentions many IDs.
