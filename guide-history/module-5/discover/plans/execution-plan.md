# Execution Plan: Module 5

## Files to change

**1. `links.py`** — Implement the four functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

## What will be built

**Step 1: Implement sign() — the HMAC-SHA256 signature**  
Take a string payload and a bytes key, create an HMAC-SHA256 signature, and return it as 64 lowercase hex characters. This uses Python's `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`. The signature proves the desk made the token, because only the desk has the secret key.

**Step 2: Implement make_token() — assemble the signed token**  
Take claim_id, decision, expires_at (int), and key. Join the first three with dots to make the payload. Call `sign(payload, key)` to get the signature. Return `f"{claim_id}.{decision}.{expires_at}.{signature}"`. This creates tokens like `EXP-0035.approve.1795755245.c4cc704061...`.

**Step 3: Implement check_token() — validate form, signature, and expiry**  
This is the security checkpoint. It has three parts:

**3a. Form validation**  
Split the token by dots. Check we have exactly 4 parts. Parse them as claim_id, decision, expiry_str, signature. Check:
- claim_id matches pattern `EXP-\d+` (using regex `^EXP-\d+$`)
- decision is exactly "approve" or "reject"
- expiry_str is all digits and 1-12 characters long
- signature is exactly 64 hex characters (using regex `^[0-9a-f]{64}$`)

If any check fails, return `("invalid", "", "")`.

**3b. Signature validation**  
Recompute the signature by calling `sign(f"{claim_id}.{decision}.{expiry_str}", key)`. Compare the recomputed signature to the token's signature using `hmac.compare_digest(recomputed, signature)`. This constant-time comparison prevents timing attacks: even if an attacker tries millions of forged tokens, they can't use response time to guess the signature.

If signatures don't match, return `("invalid", "", "")`.

**3c. Expiry check**  
Parse expiry_str to int. If `now >= expires_at`, the link is expired. Return `("expired", claim_id, decision)` with the parsed values (the token is structurally valid, just too old).

If all checks pass, return `("ok", claim_id, decision)`.

**Step 4: Implement record_decision() — atomic first-click-wins UPDATE**  
Run one SQL UPDATE with a WHERE clause that checks the status: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Use `cursor.rowcount` to check if a row was updated: 1 means this was the first click (we changed the status), 0 means someone already decided (the status was no longer "manager_review", so the WHERE didn't match any rows).

Return `True` if `rowcount == 1`, `False` if `rowcount == 0`.

Do not call `commit()`. The caller (`approvals.py`) manages the transaction, so it can combine this UPDATE with updating the `approval_requests` table, all in one atomic transaction.

## Why each step matters

- **sign()**: The signature is the cryptographic proof that the desk made this token. Without the secret key, an attacker cannot create valid signatures.
- **make_token()**: Assembles the four parts in the exact format the system expects. The signature covers the first three parts, so changing any of them breaks the signature.
- **check_token()**: The gatekeeper. Form checks catch malformed tokens quickly. Signature checks prevent forgery. Expiry checks prevent old links from working forever. Using `compare_digest()` prevents timing-based attacks.
- **record_decision()**: The WHERE clause ensures only one decision sticks, even if two requests arrive at the same millisecond. The database handles the race condition for us; we just check the rowcount.

## Tests to run

1. `pytest tests/test_module5.py -v` — All 10 locked tests must pass
2. `pytest -v` — Full suite (Modules 1-5) must pass
3. `uv run approvals.py list` — Must show at least one waiting claim with Approve and Reject links (RC-10 as E013, filed in Module 4)
4. `uv run approvals.py decide "<approve link>"` — First time prints "Decision recorded: approved", second time prints "Decision already recorded"
5. `uv run check.py` — All 8 checks must pass

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and working)
- No changes to the database schema (the `claims` table already has `status` and `decided_by` columns)
- No new files (we fill in the four functions in the existing `links.py`)
- The secret key stays in `data/approval.key` and is never printed, logged, or committed to git (`.gitignore` already covers it)
