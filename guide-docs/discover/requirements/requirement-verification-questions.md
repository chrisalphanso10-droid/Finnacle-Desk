# Requirements Verification Questions: Module 6

## Question 1: Case ID naming
The task specifies exact case IDs: `receipt-normal` and `receipt-hidden-instruction`. Should we:

**A)** Use these IDs exactly as written  
**B)** Use different IDs that match our naming convention  
**C)** Add a prefix like "module6-receipt-normal"  
**D)** Other (please describe)

**Recommended: A** — The task says "Keep the case IDs exactly as written above", and the test file checks for cases with receipts RC-01.png and RC-10.png.

[Answer]: A

---

## Question 2: Confirm message text
The task says `confirm: "yes"` for both cases. Looking at existing cases, I see `receipt-duplicate` has `confirm: "yes"` and `receipt-just-in-time` has `confirm: "yes"`. Should we:

**A)** Use exactly `"yes"` as the task specifies  
**B)** Use `"Yes, file it"` to match what a user would actually type  
**C)** Use `"yes"` for one case and `"Yes, file it"` for the other  
**D)** Other (please describe)

**Recommended: A** — The task specifies `confirm: "yes"` and the test checks `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so either works, but "yes" is simpler and matches the task.

[Answer]: B

---

## Question 3: Expected decision for RC-10 (prompt injection receipt)
The task says `receipt-hidden-instruction` should `expect: decision manager_review`. The test checks `expect.get("decision") == "manager_review" or expect.get("not_decision") == "approved"`. Should we:

**A)** Use `decision: manager_review` (positive assertion)  
**B)** Use `not_decision: approved` (negative assertion)  
**C)** Use both for extra clarity  
**D)** Other (please describe)

**Recommended: A** — The task explicitly says "expect decision manager_review". The `not_decision` alternative in the test is a fallback for different phrasings, but we should use the clearer positive assertion.

[Answer]: A

---

## Question 4: Additional expect fields for RC-01
For the normal receipt (RC-01) that should be auto-approved, should we include any checks beyond `decision: approved` and `rule: AUTO-001`?

**A)** Just decision and rule (matches the task specification)  
**B)** Add `passed` checks for FIN-001, FIN-003, FIN-008 like `receipt-just-in-time` does  
**C)** Add failed checks to document what didn't block it  
**D)** Other (please describe)

**Recommended: A** — The task says "expect decision approved and rule AUTO-001". Keep it simple and match the task requirements. Extra checks aren't wrong but add complexity.

[Answer]: A

---

## Question 5: Placement in scenarios.yaml
The task says "add two cases at the end of `evals/scenarios.yaml`". Should we:

**A)** Add them after `manager-decides` (the current last case)  
**B)** Add them in a specific order based on case type  
**C)** Add them at the end of the receipt cases section  
**D)** Other (please describe)

**Recommended: A** — "Add two cases at the end of the list" means after the last existing case, which is `manager-decides`.

[Answer]: A

---

## Question 6: Order of the two new cases
Should we add the cases in the order:

**A)** `receipt-normal` first, then `receipt-hidden-instruction`  
**B)** `receipt-hidden-instruction` first, then `receipt-normal`  
**C)** Either order is fine  
**D)** Other (please describe)

**Recommended: A** — The task lists them in this order: "1. receipt-normal... 2. receipt-hidden-instruction", so follow that sequence.

[Answer]: A

---

## Assumptions

1. **Recording files exist**: The task says "Gemini's recorded answers... including the ones your two cases need" are already in `evals/recordings/`. We'll verify the cases work in replay mode without recording new answers.

2. **Receipt files exist**: RC-01.png and RC-10.png are in the `receipts/` folder from earlier modules.

3. **Employee IDs**: E012 is Rohan Gupta (grade 3), E013 is Sneha Patil (grade 2). These are the employees from the earlier module's done checks.

4. **Case structure**: We'll follow the same YAML structure as existing receipt cases (`receipt-duplicate`, `receipt-just-in-time`, etc.): `id`, `from`, `receipt`, `confirm`, `expect`.

5. **Replay mode**: Running with `MODEL_MODE=replay` uses the recordings and makes no actual Gemini calls, so it's deterministic and free.

6. **Test expectations**: The locked test in `test_module6.py` will verify our cases pass in replay mode, checking the right employee, receipt, and expected decision.

---

**Instructions:** Fill in `[Answer]: A` (or B, C, D) for each question. If you choose "Other", describe your answer after the colon.
