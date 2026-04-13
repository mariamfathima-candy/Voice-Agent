from voice_agent.state import USER_LANGUAGE_OVERRIDE

LANGUAGE_COMMANDS = {
    "english": "en",
    "hindi": "hi",
    "tamil": "ta",
    "kannada": "kn",
    "malayalam": "ml",
    "telugu": "te",
    "bengali": "bn",
    "punjabi": "pa",
    "manipuri": "mni"
}

def detect_language_override(text: str):
    global USER_LANGUAGE_OVERRIDE

    text = text.lower()

    for lang_name, code in LANGUAGE_COMMANDS.items():
        if lang_name in text:
            USER_LANGUAGE_OVERRIDE = code
            return f"Okay, I will respond in {lang_name}."

    if "auto language" in text or "detect language" in text:
        USER_LANGUAGE_OVERRIDE = None
        return "Okay, I will automatically detect the language."

    return None
