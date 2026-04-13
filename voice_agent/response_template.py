RESPONSES = {
    "ta": "வணக்கம்! நான் உங்களிடம் பேச மகிழ்ச்சியாக இருக்கிறேன்.",
    "hi": "नमस्ते! आपसे बात करके मुझे खुशी हुई।",
    "ml": "നമസ്കാരം! നിങ്ങളുമായി സംസാരിക്കാൻ സന്തോഷമാണ്.",
    "te": "నమస్కారం! మీతో మాట్లాడటం ఆనందంగా ఉంది.",
    "kn": "ನಮಸ್ಕಾರ! ನಿಮ್ಮೊಂದಿಗೆ ಮಾತನಾಡಲು ಸಂತೋಷವಾಗಿದೆ.",
    "bn": "নমস্কার! আপনার সাথে কথা বলতে ভালো লাগছে।",
    "en": "Hello! I'm happy to talk with you."
}

def get_response_text(lang: str) -> str:
    if not lang:
        return RESPONSES["en"]

    lang = lang.lower().strip()

    # normalize variants
    if lang.startswith("hi"):
        return RESPONSES["hi"]
    if lang.startswith("ta"):
        return RESPONSES["ta"]
    if lang.startswith("ml"):
        return RESPONSES["ml"]
    if lang.startswith("te"):
        return RESPONSES["te"]
    if lang.startswith("kn"):
        return RESPONSES["kn"]
    if lang.startswith("bn"):
        return RESPONSES["bn"]

    return RESPONSES["en"]

