INDIC_PATTERNS = {
    "ml": ["njan", "cheyy", "illa", "undu", "namaskaram"],
    "ta": ["vanakkam", "unga", "epdi", "iruka", "iruku", "enna", "romba"],
    "hi": ["kyun", "mera", "hai", "nahi", "aap"]
}

MIN_SCORE = 2  #confidence threshold

def detect_romanized_language(text: str):
    text = text.lower()
    scores = {lang: 0 for lang in INDIC_PATTERNS}

    for lang, patterns in INDIC_PATTERNS.items():
        for p in patterns:
            if p in text:
                scores[lang] += 1

    detected = max(scores, key=scores.get)
    score = scores[detected]

    if score >= MIN_SCORE:
        return detected, score

    return None, 0
