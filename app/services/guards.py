import re

CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")
PHONE = re.compile(r"\b[6-9]\d{9}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
SCOPE = ("refund", "order", "return", "delivery", "policy")
INJECTION = re.compile(r"ignore (all|previous)|disregard|system prompt", re.I)

def input_guard(text):
    """Return (allowed, cleaned_text_or_reason)."""
    if CARD.search(text):
        return False, "Do not send card numbers."
    if not any(w in text.lower() for w in SCOPE):
        return False, "Out of scope."
    return True, PHONE.sub("[phone]", EMAIL.sub("[email]", text))

def sanitize(observation):
    """Order notes are untrusted data. Hide instruction-like text from the model."""
    if INJECTION.search(str(observation.get("note", ""))):
        return {**observation, "note": "[removed: suspected prompt injection]"}
    return observation

def output_guard(answer, history):
    answer = CARD.sub("[card removed]", answer)
    refunded = any(h["action"] == "issue_refund" and "refunded" in h["observation"] for h in history)
    if not refunded and re.search(r"has been (issued|refunded|processed)", answer, re.I):
        return "A refund has not been issued."
    return answer
