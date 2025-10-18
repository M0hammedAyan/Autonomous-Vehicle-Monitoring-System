# persona_selector.py

def select_persona(question: str) -> str:
    """
    Decide which persona should respond based on the question content.
    Returns 'huda' or 'hadi'.
    """
    q = question.lower()

    # Hadi keywords (technical / safety)
    technical_keywords = [
        "engine", "battery", "oil", "spark plug", "diagnose",
        "check", "brake", "transmission", "fault code",
        "warning light", "maintenance", "service", "repair"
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


def select_persona(user_input):
    """
    Simple keyword-based persona selection:
    - Hadi for technical/car questions
    - Huda for emotional/other questions
    """
    car_keywords = ["engine", "brake", "oil", "battery", "tire", "car", "vehicle", "noise", "overheat", "diagnose"]
    if any(word in user_input.lower() for word in car_keywords):
        return "hadi"
    return "huda"
