import asyncio

from audio.recorder import record
from voice_agent.stt.deepgram_streaming_stt import DeepgramStreamingSTT
from voice_agent.stt.deepgram_stt import DeepgramSTT
from voice_agent.agent import VoiceAgent
from voice_agent.policy_engine import PolicyEngine
from voice_agent.llm.groq_client import GroqLLM
from voice_agent.translator import Translator
from voice_agent.tts.tts_adapter import TTSAdapter
from voice_agent.lid.detect_language import detect_language


# ---------------- LANGUAGE MAP ----------------

LANGUAGE_MAP = {
    "english": "en",
    "hindi": "hi",
    "tamil": "ta",
    "telugu": "te",
    "kannada": "kn",
    "malayalam": "ml",
    "bengali": "bn",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "japanese": "ja",
    "korean": "ko",
}

LANG_NAME = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "bn": "Bengali",

    # NEW GLOBAL
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "ja": "Japanese",
    "ko": "Korean",
}


# ---------------- MAIN FLOW ----------------

async def run_call():
    print("\n📞 Voice Agent Starting...\n")

    translator = Translator()
    tts = TTSAdapter()

    # ---------------- INTRO ----------------
    intro_en = (
        "Hello. I am calling from ABC Bank regarding your loan account. "
        "You can continue this call in English, Hindi, Tamil, Telugu, "
        "Kannada, Malayalam, Bengali, Spanish, French, Japanese, German or Korean. "
        "Please say your preferred language."
    )

    await tts.synthesize(intro_en, language=None)

    # ---------------- LANGUAGE SELECTION ----------------
    print("🎧 Listening for language...")
    lang_stt = DeepgramStreamingSTT(language="en")
    lang_text = await lang_stt.listen()

    print("👤 User said:", repr(lang_text))

    # IMPORTANT: close streaming STT (fix mic lock)
    try:
        await lang_stt.close()
    except:
        pass

    selected_lang = "en"
    if lang_text:
        for k, v in LANGUAGE_MAP.items():
            if k in lang_text.lower():
                selected_lang = v
                break

    print(f"\nSelected language: {selected_lang}\n")

    # ---------------- CONFIRM ----------------
    confirm_en = f"Thank you. We will continue in {LANG_NAME[selected_lang]}."
    confirm_user_lang = translator.from_english(confirm_en, selected_lang)

    await tts.synthesize(confirm_user_lang, language=selected_lang)

    # ---------------- AGENT INIT ----------------
    agent = VoiceAgent(
        call_type="outbound",
        llm=GroqLLM(),
        policy_engine=PolicyEngine()
    )

    agent.start_call(selected_lang)

    # ---------------- OPENING ----------------
    opening = agent.handle_user_input("__START_REASON__")

    opening_user_lang = translator.from_english(
        opening["message"],
        selected_lang
    )

    print("🤖 Agent (EN):")
    print(repr(opening["message"]))
    print("-" * 60)

    await tts.synthesize(opening_user_lang, language=selected_lang)

    # ---------------- STT (FIXED) ----------------
    def create_stt(lang):
        return DeepgramSTT(language=lang or "en")

    stt = create_stt(selected_lang)

    # ---------------- LOOP ----------------
    while True:

        # small delay so mic resets properly
        await asyncio.sleep(0.3)

        audio = record(5)

        text, _ = await stt.transcribe_audio(audio)

        # ---------- FALLBACK ----------
        if not text and selected_lang != "en":
            print(" Fallback to English STT")

            fallback_stt = DeepgramSTT(language="en")
            text, _ = await fallback_stt.transcribe_audio(audio)

        print(" STT TEXT:", repr(text))

        # ---------- RETRY ----------
        if not text:
            print(" No speech detected, retrying...")
            await asyncio.sleep(0.2)

            audio = record(5)
            text, _ = await stt.transcribe_audio(audio)

            if not text:
                print(" Still no speech, skipping...")
                continue

        print("👤 User (raw):", repr(text))

        # ---------- LANGUAGE ----------
        detected_lang = detect_language(text)
        

        current_lang = selected_lang

        print(f"[LANG] Detected: {detected_lang} | Active: {current_lang}")

        # ---------- TRANSLATE ----------
        text_en = translator.to_english(text, current_lang)
        print("🇬🇧 English:", repr(text_en))

        # ---------- AGENT ----------
        response = agent.handle_user_input(text_en)

        # ---------- TRANSLATE BACK ----------
        response_user_lang = translator.from_english(
            response["message"],
            current_lang
        )

        print("🤖 Agent response:")
        print(response_user_lang)
        print("-" * 60)

        await tts.synthesize(response_user_lang, language=current_lang)

        if response["action"] in ["end_call", "handoff"]:
            print("Call ended.")
            break


# ---------------- ENTRY ----------------

if __name__ == "__main__":
    asyncio.run(run_call())