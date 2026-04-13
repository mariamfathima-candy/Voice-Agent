class PolicyEngine:

    def requires_escalation(self, state):
        # Escalate ONLY for aggressive or bankruptcy cases
        return state.reason_type in ["aggressive", "bankruptcy"]

    def decide(self, state):
        rt = state.reason_type

        # BANKRUPTCY / TOTAL BUSINESS LOSS
        if rt == "bankruptcy":
            return {
                "action": "handoff",
                "message_key": "bankruptcy"
            }

        # PAYMENT ALREADY MADE / TECH ISSUE
        if rt in ["already_paid", "technical_issue"]:
            return {
                "action": "verify_payment",
                "message_key": "verify"
            }

        # HARDSHIP (job loss, income issue, etc.)
        if rt == "hardship":
            return {
                "action": "offer_flexibility",
                "message_key": "empathy"
            }

        # FORGOT PAYMENT
        if rt == "forgot":
            return {
                "action": "ask_payment_date",
                "message_key": "gentle_reminder"
            }

        # PAYMENT COMMITMENT
        if rt == "commitment":
            return {
                "action": "end_call",
                "message_key": "confirm"
            }

        # REFUSAL
        if rt == "refusal":
            return {
                "action": "deescalate",
                "message_key": "deescalate"
            }

        # FALLBACK
        return {
            "action": "clarify",
            "message_key": "clarify"
        }
