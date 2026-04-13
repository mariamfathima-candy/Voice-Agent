import os
import io
import wave
import asyncio
import requests
import numpy as np
from dotenv import load_dotenv

load_dotenv()


class DeepgramSTT:
    def __init__(self, language="en", model="nova-2", tier=None):
        self.api_key = os.getenv("DEEPGRAM_API_KEY")
        if not self.api_key:
            raise RuntimeError("DEEPGRAM_API_KEY not set")

        self.url = "https://api.deepgram.com/v1/listen"

        self.headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": "audio/wav"
        }

        self.sample_rate = 16000

        #SAFE LANGUAGE HANDLING
        self.language = language or "en"

        self.params = {
            "language": self.language,
            "punctuate": "true",
            "smart_format": "true",
        }

        if model:
            self.params["model"] = model
        if tier:
            self.params["tier"] = tier

        print(
            f"🧠 STT config → language={self.language}, "
            f"model={self.params.get('model')}, "
            f"tier={self.params.get('tier')}"
        )

    # ---------------- AUDIO UTILS ----------------

    def _numpy_to_wav_bytes(self, audio_np):
        audio_np = np.array(audio_np)

        # Convert stereo → mono
        if len(audio_np.shape) > 1:
            audio_np = audio_np.mean(axis=1)

        # Normalize + convert to int16
        if audio_np.dtype != np.int16:
            audio_np = np.clip(audio_np, -1, 1)
            audio_np = (audio_np * 32767).astype(np.int16)

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_np.tobytes())

        return buffer.getvalue()

    # ---------------- TEXT CLEANING ----------------

    def _clean_transcript(self, text):
        if not text:
            return ""

        text = text.strip()

        # Remove single-letter noise (common in bad STT)
        words = text.split()
        if len(words) > 3:
            long_words = [w for w in words if len(w) > 1]
            if len(long_words) >= len(words) * 0.6:
                text = " ".join(long_words)

        return text

    # ---------------- STT CORE ----------------

    def _sync_transcribe(self, audio_np):
        try:
            audio_np = np.array(audio_np)
        except:
            return "", None

        avg_volume = np.abs(audio_np).mean()
        print("🔊 Avg volume:", avg_volume)

        # 🔇 Silence check
        if avg_volume < 10:
            return "", None

        wav_bytes = self._numpy_to_wav_bytes(audio_np)

        try:
            response = requests.post(
                self.url,
                headers=self.headers,
                params=self.params,
                data=wav_bytes,
                timeout=10
            )
        except Exception as e:
            print("❌ Deepgram request failed:", e)
            return "", None

        if response.status_code != 200:
            print("❌ Deepgram error:", response.text)
            return "", None

        result = response.json()

        try:
            text = (
                result["results"]["channels"][0]
                ["alternatives"][0]["transcript"]
            ).strip()
        except Exception:
            text = ""

        # CLEAN TEXT
        text = self._clean_transcript(text)

        print("📝 STT TEXT:", repr(text))

        # EXTRA SAFETY: reject garbage
        if len(text) < 2:
            return "", result

        return text, result

    async def transcribe_audio(self, audio_np):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._sync_transcribe,
            audio_np
        )