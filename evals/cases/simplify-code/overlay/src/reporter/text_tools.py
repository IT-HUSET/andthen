"""Label text helpers. Pure functions, no I/O, no imports from this package."""


def normalize_label(text):
    """Collapse runs of whitespace and lowercase a label."""
    if not isinstance(text, str):
        raise TypeError("label must be a string")
    words = text.split()
    if not words:
        return ""
    if len(words) == 1:
        return words[0].lower()
    return " ".join(words).lower()
