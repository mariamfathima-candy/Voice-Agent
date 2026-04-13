# Loan Recovery Agent with multilingual pipeline and policy control

from voice_agent.state import ConversationState
from voice_agent.intent import IntentDetector
import re
import random
import os
from datetime import date, timedelta, datetime
from voice_agent.lid.detect_language import detect_language
# ================= HELPERS =================

def normalize(text):
    return text.lower().strip()


# ---------- Percentage ----------

def extract_percentage(text):
    match = re.search(r"\b(\d{1,3})\s*%", text)
    if match:
        return int(match.group(1))

    WORD_TO_PERCENT = {
        "fifty percent": 50,
        "half": 50,
    }

    for phrase, value in WORD_TO_PERCENT.items():
        if phrase in text:
            return value

    return None


# ---------- Spoken Amount Parsing ----------

WORD_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

MULTIPLIERS = {
    "hundred": 100,
    "thousand": 1000,
}

def extract_spoken_amount(text):
    tokens = text.split()
    total = 0
    current = 0

    for token in tokens:
        if token in WORD_NUMBERS:
            current += WORD_NUMBERS[token]
        elif token in MULTIPLIERS:
            if current == 0:
                current = 1
            current *= MULTIPLIERS[token]
            total += current
            current = 0

    total += current
    return total if total > 0 else None


def extract_amount(text):
    nums = re.findall(r"\d+", text.replace(",", ""))
    if nums:
        return int(nums[0])

    return extract_spoken_amount(text)


# ---------- Question Detection ----------

def is_amount_question(text):
    QUESTION_PATTERNS = [
        "how much",
        "what is",
        "what amount",
        "how much does",
        "explain",
        "calculate",
        "kitna", "kitni", "entha", "evlo", "koto"
    ]
    return any(q in text for q in QUESTION_PATTERNS)


# ---------- Date Parsing ----------

def parse_natural_date(text):
    text = text.lower()
    today = datetime.today()

    # ---------- simple keywords ----------
    if "tomorrow" in text:
        return today + timedelta(days=1)

    if "next week" in text:
        return today + timedelta(days=7)

    # ---------- formats like "April 15" or "15 April" ----------
    for fmt in ["%B %d", "%d %B"]:
        try:
            return datetime.strptime(text, fmt)
        except:
            pass

    # ---------- numeric like 15 / 15th ----------
    match = re.search(r"\b(\d{1,2})(st|nd|rd|th)?\b", text)
    if match:
        day = int(match.group(1))
        try:
            return today.replace(day=day)
        except:
            pass


    # ---------- words like "twenty fourth" ----------
    WORD_NUMBERS = {
        "twenty": 20,
        "thirty": 30
    }

    ORDINALS = {
        "first": 1, "second": 2, "third": 3,
        "fourth": 4, "fifth": 5, "sixth": 6,
        "seventh": 7, "eighth": 8, "ninth": 9
    }

    tokens = text.split()

    for i in range(len(tokens) - 1):
        if tokens[i] in WORD_NUMBERS and tokens[i+1] in ORDINALS:
            day = WORD_NUMBERS[tokens[i]] + ORDINALS[tokens[i+1]]
            return today.replace(day=day)
        
        # ADD THIS BLOCK BEFORE return None

    DAY_WORDS = {
        "first":1,"second":2,"third":3,"fourth":4,"fifth":5,
        "sixth":6,"seventh":7,"eighth":8,"ninth":9,"tenth":10,
        "eleventh":11,"twelfth":12,"thirteenth":13,"fourteenth":14,
        "fifteenth":15,"sixteenth":16,"seventeenth":17,"eighteenth":18,
        "nineteenth":19,"twentieth":20
    }

    tokens = text.split()

    for i in range(len(tokens)):
        if tokens[i] in DAY_WORDS:
            day = DAY_WORDS[tokens[i]]

            if i + 1 < len(tokens):
                try:
                    return datetime.strptime(f"{day} {tokens[i+1]}", "%d %B")
                except:
                    pass

    return None



# ================= CONSTANTS =================

DUE_AMOUNT = 12500
MIN_PERCENT_ALLOWED = 35
MAX_NEGOTIATION_ATTEMPTS = 2

AFFIRM_WORDS = ["yes", "yep", "yeah", "ok", "okay", "sure", "please"]

OPTIONS_QUESTION_PHRASES = [
    "payment options",
    "flexible payment",
    "what are",
    "tell me",
    "can i know",
    "please explain",
]

SEVERE_HARDSHIP_PHRASES = [
    "bankrupt", "bankruptcy", "total loss",
    "no money", "cannot pay", "can't pay"
]

NON_SEVERE_HARDSHIP_PHRASES = [
    "lost my job", "job loss", "salary issue",
    "income problem", "no income", "difficult",
    "hard right now", "struggling", "problem"
]

PAYMENT_VERBS = [
    "i will pay", "i can pay", "i am able to pay",
    "i can make", "i will make the payment"
]


# ================= FILLERS =================

TEXT_FILLERS = {
    "en": ["Okay", "Alright", "I see"],
    "hi": ["ठीक है", "अच्छा", "समझ गया"],
    "ta": ["சரி", "புரிகிறது"],
    "te": ["సరే", "అర్థమైంది"],
    "kn": ["ಸರಿ", "ಅರ್ಥವಾಯಿತು"],
    "ml": ["ശരി", "മനസ്സിലായി"],
    "bn": ["ঠিক আছে", "বুঝেছি"],
}

EN_AUDIO_FILLERS = [
    "okay.wav", "alright.wav", "i_see.wav",
    "got_it.wav", "sure.wav", "hmm.wav"
]

def get_filler(lang):
    if lang == "en":
        audio = random.choice(EN_AUDIO_FILLERS)
        path = f"audio_cache/en/{audio}"
        if os.path.exists(path):
            return {"audio": path, "text": None}

    text = random.choice(TEXT_FILLERS.get(lang, TEXT_FILLERS["en"]))
    return {"audio": None, "text": text}


# ================= MESSAGES =================

MESSAGES = {
    "ask_reason": {
        "en": "Your outstanding loan amount is ₹12,500. I noticed that your recent EMI payment hasn’t gone through. Could you help me understand what happened?"
    },
    "empathy": {"en": "I’m really sorry to hear that — that must be difficult."},
    "offer_flex": {"en": "Don’t worry, we can definitely look at some flexible options that might work for you. Would you want that?"},
    "payment_options": {
        "en": (
            "The bank offers flexible payment options. "
            "You may pay the full amount, or 50 percent now and the rest next month, "
            "or suggest a percentage or amount that works for you."
        )
    },
    "ask_date": {"en": "When would you be able to make the payment?"},
    "retry_date": {"en": "Please provide a valid future date for payment."},
    "confirm": {
        "en": "Thanks for confirming. I’ve noted that you’ll be making the payment of {amount} on {date}."
    },
    "percent_explain": {
        "en": "{percent}% of your outstanding amount of ₹{total} comes to ₹{amount}. "
              "You may pay this amount this month, and the remaining ₹{remaining} next month."
    },
    "negotiate": {
        "en": "{user_percent}% would be ₹{user_amount}. "
              "The minimum the bank can accept is {min_percent}%, which comes to ₹{min_amount}."
    },
    "handoff": {"en": "I will connect you to a support agent for further assistance."},
    "goodbye": {"en": "Thank you for your time today. Take care and have a great day ahead."},
    "clarify": {"en": "I understand. Could you tell me a bit more about your current situation so I can assist you better?"}
}


# (ONLY CHANGES: small guards + correct ordering + confirm fix)

# ================= AGENT =================

class VoiceAgent:
    def __init__(self, call_type, llm, policy_engine):
        self.state = ConversationState(call_type)
        self.intent_detector = IntentDetector(llm)
        self.state.negotiation_attempts = 0

    def start_call(self, language):
        self.state.language = language
        self.state.stage = "reason"

    def handle_user_input(self, text):

        detected_lang = detect_language(text)
        self.state.update_language(detected_lang)

        lang = self.state.language or "en"
        print(f"[LANG] Detected: {detected_lang} | Active: {lang} | Switched: {self.state.switch_detected}")

        if text == "__START_REASON__":
            return {"action": "ask_reason", "message": MESSAGES["ask_reason"]["en"]}

        text_l = normalize(text)

        # ================= FIX 1: REASON FLOW FIRST =================
        if self.state.stage == "reason":

            # hardship → empathy
            if (
                any(p in text_l for p in NON_SEVERE_HARDSHIP_PHRASES) or
                any(p in text_l for p in SEVERE_HARDSHIP_PHRASES)
            ):
                self.state.stage = "options"
                filler = get_filler(lang)

                msg = MESSAGES["empathy"]["en"] + " " + MESSAGES["offer_flex"]["en"]
                if filler["text"]:
                    msg = f'{filler["text"]}. ' + msg

                return {"action": "empathy", "message": msg}

            # forget → direct date
            if "forgot" in text_l or "missed" in text_l:
                self.state.stage = "date"
                return {"action": "ask_date", "message": MESSAGES["ask_date"]["en"]}

        # ================= FIX 2: CONFIRMATION HANDLER =================
        if self.state.stage == "confirm_pending":

            if any(w in text_l for w in AFFIRM_WORDS) or "thank" in text_l:
                self.state.stage = "post_confirm"
                return {
                    "action": "final_confirm",
                    "message": "Great, your payment has been successfully scheduled."
                }

            d = parse_natural_date(text_l)
            if d:
                return {
                    "action": "confirm",
                    "message": MESSAGES["confirm"]["en"].format(
                        amount=self.state.selected_option or "the agreed amount",
                        date=d.strftime("%B %d")
                    )
                }

        # ================= FIX 3: GLOBAL BLOCK RESTRICTED =================
        if (
            any(v in text_l for v in PAYMENT_VERBS)
            and self.state.stage != "reason"
        ):

            percent = extract_percentage(text_l)

            if percent:
                amount = int((percent / 100) * DUE_AMOUNT)
                self.state.selected_option = f"{percent}% (₹{amount})"

            else:
                if parse_natural_date(text_l):
                    amount = None
                else:
                    amount = extract_amount(text_l)

                if amount:
                    percent = int((amount / DUE_AMOUNT) * 100)
                    self.state.selected_option = f"{percent}% (₹{amount})"

            d = parse_natural_date(text_l)

            if d:
                self.state.payment_date = d
                self.state.stage = "confirm_pending"

                return {
                    "action": "confirm",
                    "message": MESSAGES["confirm"]["en"].format(
                        amount=self.state.selected_option or "the agreed amount",
                        date=d.strftime("%B %d")
                    )
                }

            self.state.stage = "date"
            return {"action": "ask_date", "message": MESSAGES["ask_date"]["en"]}

        # ================= ORIGINAL LOGIC CONTINUES =================
        if self.state.stage == "options":
            
             #  FIX 1: HANDLE "NO" (user declines options)
            if "no" in text_l:
                self.state.stage = "date"
                return {
                    "action": "ask_date",
                    "message": MESSAGES["ask_date"]["en"]
                }

            # HANDLE AFFIRMATION FOR OPTIONS
            if (
                any(w in text_l for w in AFFIRM_WORDS)
                or any(p in text_l for p in OPTIONS_QUESTION_PHRASES)
               ):
                return {
                    "action": "options",
                    "message": MESSAGES["payment_options"]["en"]
                }
           
            # FIX 2: HANDLE PAYMENT + DATE DIRECTLY (CRITICAL)
            if any(v in text_l for v in PAYMENT_VERBS):
                percent = extract_percentage(text_l)

                if percent:
                    amount = int((percent / 100) * DUE_AMOUNT)
                    self.state.selected_option = f"{percent}% (₹{amount})"

                else:
                    # avoid date → amount confusion
                    if parse_natural_date(text_l):
                        amount = None
                    else:
                        amount = extract_amount(text_l)

                    if amount:
                        percent = int((amount / DUE_AMOUNT) * 100)
                        self.state.selected_option = f"{percent}% (₹{amount})"

                d = parse_natural_date(text_l)

                if d:
                    self.state.payment_date = d
                    self.state.stage = "confirm_pending"

                    return {
                        "action": "confirm",
                        "message": MESSAGES["confirm"]["en"].format(
                            amount=self.state.selected_option or "the agreed amount",
                            date=d.strftime("%B %d")
                        )
                    }

            # ---------- PERCENT EXPLANATION ----------
            percent = extract_percentage(text_l)
            if percent and is_amount_question(text_l):
                filler = get_filler(lang)
                amount = int(DUE_AMOUNT * percent / 100)

                msg = MESSAGES["percent_explain"]["en"].format(
                    percent=percent,
                    total=DUE_AMOUNT,
                    amount=amount,
                    remaining=DUE_AMOUNT - amount
                )

                if filler["text"]:
                    msg = f'{filler["text"]}. ' + msg

                return {"action": "explain", "message": msg}

            # ---------- HUMAN AGENT ----------
            if "agent" in text_l:
                return {"action": "handoff", "message": MESSAGES["handoff"]["en"]}

            # ---------- NEGOTIATION ----------
            percent = extract_percentage(text_l)

            if percent:
                amount = int((percent / 100) * DUE_AMOUNT)

                if percent < MIN_PERCENT_ALLOWED:
                    self.state.negotiation_attempts += 1
                    if self.state.negotiation_attempts >= MAX_NEGOTIATION_ATTEMPTS:
                        return {"action": "handoff", "message": MESSAGES["handoff"]["en"]}

                    return {
                        "action": "negotiate",
                        "message": MESSAGES["negotiate"]["en"].format(
                            user_percent=percent,
                            user_amount=amount,
                            min_percent=MIN_PERCENT_ALLOWED,
                            min_amount=int(DUE_AMOUNT * MIN_PERCENT_ALLOWED / 100)
                        )
                    }

                self.state.selected_option = f"{percent}% (₹{amount})"
                self.state.stage = "date"

                return {"action": "ask_date", "message": MESSAGES["ask_date"]["en"]}

            # ---------- AMOUNT ----------
            amount = extract_amount(text_l)

            if amount:
                percent = int((amount / DUE_AMOUNT) * 100)

                if percent < MIN_PERCENT_ALLOWED:
                    self.state.negotiation_attempts += 1

                    if self.state.negotiation_attempts >= MAX_NEGOTIATION_ATTEMPTS:
                        return {"action": "handoff", "message": MESSAGES["handoff"]["en"]}

                    return {
                        "action": "negotiate",
                        "message": MESSAGES["negotiate"]["en"].format(
                            user_percent=percent,
                            user_amount=amount,
                            min_percent=MIN_PERCENT_ALLOWED,
                            min_amount=int(DUE_AMOUNT * MIN_PERCENT_ALLOWED / 100)
                        )
                    }

                self.state.selected_option = f"{percent}% (₹{amount})"
                self.state.stage = "date"

                return {"action": "ask_date", "message": MESSAGES["ask_date"]["en"]}
            
        if self.state.stage == "date":

            # Allow switching back to hardship
            if (
                any(p in text_l for p in NON_SEVERE_HARDSHIP_PHRASES + SEVERE_HARDSHIP_PHRASES)
                and not parse_natural_date(text_l)
            ):
                self.state.stage = "options"

                filler = get_filler(lang)
                msg = MESSAGES["empathy"]["en"] + " " + MESSAGES["offer_flex"]["en"]

                if filler["text"]:
                    msg = f'{filler["text"]}. ' + msg

                return {"action": "empathy", "message": msg}

            # Parse date
            d = parse_natural_date(text_l)

            if not d:
                return {
                    "action": "retry_date",
                    "message": "Please provide a valid date within this month."
                }

            today = datetime.today()

            # RULE 1: Must be same month
            if d.month != today.month or d.year != today.year:
                return {
                    "action": "retry_date",
                    "message": "Please provide a payment date within this month."
                }

            # RULE 2: Must be future date
            if d.date() <= today.date():
                return {
                    "action": "retry_date",
                    "message": "Please provide a future date within this month."
                }

            # Valid date
            self.state.payment_date = d
            self.state.stage = "confirm_pending"

            return {
                "action": "confirm",
                "message": MESSAGES["confirm"]["en"].format(
                    amount=self.state.selected_option or "the agreed amount",
                    date=d.strftime("%B %d")
                )
            }

        if self.state.stage == "post_confirm":
            return {"action": "end_call", "message": MESSAGES["goodbye"]["en"]}

        return {"action": "clarify", "message": MESSAGES["clarify"]["en"]}