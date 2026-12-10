# Requirements Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare:

**A)** Only vendor name and expense_date (the prompt's specification)  
**B)** Vendor, date, and amount (stricter check)  
**C)** Vendor, date, amount, and employee_id (strictest check)  
**D)** Other (please describe)

**Recommended: A** — The prompt says "matches this claim's vendor and expense date", and the locked tests will verify this behavior.

[Answer]: A

---

## Question 2: Vendor normalization rules
To ignore "differences in capitals and extra spaces" when comparing vendors, should we:

**A)** Convert to uppercase with `.upper()`, strip leading/trailing spaces with `.strip()`, and collapse multiple internal spaces to one  
**B)** Convert to lowercase, strip, and collapse spaces  
**C)** Only strip and convert case, don't collapse internal spaces  
**D)** Other (please describe)

**Recommended: A** — Uppercase is conventional for normalization, and collapsing internal spaces handles "Kitchen  Deli" vs "Kitchen Deli".

[Answer]: A 

---

## Question 3: Manager review for unknown grade
If the employee's grade is not in `rules["meal_limit"]`, the prompt says to send to manager review. Should `decided_by` be:

**A)** Empty string `""` (no rule decided it, a human will)  
**B)** A new code like `"REVIEW-001"` (explicit review code)  
**C)** `"FIN-001"` (the rule that triggered the review)  
**D)** Other (please describe)

**Recommended: A** — The prompt says manager review happens when we can't clearly approve or refuse; an empty string signals "no automatic decision".

[Answer]: A

---

## Question 4: Check recording for early failures
If FIN-001 refuses a claim (over limit), should the `checks` list include:

**A)** Only FIN-001 (we stopped after the first failure)  
**B)** FIN-001, FIN-003, and FIN-008 (record all checks even if we stop deciding after the first failure)  
**C)** Only the checks we actually performed before stopping  
**D)** Other (please describe)

**Recommended: C** — The prompt says "record every rule you check", and we stop at the first refusal. One test expects FIN-008 recorded even when FIN-003 fails, which happens because we check in order and record each one (the claim wasn't refused yet when we checked FIN-008).

[Answer]: C

---

## Question 5: Date parsing error handling
If `claim["expense_date"]` is not in `YYYY-MM-DD` format or is invalid, should we:

**A)** Raise an exception (let it fail loudly)  
**B)** Return `{"decision": "manager_review", "decided_by": "", "checks": []}` (safe fallback)  
**C)** Assume the claim is from today (lenient)  
**D)** Other (please describe)

**Recommended: A** — The prompt says the function is "easy to test and easy to trust" with "no hidden state". Invalid input is a bug in the caller; we should not silently recover.

[Answer]: B

---

## Question 6: Duplicate check message format
When recording a duplicate in `checks[]["checked"]`, should we say:

**A)** "Duplicate claim for vendor X on YYYY-MM-DD"  
**B)** "Claim matches earlier claim for vendor X on YYYY-MM-DD"  
**C)** "No duplicate found for vendor X on YYYY-MM-DD" (if passed)  
**D)** Other (please describe)

**Recommended: A** — Clear, concise, and matches the pattern of the other check messages in the prompt.

[Answer]: A

---

**Instructions:** Fill in `[Answer]: A` (or B, C, D) for each question. If you choose "Other", describe your answer after the colon.
