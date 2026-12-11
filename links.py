"""Module 5: signed Approve and Reject links, and "first click wins". Plain Python, no web code.

approvals.py (given) holds the secret key, stores each link's expiry and shows the pages;
it calls these four functions.

A token looks like:  EXP-0035.approve.1795755245.<signature>
  claim ID . decision (approve or reject) . expiry (seconds since 1970, UTC) . signature
The signature is HMAC-SHA256, written as 64 hexadecimal characters, made with the secret key
over the first three parts joined by dots ("EXP-0035.approve.1795755245").
"""

import hashlib
import hmac
import re
import sqlite3


def sign(payload: str, key: bytes) -> str:
    """The HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters."""
    payload_bytes = payload.encode('utf-8')
    h = hmac.new(key, payload_bytes, hashlib.sha256)
    return h.hexdigest()


def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:
    """claim_id.decision.expires_at.signature, where the signature is sign() of the first three parts."""
    payload = f"{claim_id}.{decision}.{expires_at}"
    signature = sign(payload, key)
    return f"{payload}.{signature}"


def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
    """Check a token. Return (outcome, claim_id, decision).

    outcome is "invalid" (wrong form: claim IDs look like EXP-0035, the decision is approve or
    reject, the expiry is digits, the signature is 64 hex characters; or a signature that doesn't
    match), "expired" (now is at or after the expiry), or "ok". For "invalid", return "" for
    claim_id and decision. Compare signatures with hmac.compare_digest, never with ==, so the
    time taken doesn't reveal how many characters matched.
    """
    # Form validation: split and check parts count
    parts = token.split('.')
    if len(parts) != 4:
        return ("invalid", "", "")
    
    claim_id, decision, expiry_str, signature = parts
    
    # Check claim_id pattern (EXP-\d+)
    if not re.match(r'^EXP-\d+$', claim_id):
        return ("invalid", "", "")
    
    # Check decision is valid
    if decision not in ('approve', 'reject'):
        return ("invalid", "", "")
    
    # Check expiry is digits with correct length
    if not expiry_str.isdigit() or not (1 <= len(expiry_str) <= 12):
        return ("invalid", "", "")
    
    # Check signature is 64 hex chars
    if not re.match(r'^[0-9a-f]{64}$', signature):
        return ("invalid", "", "")
    
    # Signature validation: recompute and compare using constant-time function
    expires_at = int(expiry_str)
    payload = f"{claim_id}.{decision}.{expiry_str}"
    expected_signature = sign(payload, key)
    
    # Using compare_digest prevents timing attacks
    if not hmac.compare_digest(expected_signature, signature):
        return ("invalid", "", "")
    
    # Expiry check
    if now >= expires_at:
        return ("expired", claim_id, decision)
    
    # All checks passed
    return ("ok", claim_id, decision)


def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
    """Record the manager's decision only if the claim is still waiting. Return True if this click was first.

    Use one guarded UPDATE: set status to new_status and decided_by to 'manager' WHERE the claim_id
    matches AND status is still 'manager_review'. The row count says whether it changed a row:
    1 means this click was first; 0 means someone already decided, and nothing changes.
    Don't commit: approvals.py runs this inside its own transaction.
    """
    cursor = conn.execute(
        "UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'",
        (new_status, claim_id)
    )
    rowcount = cursor.rowcount
    # rowcount == 1 means this was the first click; 0 means already decided
    return rowcount == 1
