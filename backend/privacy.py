# ------------------ Privacy Engine ------------------

import hashlib
import re

# ------------------ Regex Patterns ------------------

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(r"\b\d{10}\b")
CARD_REGEX = re.compile(r"\b\d{12,16}\b")

# ------------------ Hashing ------------------

def sha256_hash(text: str) -> str:
    """
    Generates SHA256 secure fingerprint
    """
    if not isinstance(text, str):
        text = str(text)

    return hashlib.sha256(text.encode("utf-8")).hexdigest()

# ------------------ Masking ------------------

def mask_text(text: str) -> str:
    """
    Masks detected PII patterns safely
    """
    if not isinstance(text, str):
        text = str(text)

    text = EMAIL_REGEX.sub("[EMAIL_PROTECTED]", text)
    text = PHONE_REGEX.sub("[PHONE_PROTECTED]", text)
    text = CARD_REGEX.sub("[CARD_PROTECTED]", text)

    return text

# ------------------ Anonymization Pipeline ------------------

def anonymize(text: str) -> str:
    """
    Privacy Pipeline:
    1. Mask sensitive patterns
    2. Generate secure SHA256 hash
    3. Return hashed fingerprint
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    masked_text = mask_text(text)
    hashed = sha256_hash(masked_text)

    return hashed

# ------------------ Privacy Explainability ------------------

def privacy_report(text: str):
    """
    Returns structured privacy detection report
    """
    if not isinstance(text, str):
        text = str(text)

    report = {
        "email_found": bool(EMAIL_REGEX.search(text)),
        "phone_found": bool(PHONE_REGEX.search(text)),
        "card_found": bool(CARD_REGEX.search(text)),
        "hash_fingerprint": sha256_hash(text)
    }

    return report