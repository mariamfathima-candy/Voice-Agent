class STTAdapter:
    def __init__(self, deepgram_fn, elevenlabs_fn):
        """
        deepgram_fn(audio) -> text
        elevenlabs_fn(audio, lang) -> text
        """
        self.deepgram_fn = deepgram_fn
        self.elevenlabs_fn = elevenlabs_fn

        # Supported multilingual languages for ElevenLabs
        self.MULTI_LANGS = {"hi", "ta", "te", "kn", "ml", "bn"}

    async def transcribe(self, audio, state, detect_language_fn):
        """
        Flow:
        1. Use current language STT
        2. Validate transcript quality
        3. Detect language
        4. Apply bidirectional fallback if needed
        """

        current_lang = state.language or "en"
        transcript = ""
        detected_lang = current_lang

        # ---------- STEP 1: Primary STT ----------
        try:
            if current_lang == "en":
                print("[STT] Using Deepgram (EN)")
                transcript = await self.deepgram_fn(audio)
            else:
                print(f"[STT] Using ElevenLabs ({current_lang})")
                transcript = await self.elevenlabs_fn(audio, current_lang)
        except Exception as e:
            print(f" STT primary failed: {e}")
            transcript = ""

        # ---------- STEP 2: Validate transcript ----------
        if not transcript or len(transcript.strip()) < 3:
            print(" Weak/empty transcript → fallback to Deepgram")

            try:
                fallback_transcript = await self.deepgram_fn(audio)

                if fallback_transcript and len(fallback_transcript.strip()) > 3:
                    print(" Fallback success (Deepgram)")
                    return fallback_transcript, "en"
            except Exception as e:
                print(f" Deepgram fallback failed: {e}")

            # still return something to avoid breaking flow
            return transcript or "", current_lang

        # ---------- STEP 3: Detect language ----------
        try:
            detected_lang = detect_language_fn(transcript) or current_lang
        except Exception as e:
            print(f" Language detection failed: {e}")
            detected_lang = current_lang

        print(f"[STT] Detected language: {detected_lang}")

        # ---------- STEP 4A: EN → MULTI fallback ----------
        if current_lang == "en" and detected_lang in self.MULTI_LANGS:
            print(" Fallback: EN → MULTI")

            try:
                retry_transcript = await self.elevenlabs_fn(audio, detected_lang)

                if retry_transcript and len(retry_transcript.strip()) > 3:
                    print(" Retry success (ElevenLabs)")
                    return retry_transcript, detected_lang
            except Exception as e:
                print(f" ElevenLabs retry failed: {e}")

        # ---------- STEP 4B: MULTI → EN fallback ----------
        if current_lang in self.MULTI_LANGS and detected_lang == "en":
            print(" Fallback: MULTI → EN")

            try:
                retry_transcript = await self.deepgram_fn(audio)

                if retry_transcript and len(retry_transcript.strip()) > 3:
                    print(" Retry success (Deepgram)")
                    return retry_transcript, "en"
            except Exception as e:
                print(f" Deepgram retry failed: {e}")

        # ---------- FINAL OUTPUT ----------
        return transcript, detected_lang