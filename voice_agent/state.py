from datetime import date

class ConversationState:
    def __init__(self, call_type):
        self.call_type = call_type

        # 🌍 Language state
        self.language = None
        self.previous_language = None
        self.switch_detected = False
        self.language_history = []

        self.stage = "intro"

        self.intent = None
        self.reason_type = None
        self.risk_level = "low"

        self.history = []

        # Payment context
        self.due_amount = 12500
        self.selected_option = None

        # Negotiation
        self.min_percent_allowed = 40
        self.agreed_percent = None
        self.negotiation_attempts = 0
        self.max_negotiation_attempts = 2

        # Dates
        self.payment_date = None
        self.payment_made_date = None

    def add_turn(self, speaker, text):
        self.history.append({"speaker": speaker, "text": text})

    # 🔥 NEW: Language update method
    def update_language(self, new_lang):
        if not new_lang:
            return

        if self.language is None:
            self.language = new_lang
            self.previous_language = new_lang
            return

        if new_lang != self.language:
            self.previous_language = self.language
            self.language = new_lang
            self.switch_detected = True
        else:
            self.switch_detected = False

        self.language_history.append(new_lang)