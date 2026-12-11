# Requirements: Module 5 — signed links and "first click wins"

## Goal
Implement four functions in `links.py` to enforce two security guarantees: approval links cannot be forged or altered (using HMAC-SHA256 signatures), and only the first decision counts when the manager clicks a link (using an atomic database UPDATE). This keeps the manager in control: they decide, once, with a link only the desk could have made.

## Why this matters

In Module 4, the AI-based system marks some claims as "needs human review." In this module, the human makes the final decision. Two things could go wrong if we're not careful:

1. **Forgery**: Someone could try to approve their own claim by guessing what an approval link looks like and sending it to the desk.
2. **Race conditions**: The manager might accidentally click Approve twice, or click Approve and then Reject, and we need to make sure only the first click counts.

We solve both in code, not by trusting the AI or the web browser.

## Functional requirements

**FR-1: Create HMAC-SHA256 signatures**  
`sign(payload, key)` creates a signature by computing HMAC-SHA256 of the payload (encoded as UTF-8 bytes) using the secret key, and returns it as 64 lowercase hexadecimal characters. This signature proves the desk made the token, because only the desk knows the secret key stored in `data/approval.key`.

**FR-2: Make signed tokens**  
`make_token(claim_id, decision, expires_at, key)` builds a token in the exact format: `claim_id.decision.expires_at.signature`, where the signature is created by calling `sign()` on the first three parts joined with dots. For example: `EXP-0035.approve.1795755245.c4cc704061...`.

**FR-3: Validate token form and signature**  
`check_token(token, key, now)` validates a token in three steps:
1. **Form check**: The token must have exactly four dot-separated parts. The claim_id must match the pattern `EXP-\d+` (like EXP-0035). The decision must be exactly "approve" or "reject". The expiry must be all digits (1-12 digits long). The signature must be exactly 64 hexadecimal characters. If any part is wrong, return `("invalid", "", "")`.
2. **Signature check**: Recompute the signature over the first three parts and compare it to the token's signature using `hmac.compare_digest()` (not `==`). If they don't match, return `("invalid", "", "")`. Using `compare_digest()` is a security requirement: it takes the same amount of time whether the signatures match or not, so an attacker can't use timing to figure out the secret key bit by bit.
3. **Expiry check**: If `now >= expires_at`, return `("expired", claim_id, decision)`. If all checks pass, return `("ok", claim_id, decision)`.

**FR-4: Record decision atomically (first click wins)**  
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` (either "approved" or "rejected") and sets `decided_by` to "manager", but only if the claim's current status is still "manager_review". It runs one SQL UPDATE with a WHERE clause: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The row count tells us if the UPDATE changed anything: 1 means this was the first click (we updated the row), 0 means someone already decided (the status is no longer "manager_review", so the WHERE didn't match). Return True if rowcount == 1, False if rowcount == 0. The function does not commit; the caller (`approvals.py`) manages the transaction.

## Why atomic UPDATE matters

If we read the status first and then write, two clicks at the same moment could both see "manager_review" and both write a decision. The second click would overwrite the first. By putting the status check in the WHERE clause, the database ensures only one UPDATE succeeds, even if two transactions run at exactly the same time. The one that commits first wins; the other sees rowcount = 0 and knows it lost.

## Guardrails

**G-1: Signatures prevent forgery**  
A token with any character changed (in the claim_id, decision, expiry, or signature) must be rejected as "invalid". Only tokens signed with the desk's secret key pass the signature check. An attacker cannot create valid tokens without the key, and cannot alter valid tokens without breaking the signature.

**G-2: Timing-safe signature comparison**  
Signatures must be compared with `hmac.compare_digest()`, never with `==` or string comparison. Normal comparison stops at the first differing character, so it takes less time for wrong signatures that match more of the prefix. An attacker who can measure response times could use this to guess the signature byte by byte. `compare_digest()` always takes the same time, defeating this attack.

**G-3: Only the first decision is recorded**  
Once a claim's status changes from "manager_review" to "approved" or "rejected", no further clicks can change it. The WHERE clause in the UPDATE ensures this: if the status is not "manager_review", the UPDATE matches zero rows and returns False. The caller sees this and knows the decision was already recorded.

**G-4: Valid decisions only**  
Only "approve" and "reject" are valid decision values in a token. Any other value makes the token invalid. This prevents tokens like "EXP-0035.backdoor.1234567890.signature" from being accepted.

**G-5: Strict claim ID pattern**  
Claim IDs must match `EXP-\d+` (EXP- followed by one or more digits). Tokens with wrong claim ID formats (like "claim123" or "EXP-" or "EXP-X") are rejected as invalid. This catches forged tokens early.

**G-6: No transaction control in record_decision**  
The function runs UPDATE but does not call `BEGIN`, `COMMIT` or `ROLLBACK`. The caller owns the transaction, so it can roll back if needed or combine this UPDATE with other operations (like updating `approval_requests`). If we committed inside the function, the caller couldn't group operations into one atomic transaction.

## How requirements will be tested

- **FR-1**: `test_the_signature_is_hmac_sha256_in_hex` checks that `sign("EXP-0035.approve.1800172800", KEY)` returns the expected 64-character hex string, that different payloads and keys produce different signatures, and that all characters are hex digits.
- **FR-2, FR-3**: `test_a_good_link_works` makes a token and checks it passes validation. `test_a_changed_letter_is_refused` changes one character in various parts and verifies all are rejected. `test_a_link_signed_with_another_key_is_refused` checks wrong key fails. `test_a_badly_formed_token_is_refused` tries malformed inputs.
- **FR-3 expiry**: `test_an_expired_link_is_refused` checks that tokens with `expires_at <= now` return "expired" with the parsed claim_id and decision.
- **FR-4**: `test_the_first_click_records_the_decision` calls `record_decision()` and checks the status changed to "approved" and decided_by is "manager". `test_a_second_click_changes_nothing` calls it twice and checks the second returns False and the status stays at the first decision. `test_a_claim_that_is_not_waiting_is_never_changed` checks that claims with status != "manager_review" are never updated.

Manual tests:
- `uv run approvals.py list` shows waiting claims with Approve and Reject links
- `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" the first time and "Decision already recorded" the second time

## Security properties summary

| Property | How enforced |
|----------|--------------|
| Links cannot be forged | HMAC-SHA256 signature requires the secret key |
| Links cannot be altered | Any change breaks the signature |
| Timing attacks prevented | `hmac.compare_digest()` runs in constant time |
| First decision wins | Atomic UPDATE with WHERE status = 'manager_review' |
| Race conditions prevented | Database transaction isolation + rowcount check |
| Human stays in control | Manager clicks link; code enforces it's valid and counts once |
