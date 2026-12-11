# Requirements Verification Questions: Module 5

## Question 1: HMAC signature encoding
When making the HMAC-SHA256 signature in `sign()`, the payload is a string but `hmac.new()` needs bytes. Should we:

**A)** Encode the payload as UTF-8 bytes  
**B)** Encode as ASCII bytes (all our tokens are ASCII anyway)  
**C)** Let hmac.new() handle the conversion  
**D)** Other (please describe)

**Recommended: A** — The docstring says "payload (as UTF-8)", and UTF-8 is explicit and handles any string Python might give us. ASCII would work for our tokens but isn't what the docstring says.

[Answer]: A

---

## Question 2: Token validation order in check_token()
When checking a token, we need to validate the form, parse the parts, check the signature, and check the expiry. What order should we do these checks?

**A)** Form → signature → expiry (stop at first failure)  
**B)** Form → expiry → signature (check expiry before expensive crypto)  
**C)** Parse everything first, then validate signature and expiry together  
**D)** Other (please describe)

**Recommended: A** — Check the form first (cheap and catches most bad input), then the signature (prevents forgery), then expiry. If the signature is wrong, we don't care if it's expired; it's just "invalid".

[Answer]: A

---

## Question 3: Expired token return values
When a token is expired (but otherwise valid), `check_token()` should return `("expired", claim_id, decision)`. Should we return the actual claim_id and decision from the expired token, or empty strings?

**A)** Return the actual claim_id and decision (the token is structurally valid, just expired)  
**B)** Return empty strings like invalid tokens (consistent with "refused")  
**C)** Return claim_id but empty decision  
**D)** Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused` expects `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, so we return the parsed values even though the link is expired.

[Answer]: A

---

## Question 4: Claim ID validation pattern
The docstring says "claim IDs look like EXP-0035". Should we enforce this pattern strictly in `check_token()`, or just check that the token has the right structure (four dot-separated parts)?

**A)** Enforce EXP-\d+ pattern strictly (docstring says they "look like" this)  
**B)** Just check four parts exist, let the database reject bad claim IDs  
**C)** Check it starts with "EXP-" but don't enforce the number format  
**D)** Other (please describe)

**Recommended: A** — The docstring says claim IDs "look like EXP-0035", and TOKEN_PATTERN in approvals.py uses `(EXP-\d+)`. Strict validation means forged tokens with wrong IDs fail early.

[Answer]: A
---

## Question 5: Database UPDATE return value
When `record_decision()` runs the guarded UPDATE, should we check `cursor.rowcount` to see if a row was updated?

**A)** Yes, return True if rowcount == 1, False if rowcount == 0  
**B)** Check if rowcount >= 1 (in case somehow multiple rows match)  
**C)** Execute the UPDATE and return True always, let the caller check the status  
**D)** Other (please describe)

**Recommended: A** — The docstring says "The row count says whether it changed a row: 1 means this click was first; 0 means someone already decided". With a PRIMARY KEY on claim_id, only one row can match, so rowcount is exactly 0 or 1.

[Answer]: A

---

## Question 6: Handling malformed expiry timestamps
If the token's expiry part isn't valid digits (can't be parsed to int), should we:

**A)** Return "invalid" immediately (it's a form error)  
**B)** Try to parse it as int and catch ValueError  
**C)** Check with str.isdigit() before parsing  
**D)** Other (please describe)

**Recommended: C** — The docstring says "the expiry is digits", so we should check that the third part contains only digits. This is fast and clear. If it doesn't match, it's "invalid".

[Answer]: C

---

## Assumptions

1. **Signature digest mode**: We'll use `hmac.new(key, payload_bytes, hashlib.sha256).hexdigest()` to get lowercase hex (the docstring says "lower-case hexadecimal characters").

2. **Whitespace in tokens**: The given `approvals.py` calls `token.strip()` before passing to our functions, so we don't need to strip again in `links.py`.

3. **Decision values**: Only "approve" and "reject" are valid decisions. Any other value makes the token invalid.

4. **Expiry boundary**: The docstring says "now is at or after the expiry" means expired, so `now >= expires_at` triggers "expired".

5. **Database isolation**: `approvals.py` uses `BEGIN IMMEDIATE` and manages the transaction, so our `record_decision()` just runs the UPDATE without touching transaction control.

6. **New status values**: When `record_decision()` updates to `new_status`, the value will be "approved" or "rejected" (not "approve"/"reject"), because `approvals.py` translates through the DECISIONS dict before calling us.

---

**Instructions:** Fill in `[Answer]: A` (or B, C, D) for each question. If you choose "Other", describe your answer after the colon.
