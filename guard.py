"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Step 1: Staff ID pattern (E### case-insensitive)
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        return None
    
    # Step 3: Normalize to uppercase for comparison
    asker_upper = asker_id.upper()
    found_upper = [id.upper() for id in found_ids]
    
    # Step 4: Check if any found ID is not the asker's own
    for id in found_upper:
        if id != asker_upper:
            return {
                "title": "Cannot access other employees' data",
                "reason": "You can only view your own expense claims."
            }
    
    return None
