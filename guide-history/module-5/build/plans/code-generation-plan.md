# Code Generation Plan: Module 5

## File: `links.py`

### Step 1: Add imports
- [x] Import `hmac` module
- [x] Import `hashlib` module
- [x] Import `re` module (for regex pattern matching)
- [x] Check that `sqlite3` is already imported (yes, at top of file)

### Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload to UTF-8 bytes: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC-SHA256: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `return h.hexdigest()`
- [x] Verify this returns lowercase hex (hexdigest() returns lowercase by default)

### Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Get signature: `signature = sign(payload, key)`
- [x] Return complete token: `return f"{payload}.{signature}"`

### Step 4: Implement check_token() — form validation
- [x] Remove the `raise NotImplementedError` line
- [x] Split token by dots: `parts = token.split('.')`
- [x] Check we have exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Check claim_id pattern with regex: `if not re.match(r'^EXP-\d+$', claim_id): return ("invalid", "", "")`
- [x] Check decision is valid: `if decision not in ('approve', 'reject'): return ("invalid", "", "")`
- [x] Check expiry is digits with correct length: `if not expiry_str.isdigit() or not (1 <= len(expiry_str) <= 12): return ("invalid", "", "")`
- [x] Check signature is 64 hex chars: `if not re.match(r'^[0-9a-f]{64}$', signature): return ("invalid", "", "")`

### Step 5: Implement check_token() — signature validation
- [x] Parse expiry to int: `expires_at = int(expiry_str)`
- [x] Rebuild payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Recompute signature: `expected_signature = sign(payload, key)`
- [x] Compare using constant-time function: `if not hmac.compare_digest(expected_signature, signature): return ("invalid", "", "")`
- [x] Comment: "Using compare_digest prevents timing attacks"

### Step 6: Implement check_token() — expiry validation
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] If all checks pass, return ok: `return ("ok", claim_id, decision)`

### Step 7: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count: `rowcount = cursor.rowcount`
- [x] Return True if first click: `return rowcount == 1`
- [x] Comment: "rowcount == 1 means this was the first click; 0 means already decided"

### Step 8: Verify no prints, logs, or commits of the key
- [x] Confirm no `print()` statements added
- [x] Confirm no `logging` calls added that would log the key
- [x] Confirm `record_decision()` does not call `conn.commit()`
- [x] Confirm no code reads or writes `data/approval.key` (that's approvals.py's job)
