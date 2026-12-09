# Requirements questions — Module 2

## Assumptions I am making (no answer needed)

1. **The handbook has exactly 12 rules** as shown in the test (`test_the_handbook_splits_into_its_12_rules`), all matching the pattern `[A-Z]+-\d{3}` (like FIN-001, AUTO-001).

2. **`split_into_rules()` returns rules in handbook order**, not sorted alphabetically. The order matters for reproducible results.

3. **The `RULE_ID_PATTERN` is already given** in `build_index.py`: `re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`. I will use `finditer()` to find all matches, then slice the text between consecutive matches.

4. **A rule's text includes everything from after its heading to before the next heading's start** — including blank lines, list markers, and nested content, all with leading/trailing whitespace trimmed.

5. **`full_content` is exactly `f"{rule_id} {title}\n\n{text}"`** — this is what gets embedded, so the vector search can match on the ID, title, or body.

6. **`search()` returns at most TOP_K passages** (currently 5), sorted best-first by score (highest score first).

7. **Score calculation:** Chroma's `query()` returns `distances` (cosine distance, 0 = identical, 2 = opposite). Score is `1 - distance`, clamped to [0, 1] using `max(0, min(1, 1 - distance))`.

8. **`found_rule_ids()` preserves the order IDs appear in the reply**, not the passages. For example, if the reply says "Per FIN-003 and FIN-001", and both were found, return `["FIN-003", "FIN-001"]`.

9. **IDs are case-sensitive**: `FIN-001` ≠ `fin-001`. The handbook uses uppercase, and the regex `\b[A-Z]+-\d{3}\b` only matches uppercase.

10. **Multiple mentions of the same ID in the reply count once**, at the first position it appears.

---

## Questions

### Q1 — What if the handbook text doesn't start with a rule heading?

The handbook has a title and preamble before the first `### **FIN-001...**` heading. Should `split_into_rules()`:

- **A** *(recommended)* Skip everything before the first rule heading (the preamble is not a rule).
- **B** Treat the preamble as rule 0 with rule_id `"PREAMBLE"`.
- **C** Raise an error if content precedes the first heading.
- **D** Other (please describe).

**Why I recommend A:** The test `test_the_handbook_splits_into_its_12_rules` expects exactly 12 rules, all matching `[A-Z]+-\d{3}`. Preamble isn't a rule, so we skip it.

[Answer]:A,"Skip everything before the first rule heading (the preamble is not a rule)."

---

### Q2 — What if Chroma returns a negative distance?

Cosine distance should be in [0, 2], but bugs or floating-point errors could produce negative values. Should `search()`:

- **A** *(recommended)* Clamp the score to [0, 1]: `max(0, min(1, 1 - distance))`.
- **B** Raise an error if distance is negative or > 2.
- **C** Return the raw `1 - distance` without clamping.
- **D** Other (please describe).

**Why I recommend A:** The docstring says "score from 0 to 1", so clamping is safer than crashing. Negative distance is rare but possible due to floating-point precision.

[Answer]:A,"Clamp the score to [0, 1]: `max(0, min(1, 1 - distance))`."

---

### Q3 — What if `found_rule_ids()` sees a partial match like "FIN-01" or "FIN-0001"?

The rule ID regex is `\b[A-Z]+-\d{3}\b` (exactly 3 digits). Should the function:

- **A** *(recommended)* Match only IDs with exactly 3 digits (the regex already does this via `\d{3}`).
- **B** Also match 1-, 2-, or 4-digit IDs like `FIN-1` or `FIN-0001`.
- **C** Other (please describe).

**Why I recommend A:** The handbook uses 3-digit IDs (FIN-001), and the given regex `RULE_ID` in `handbook_search.py` is `\b[A-Z]+-\d{3}\b`. The word boundary `\b` ensures we don't match `FIN-0001`.

[Answer]:A,"Match only IDs with exactly 3 digits (the regex already does this via `\d{3}`)."

---

### Q4 — What if the reply mentions a rule ID multiple times?

For example: "Per FIN-001, meals are limited. See FIN-001 again." Should `found_rule_ids()`:

- **A** *(recommended)* Return each ID once, at the position it first appears: `["FIN-001"]`.
- **B** Return each mention: `["FIN-001", "FIN-001"]`.
- **C** Other (please describe).

**Why I recommend A:** The test shows the citations list has unique entries, and logically a source should appear once in a reference list.

[Answer]:A,"Return each ID once, at the position it first appears: `["FIN-001"]`"

---

### Q5 — What if `split_into_rules()` sees a heading that doesn't match the pattern?

For example, `### Some Other Heading` without a rule ID. Should the function:

- **A** *(recommended)* Ignore it (only headings matching `RULE_ID_PATTERN` start a new rule).
- **B** Treat it as the start of a new rule with a placeholder ID.
- **C** Raise an error.
- **D** Other (please describe).

**Why I recommend A:** The pattern explicitly looks for `### **[A-Z]+-\d{3} Title**`. Non-matching headings are part of the previous rule's text (or preamble).

[Answer]:A,"Ignore it (only headings matching `RULE_ID_PATTERN` start a new rule)."

6. In what order should the passages come back?
[Answer]: "Best first, in the order Chroma returns them."

7. What if the reply names the same rule ID twice?
 [Answer]: "Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call."