"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: letter E (uppercase or lowercase) followed by 3-4 digits
    pattern = r"\b[eE]\d{3,4}\b"
    found_ids = re.findall(pattern, text)
    
    # Compare each found ID case-insensitively to asker_id
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other employee's ID found
    return None
