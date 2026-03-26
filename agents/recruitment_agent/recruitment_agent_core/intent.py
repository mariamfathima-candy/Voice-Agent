# agent/intent.py
import re
import json
from groq import Groq

client = Groq(api_key="YOUR_GROQ_API_KEY")


INTENT_PROMPT = """
You are an AI intent classifier for a recruitment voice agent.

Classify into:
POSITIVE_IDENTITY, NEGATIVE_IDENTITY, RESCHEDULE,
AVAILABILITY_YES, AVAILABILITY_NO,
INTEREST_YES, INTEREST_NO, ANSWER, UNKNOWN

Also extract:
employment_status, reschedule_time

Return JSON only.

User input: "{text}"
"""


def safe_parse(output):
    try:
        return json.loads(output)
    except:
        return {
            "intent": "UNKNOWN",
            "employment_status": None,
            "reschedule_time": None
        }


# ---------- FIXED TIME EXTRACTION ----------
def extract_time_phrase(text):
    text = text.lower()

    patterns = [
        # ✅ numeric formats
        r"(tomorrow\s+after\s+\d{1,2}\s?(am|pm)?)",
        r"(tomorrow\s+\d{1,2}\s?(am|pm))",

        # ✅ word-based numbers (NEW FIX)
        r"(tomorrow\s+after\s+(one|two|three|four|five|six|seven|eight|nine|ten)\s?(am|pm)?)",

        # general
        r"(tomorrow\s+(morning|afternoon|evening|night))",
        r"(\d{1,2}\s?(am|pm))",
        r"(tomorrow)"
    ]

    for p in patterns:
        match = re.search(p, text)
        if match:
            return match.group()

    return None


def detect_employment_status(text):
    text = text.lower()

    if "student" in text:
        return "student"
    if "self employed" in text or "freelancer" in text:
        return "self-employed"
    if "working" in text or "employed" in text:
        return "employed"
    if "unemployed" in text:
        return "unemployed"

    return None


# ---------- FINAL INTENT ----------
def detect_intent_llm(text):
    lowered = text.lower()

    # 🔥 RULE BASED OVERRIDE (CRITICAL)
    if any(x in lowered for x in [
        "call me back", "call later", "not available",
        "busy", "another time", "later", "not now"
    ]):
        return {
            "intent": "RESCHEDULE",
            "employment_status": None,
            "reschedule_time": extract_time_phrase(text)
        }

    try:
        prompt = INTENT_PROMPT.format(text=text)

        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        output = response.choices[0].message.content.strip()
        return safe_parse(output)

    except:
        return {
            "intent": "UNKNOWN",
            "employment_status": detect_employment_status(text),
            "reschedule_time": extract_time_phrase(text)
        }


# ---------- EXPERIENCE ----------
NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10
}


def detect_total_experience(text):
    text = text.lower()

    if "fresher" in text:
        return 0.0

    match = re.search(r"(\d+(\.\d+)?)\s*(year|years)", text)
    if match:
        return float(match.group(1))

    for w, v in NUMBER_WORDS.items():
        if w in text:
            return float(v)

    return None


def detect_relevant_experience(text):
    return detect_total_experience(text)


def detect_notice_period(text):
    text = text.lower()

    if "immediate" in text:
        return 0

    match = re.search(r"(\d+)\s*(day|days)", text)
    if match:
        return int(match.group(1))

    match = re.search(r"(\d+)\s*(month|months)", text)
    if match:
        return int(match.group(1)) * 30

    return None


def extract_ctc_lpa(text):
    text = text.lower()
    match = re.search(r"(\d+(\.\d+)?)\s*(lpa|lakh)", text)
    return float(match.group(1)) if match else None


def extract_rating_1_to_5(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)

    words = text.split()
    word_map = {"one":1,"two":2,"three":3,"four":4,"five":5}

    for w in words:
        if w in word_map:
            return word_map[w]
        if w.isdigit() and 1 <= int(w) <= 5:
            return int(w)

    return None