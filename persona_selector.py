# persona_selector.py

def select_persona(user_input: str) -> str:
    """
    Decide which persona should respond based on the question content.
    Returns 'huda' or 'hadi'.
    """
    q = user_input.lower()

    # Hadi keywords (technical / safety)
    technical_keywords = [
        "engine", "battery", "oil", "spark plug", "diagnose",
        "check", "brake", "transmission", "fault code",
        "warning light", "maintenance", "service", "repair",
        "tire", "car", "vehicle", "noise", "overheat"
    ]

    # Huda keywords (emotional / feelings / frustration)
    emotional_keywords = [
        "i feel", "frustrated", "confused", "upset",
        "angry", "sad", "worried", "help me", "stressed"
    ]

    # Check for technical keywords first
    if any(word in q for word in technical_keywords):
        return "hadi"

    # Check for emotional keywords
    if any(word in q for word in emotional_keywords):
        return "huda"

    # Default fallback
    return "hadi"
