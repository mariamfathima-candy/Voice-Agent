import re

def detect_language(text: str) -> str:
    text = text.lower()

    # ---------- Strong keyword signals ----------
    HINDI_WORDS = ["kal", "nahi", "haan", "karunga", "paise"]
    KANNADA_WORDS = ["naale", "illa", "madtini"]
    
    hindi_score = sum(1 for w in HINDI_WORDS if w in text)
    kannada_score = sum(1 for w in KANNADA_WORDS if w in text)

    if hindi_score > kannada_score and hindi_score > 0:
        return "hi"

    if kannada_score > 0:
        return "kn"

    # ---------- Script detection ----------
    if re.search(r'[\u0900-\u097F]', text):
        return "hi"

    if re.search(r'[\u0C80-\u0CFF]', text):
        return "kn"

    # ---------- Default ----------
    return "en"