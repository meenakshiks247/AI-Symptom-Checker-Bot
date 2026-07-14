"""
Extracts known symptom keywords/phrases from the conversation history
by matching against the symptom vocabulary built in symptom_dictionary.py.
"""

from services.symptom_dictionary import SYMPTOM_SET


def extract_symptoms(history):
    """
    Scan all user messages in the conversation history and return the
    list of known symptoms mentioned (deduplicated, in first-seen order).

    Args:
        history: list of {"role": ..., "content": ...} message dicts,
                 as produced by session_manager.get_history().

    Returns:
        list[str] of matched symptom phrases.
    """

    # Combine all user messages into one lowercase blob of text.
    user_text = " ".join(
        (msg.get("content") or "")
        for msg in history
        if msg.get("role") == "user"
    ).lower()

    found = []

    for symptom in SYMPTOM_SET:
        if symptom and symptom in user_text and symptom not in found:
            found.append(symptom)

    return found