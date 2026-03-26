import asyncio
import uuid
import os
import time

from agents.recruitment_agent.recruitment_agent_core.state import AgentState
from agents.recruitment_agent.recruitment_agent_core.dialog import get_dialog
from agents.recruitment_agent.recruitment_agent_core.transitions import next_state

from agents.recruitment_agent.recruitment_agent_core.intent import (
    detect_intent_llm,
    detect_total_experience,
    detect_relevant_experience,
    detect_notice_period,
    extract_ctc_lpa,
    extract_rating_1_to_5,
)

from agents.recruitment_agent.audio.tts import speak_audio
from agents.recruitment_agent.audio.streaming_stt import StreamingSTT

from agents.recruitment_agent.db.models import init_db
from agents.recruitment_agent.db.repository import upsert_call, get_call_by_id
from agents.recruitment_agent.scoring.score_engine import score_candidate
from agents.recruitment_agent.utils.logger import log_scoring
from agents.recruitment_agent.utils.fillers import play_ack_non_blocking


init_db()


def speak(text: str):
    if not text:
        return
    print("Agent:", text)
    speak_audio(text)
    time.sleep(0.12)


async def safe_exit(stt):
    try:
        await stt.close()
    except:
        pass


def build_summary(call):
    parts = []

    if call.get("employment_status") == "employed":
        if call.get("current_company"):
            role = f" as a {call['current_role']}" if call.get("current_role") else ""
            parts.append(f"You are currently working at {call['current_company']}{role}.")

    if call.get("total_experience") is not None:
        parts.append(f"You have around {int(call['total_experience'])} years of total experience.")

    if call.get("tech_stack_used"):
        rating = ""
        if call.get("tech_stack_rating"):
            rating = f", rated {call['tech_stack_rating']} out of five"
        parts.append(f"You have worked with {call['tech_stack_used']}{rating}.")

    if call.get("notice_period_days") is not None:
        if call["notice_period_days"] == 0:
            parts.append("You are available to join immediately.")
        else:
            parts.append(f"Your notice period is {call['notice_period_days']} days.")

    return " ".join(parts)


async def run():
    call_id = str(uuid.uuid4())
    state = AgentState.INIT
    context = {}
    rating_attempts = 0

    upsert_call(call_id=call_id)

    stt = StreamingSTT(
        api_key=os.getenv("DEEPGRAM_API_KEY"),
        language="en"
    )

    while state != AgentState.END:

        # ---------- AGENT SPEAK ----------
        speak(get_dialog(state.name, context))

        # ---------- AUTO STATES ----------
        if state in {
            AgentState.INIT,
            AgentState.LOAD_APPLICATIONS,
            AgentState.SELECT_CANDIDATE,
            AgentState.START_SESSION,
            AgentState.DIAL,
            AgentState.DETECT_VOICE,
            AgentState.GREETING,
            AgentState.CONTEXT_SETTING,
            AgentState.WRONG_PERSON,
        }:
            user_text = ""
            result = {"intent": None}

        else:
            user_text = (await stt.listen_once(timeout=8)) or ""
            print("👤 User:", user_text)

            if len(user_text.split()) >= 5:
                play_ack_non_blocking()

            result = detect_intent_llm(user_text)

        intent_raw = str(result.get("intent")).lower()
        user_lower = user_text.lower()

        # ---------- INTENT NORMALIZATION ----------
        if any(x in intent_raw for x in ["positive", "confirm"]) or \
           any(x in user_lower for x in ["yes", "yeah", "sure", "okay", "interested", "please proceed", "go ahead"]):
            intent = "YES"

        elif any(x in intent_raw for x in ["negative"]) or \
             any(x in user_lower for x in ["no", "busy", "later"]):
            intent = "NO"

        else:
            intent = intent_raw

        employment = result.get("employment_status")

        if employment and not context.get("employment_status"):
            context["employment_status"] = employment
            upsert_call(call_id=call_id, employment_status=employment)
            speak(f"Got it, you mentioned you're a {employment}.")

        # ================= EMPLOYMENT =================
        if state == AgentState.EMPLOYMENT_STATUS:
            status = context.get("employment_status")

            if status == "employed":
                state = AgentState.CURRENT_COMPANY

            elif status in ["self-employed", "student", "unemployed"]:
                speak(get_dialog("SKIP_COMPANY", context))
                state = AgentState.TOTAL_EXPERIENCE

            else:
                speak("Could you please clarify your employment status?")
                continue

            continue

        # ---------- COMPANY ----------
        if state == AgentState.CURRENT_COMPANY:
            clean_company = user_text.lower().replace("i am", "").replace("working at", "").strip()
            upsert_call(call_id=call_id, current_company=clean_company)
            state = AgentState.CURRENT_ROLE
            continue

        # ---------- ROLE ----------
        if state == AgentState.CURRENT_ROLE:
            text_lower = user_text.lower()

            if any(x in text_lower for x in ["self employed", "freelancer", "own business"]):
                upsert_call(call_id=call_id, current_role="Freelancer")
            else:
                upsert_call(call_id=call_id, current_role=user_text)

            state = AgentState.TOTAL_EXPERIENCE
            continue

        # ================= TOTAL EXPERIENCE =================
        if state == AgentState.TOTAL_EXPERIENCE:
            text_lower = user_text.lower()

            if any(x in text_lower for x in ["no experience", "fresher", "student"]):
                upsert_call(call_id=call_id, total_experience=0.0)
                context["required_years"] = 3
                state = AgentState.RELEVANT_JUSTIFICATION
                continue

            exp = detect_total_experience(user_text)

            if exp is not None:
                upsert_call(call_id=call_id, total_experience=exp)

                if exp > 0:
                    state = AgentState.RELEVANT_EXPERIENCE
                else:
                    context["required_years"] = 3
                    state = AgentState.RELEVANT_JUSTIFICATION

                continue

            speak(get_dialog("TOTAL_EXPERIENCE_FALLBACK"))
            continue

        # ================= RELEVANT EXPERIENCE =================
        if state == AgentState.RELEVANT_EXPERIENCE:
            text_lower = user_text.lower()

            if any(x in text_lower for x in ["none", "no", "0"]):
                upsert_call(call_id=call_id, relevant_experience=0.0)
                context["required_years"] = 3
                state = AgentState.RELEVANT_JUSTIFICATION
                continue

            exp = detect_relevant_experience(user_text)

            if exp is not None:
                upsert_call(call_id=call_id, relevant_experience=exp)
                state = AgentState.TECH_STACK_USED
                continue

            speak(get_dialog("RELEVANT_EXPERIENCE_FALLBACK"))
            continue

        # ---------- JUSTIFICATION ----------
        if state == AgentState.RELEVANT_JUSTIFICATION:
            upsert_call(call_id=call_id, relevant_justification=user_text)
            state = AgentState.TECH_STACK_USED
            continue

        # ================= TECH STACK =================
        if state == AgentState.TECH_STACK_USED:
            tech_items = [t.strip() for t in user_text.split(",") if t.strip()]

            if len(tech_items) < 2:
                speak(get_dialog("TECH_STACK_VALIDATION"))
                continue

            upsert_call(call_id=call_id, tech_stack_used=user_text)
            context["tech_stack_used"] = user_text
            state = AgentState.TECH_STACK_RATING
            continue

        # ---------- RATING ----------
        if state == AgentState.TECH_STACK_RATING:
            rating = extract_rating_1_to_5(user_text)

            if rating is None:
                rating_attempts += 1
                if rating_attempts < 2:
                    speak("Please rate yourself between one and five.")
                    continue
                rating = 3

            rating_attempts = 0
            upsert_call(call_id=call_id, tech_stack_rating=rating)
            state = AgentState.NOTICE_PERIOD
            continue

        # ---------- NOTICE ----------
        if state == AgentState.NOTICE_PERIOD:
            notice = detect_notice_period(user_text)

            if notice is None:
                speak("Could you tell me your notice period?")
                continue

            upsert_call(call_id=call_id, notice_period_days=notice)
            state = AgentState.CURRENT_CTC
            continue

        # ---------- CURRENT CTC ----------
        if state == AgentState.CURRENT_CTC:
            if context.get("employment_status") in ["student", "unemployed"]:
                state = AgentState.EXPECTED_CTC
                continue

            ctc = extract_ctc_lpa(user_text)
            upsert_call(call_id=call_id, current_ctc_lpa=ctc)
            state = AgentState.EXPECTED_CTC
            continue

        # ---------- EXPECTED CTC ----------
        if state == AgentState.EXPECTED_CTC:
            ctc = extract_ctc_lpa(user_text)
            upsert_call(call_id=call_id, expected_ctc_lpa=ctc)
            state = AgentState.END
            continue

        state = next_state(state, intent)

    # ---------- SUMMARY ----------
    call = get_call_by_id(call_id)

    speak("Just to quickly summarize.")
    speak(build_summary(call))

    speak("Our HR team will get back to you soon.")

    score = score_candidate(call)
    upsert_call(call_id=call_id, candidate_score=score)
    log_scoring(call_id, score)

    speak("Thank you for your time.")

    try:
        await stt.close()
    except:
        pass


if __name__ == "__main__":
    asyncio.run(run())