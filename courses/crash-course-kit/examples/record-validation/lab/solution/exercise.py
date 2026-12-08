"""Reference behavior for the small CC-02 validation example."""


def classify(record):
    """Accept objects with nonempty string text and explain every rejection."""
    if not isinstance(record, dict):
        return "quarantined", "Record must be an object."
    text = record.get("text")
    if not isinstance(text, str):
        return "quarantined", "Text must be a string."
    if not text.strip():
        return "quarantined", "Text must contain a non-whitespace character."
    return "accepted", None
