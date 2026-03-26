from agents.recruitment_agent.recruitment_agent_core.state import AgentState


# -----------------------------
# Intent Normalization (FINAL FIXED)
# -----------------------------
def normalize_intent(intent):
    if not intent:
        return "UNKNOWN"

    intent = str(intent).lower().strip()
    intent = intent.replace("_", " ")

    # ---------- EXACT LLM OUTPUTS ----------
    if intent in ["positive identity", "confirmed", "yes"]:
        return "YES"

    if intent in ["negative identity", "wrong person", "no"]:
        return "NO"

    if intent == "reschedule":
        return "RESCHEDULE"

    # ---------- IDENTITY ----------
    if any(phrase in intent for phrase in [
        "i am the candidate",
        "this is the candidate",
        "this is she",
        "this is he",
        "speaking",
        "yes i am",
        "yes this is"
    ]):
        return "YES"

    if any(phrase in intent for phrase in [
        "wrong person",
        "not the candidate",
        "not me"
    ]):
        return "NO"

    # ---------- AVAILABILITY ----------
    if any(x in intent for x in [
        "available", "can talk", "yes i can", "free now"
    ]):
        return "YES"

    if any(x in intent for x in [
        "busy", "not available", "call later", "another time"
    ]):
        return "RESCHEDULE"

    # ---------- EMPLOYMENT ----------
    if any(x in intent for x in ["employed", "working"]):
        return "employed"

    if any(x in intent for x in ["self employed", "freelancer"]):
        return "self-employed"

    if any(x in intent for x in ["student", "unemployed", "fresher"]):
        return "unemployed"

    return intent


# -----------------------------
# State Transition Function
# -----------------------------
def next_state(state, intent):
    intent = normalize_intent(intent)

    # ---------- GLOBAL RESCHEDULE ----------
    if intent == "RESCHEDULE":
        return AgentState.RESCHEDULE

    # ---------- SYSTEM ----------
    if state == AgentState.INIT:
        return AgentState.LOAD_APPLICATIONS

    if state == AgentState.LOAD_APPLICATIONS:
        return AgentState.SELECT_CANDIDATE

    if state == AgentState.SELECT_CANDIDATE:
        return AgentState.START_SESSION

    if state == AgentState.START_SESSION:
        return AgentState.DIAL

    if state == AgentState.DIAL:
        return AgentState.DETECT_VOICE

    if state == AgentState.DETECT_VOICE:
        return AgentState.GREETING

    if state == AgentState.GREETING:
        return AgentState.IDENTITY_VERIFICATION

    # ---------- IDENTITY ----------
    if state == AgentState.IDENTITY_VERIFICATION:
        if intent == "YES":
            return AgentState.CONTEXT_SETTING

        if intent == "NO":
            return AgentState.WRONG_PERSON

        if intent not in ["UNKNOWN"]:
            return AgentState.CONTEXT_SETTING

        return AgentState.IDENTITY_VERIFICATION

    # ---------- WRONG PERSON ----------
    if state == AgentState.WRONG_PERSON:
        return AgentState.ASK_FOR_CANDIDATE

    if state == AgentState.ASK_FOR_CANDIDATE:
        if intent == "YES":
            return AgentState.CONTEXT_SETTING
        if intent == "RESCHEDULE":
            return AgentState.RESCHEDULE
        return AgentState.ASK_FOR_CANDIDATE

    # ---------- CONTEXT ----------
    if state == AgentState.CONTEXT_SETTING:
        return AgentState.AVAILABILITY

    if state == AgentState.AVAILABILITY:
        if intent == "YES":
            return AgentState.ROLE_BRIEFING
        if intent == "RESCHEDULE":
            return AgentState.RESCHEDULE
        return AgentState.AVAILABILITY

    # ---------- ROLE ----------
    if state == AgentState.ROLE_BRIEFING:
        return AgentState.ROLE_INTEREST_CONFIRMATION

    if state == AgentState.ROLE_INTEREST_CONFIRMATION:
        if intent == "YES":
            return AgentState.EMPLOYMENT_STATUS
        if intent == "NO":
            return AgentState.END
        return AgentState.ROLE_INTEREST_CONFIRMATION

    # ---------- RESCHEDULE FLOW ----------
    if state == AgentState.RESCHEDULE:
        # user gives time → confirm it
        if intent not in ["UNKNOWN", "RESCHEDULE"]:
            return AgentState.CONFIRM_RESCHEDULE

        return AgentState.RESCHEDULE

    if state == AgentState.CONFIRM_RESCHEDULE:
        if intent == "YES":
            return AgentState.END

        if intent == "NO":
            return AgentState.RESCHEDULE

        return AgentState.CONFIRM_RESCHEDULE

    # ---------- EMPLOYMENT ----------
    if state == AgentState.EMPLOYMENT_STATUS:
        if intent in ["employed", "self-employed"]:
            return AgentState.CURRENT_COMPANY
        return AgentState.TOTAL_EXPERIENCE

    if state == AgentState.CURRENT_COMPANY:
        return AgentState.CURRENT_ROLE

    if state == AgentState.CURRENT_ROLE:
        return AgentState.TOTAL_EXPERIENCE

    # ---------- EXPERIENCE ----------
    if state == AgentState.TOTAL_EXPERIENCE:
        try:
            if float(intent) == 0.0:
                return AgentState.RELEVANT_JUSTIFICATION
        except:
            pass
        return AgentState.RELEVANT_EXPERIENCE

    if state == AgentState.RELEVANT_EXPERIENCE:
        try:
            if float(intent) == 0.0:
                return AgentState.RELEVANT_JUSTIFICATION
        except:
            pass
        return AgentState.TECH_STACK_USED

    # ---------- JUSTIFICATION ----------
    if state == AgentState.RELEVANT_JUSTIFICATION:
        return AgentState.TECH_STACK_USED

    # ---------- TECH ----------
    if state == AgentState.TECH_STACK_USED:
        return AgentState.TECH_STACK_RATING

    if state == AgentState.TECH_STACK_RATING:
        return AgentState.NOTICE_PERIOD

    # ---------- NOTICE / CTC ----------
    if state == AgentState.NOTICE_PERIOD:
        return AgentState.CURRENT_CTC

    if state == AgentState.CURRENT_CTC:
        return AgentState.EXPECTED_CTC

    if state == AgentState.EXPECTED_CTC:
        return AgentState.END

    # ---------- SAFE FALLBACK ----------
    return state