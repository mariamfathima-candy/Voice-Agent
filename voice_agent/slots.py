import re

class SlotExtractor:
    def extract(self, text: str) -> dict:
        slots = {}

        text_lower = text.lower()

        # ---- payment date ----
        if "next week" in text_lower:
            slots["payment_date"] = "next week"
        elif "tomorrow" in text_lower:
            slots["payment_date"] = "tomorrow"
        elif "today" in text_lower:
            slots["payment_date"] = "today"

        # ---- payment amount ----
        amount_match = re.search(r"(?:rs\.?|₹)?\s?(\d{3,7})", text_lower)
        if amount_match:
            slots["payment_amount"] = amount_match.group(1)

        return slots
