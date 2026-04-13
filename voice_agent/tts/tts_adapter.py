import os
import requests
import asyncio
from dotenv import load_dotenv
from voice_agent.tts.elevenlabs_tts import speak_elevenlabs

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
assert DEEPGRAM_API_KEY, "DEEPGRAM_API_KEY not found"


class TTSAdapter:
    def __init__(self):
        # Languages we EXPECT ElevenLabs to handle well
        self.SUPPORTED_NON_EN_LANGS = {
            "hi", "ta", "te", "kn", "ml", "bn",  # existing
            "es", "fr", "de",                    # strong global
            "ja", "ko"                           # may vary but allowed
        }

    async def synthesize(self, text, language):
        """
        Input:
          - text (str)
          - language (None | 'auto' | 'en' | etc.)
        Output:
          - Plays audio (side effect)
        """

        # RULE 1: Opening / language menu
        if language is None or language == "auto":
            await self._speak_deepgram(text)
            return

        # RULE 2: English
        if language == "en":
            await self._speak_deepgram(text)
            return

        # RULE 3: Non-English (SAFE HANDLING)
        if language in self.SUPPORTED_NON_EN_LANGS:
            print(f"[TTS] ElevenLabs ({language})")
            try:
                await speak_elevenlabs(text)
                return
            except Exception as e:
                print(f" ElevenLabs failed ({language}):", e)

        #  FINAL FALLBACK (VERY IMPORTANT)
        print(" TTS fallback → English (Deepgram)")
        await self._speak_deepgram(text)

    async def _speak_deepgram(self, text):
        print("[TTS] Deepgram")

        url = (
            "https://api.deepgram.com/v1/speak"
            "?model=aura-asteria-en"
            "&encoding=linear16"
            "&container=wav"
        )

        loop = asyncio.get_event_loop()

        def request():
            return requests.post(
                url,
                headers={
                    "Authorization": f"Token {DEEPGRAM_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={"text": text},
                timeout=10
            )

        response = await loop.run_in_executor(None, request)

        if response.status_code != 200:
            print("Deepgram TTS error:", response.text)
            return

        filename = "audio_cache/deepgram_temp.wav"
        os.makedirs("audio_cache", exist_ok=True)

        with open(filename, "wb") as f:
            f.write(response.content)

        import pygame
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.05)

        pygame.mixer.quit()

        try:
            os.remove(filename)
        except:
            pass