# agent/dialog.py

DIALOG = {

    # ---------- CORE ----------
    "GREETING":
        "Hi, this is Candy calling from the recruitment team of ABC Technologies Private Limited.",

    "IDENTITY_VERIFICATION":
        "Am I speaking with the candidate who applied for the position?",

    # ---------- WRONG PERSON ----------
    "WRONG_PERSON":
        "Sorry about that.",

    "ASK_FOR_CANDIDATE":
        "Is the candidate available to speak right now, or should I call back later?",

    # ---------- CONTEXT ----------
    "CONTEXT_SETTING":
        "Do you have about ten minutes to speak right now?",

    "RESCHEDULE":
        "No problem. When would be a better time for me to call you back?",

    "CONFIRM_RESCHEDULE":
        "Thank you. I will arrange a callback {time_phrase}.",

    # ---------- ROLE ----------
    "ROLE_BRIEFING":
        "You had applied for the role of a Full-Stack Developer at ABC Technologies Private Limited. "
        "Let me briefly explain the position. "
        "We are looking for someone with a good understanding of front-end technologies like HTML, CSS, and JavaScript, "
        "along with experience in at least one back-end language or framework. "
        "Familiarity with databases, APIs, and version control tools is important. "
        "Hands-on experience through professional work, internships, or projects is valued, "
        "along with strong problem-solving skills and a willingness to learn.",

    "ROLE_INTEREST_CONFIRMATION":
        "Based on this role and responsibilities, are you still interested in proceeding?",

    # ---------- EMPLOYMENT ----------
    "EMPLOYMENT_STATUS":
        "Could you please tell me your current employment status? "
        "Are you employed, self-employed, a student, or currently not working?",

    "CURRENT_COMPANY":
        "Where are you currently working?",

    "CURRENT_ROLE":
        "And what is your current role there?",

    "SKIP_COMPANY":
        "I'll skip your current company details and move ahead.",

    # ---------- EXPERIENCE ----------
    "TOTAL_EXPERIENCE":
        "Could you tell me about your total work experience so far?",

    "TOTAL_EXPERIENCE_FALLBACK":
        "Could you tell me your total work experience in years?",

    "RELEVANT_EXPERIENCE":
        "How much of that experience is relevant to the role you applied for?",

    "RELEVANT_EXPERIENCE_FALLBACK":
        "Could you tell me how many years of relevant experience you have?",

    "RELEVANT_JUSTIFICATION":
        "This role typically requires around {required_years} years of relevant experience, "
        "but since you mentioned you don't have that yet, "
        "could you tell me how your skills or projects make you a good fit for this role?",

    # ---------- TECH ----------
    "TECH_STACK_USED":
        "What tech stack or tools have you used in your projects or during your work?",

    "TECH_STACK_VALIDATION":
        "Could you please list at least two technologies like Python, React, or Java?",

    "TECH_STACK_RATING":
        "On a scale of one to five, how would you rate your proficiency with these tools?",

    # ---------- NOTICE / CTC ----------
    "NOTICE_PERIOD":
        "What is your current notice period?",

    "CURRENT_CTC":
        "What is your current C.T.C?",

    "EXPECTED_CTC":
        "What is your expected C.T.C?",

    # ---------- EXIT ----------
    "WITHDRAW":
        "Understood. Thank you for your time. Have a great day."
}


def get_dialog(state, context=None):
    context = context or {}

    if state == "CURRENT_COMPANY" and context.get("employment_status") != "employed":
        return DIALOG["SKIP_COMPANY"]

    if state == "CURRENT_CTC" and context.get("employment_status") in ["student", "unemployed"]:
        return "Since you're not currently employed, I'll skip your current salary details."

    if state == "RELEVANT_JUSTIFICATION":
        return DIALOG[state].format(required_years=context.get("required_years", "3"))

    if state == "TECH_STACK_RATING" and context.get("tech_stack_used"):
        return f"On a scale of one to five, how would you rate your proficiency in {context['tech_stack_used']}?"

    if state == "NOTICE_PERIOD" and context.get("employment_status") in ["student", "unemployed"]:
        return "Since you're available, when can you start working?"

    return DIALOG.get(state, "")