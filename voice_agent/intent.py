import ast

class IntentDetector:
    def __init__(self, llm):
        self.llm = llm

    def detect(self, user_input):
        prompt = f"""
You are classifying a loan recovery call response.

Return ONLY a Python dict string:
{{
  "intent": "...",
  "reason_type": "...",
  "risk": "low|medium|high"
}}

Reason types:
- hardship
- forgot
- already_paid
- technical_issue
- refusal
- aggressive
- commitment
- bankruptcy
- unknown

User said:
"{user_input}"
"""
        response = self.llm(prompt)

        try:
            data = ast.literal_eval(response)
            return (
                data.get("intent", "unknown"),
                data.get("reason_type", "unknown"),
                data.get("risk", "medium")
            )
        except Exception:
            return "unknown", "unknown", "medium"
