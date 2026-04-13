from voice_agent.phonetic.indic_phonetic import detect_romanized_language
from voice_agent.stt.stt_adapter import elevenlabs_stt
from voice_agent.tts.tts_adapter import elevenlabs_tts
from voice_agent.llm.groq_client import generate_reply
from voice_agent.language_override import detect_language_override
from voice_agent.state import USER_LANGUAGE_OVERRIDE


def route_language(stt_lang: str, detected_lang: str):
    #User override has highest priority
    if USER_LANGUAGE_OVERRIDE:
        return USER_LANGUAGE_OVERRIDE

    # Auto-detected language (if available)
    if detected_lang:
        return detected_lang

    # Fallback to STT
    return stt_lang


def process_audio(audio_file_path: str):
    # Speech-to-text
    stt_result = elevenlabs_stt(audio_file_path)

    text = stt_result["text"]
    stt_lang = stt_result["language"]

    # Check if user is issuing a language override command
    override_reply = detect_language_override(text)
    if override_reply:
        # Respond immediately (confirmation message)
        audio_out = elevenlabs_tts(
            text=override_reply,
            lang=USER_LANGUAGE_OVERRIDE or "en",
            output_file="response.mp3"
        )

        return {
            "input_text": text,
            "response_text": override_reply,
            "stt_lang": stt_lang,
            "final_lang": USER_LANGUAGE_OVERRIDE,
            "audio_file": audio_out
        }

    # Auto language detection (your existing logic can go here)
    detected_lang = None
    if stt_lang != "en":
        detected_lang = stt_lang

    # Decide final language
    final_lang = route_language(stt_lang, detected_lang)

    # Generate intelligent reply
    response_text = generate_reply(text, final_lang)

    # Text-to-speech
    audio_out = elevenlabs_tts(
        text=response_text,
        lang=final_lang,
        output_file="response.mp3"
    )

    if audio_out is None:
        print("🔇 Audio response skipped (TTS quota exceeded)")


    return {
        "input_text": text,
        "response_text": response_text,
        "stt_lang": stt_lang,
        "final_lang": final_lang,
        "audio_file": audio_out
    }
