import os
import requests
import tempfile
import wave

class DeepgramSTT:
    def __init__(self, language="en"):
        self.api_key = os.getenv("DEEPGRAM_API_KEY")
        self.language = language
        self.url = "https://api.deepgram.com/v1/listen"

    def transcribe_audio(self, audio_bytes: bytes):
        """
        audio_bytes: raw WAV bytes recorded from mic
        returns: (text, confidence)
        """

        headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": "audio/wav"
        }

        params = {
            "language": self.language,
            "punctuate": "true",
            "model": "nova-2"
        }

        response = requests.post(
            self.url,
            headers=headers,
            params=params,
            data=audio_bytes
        )
        response.raise_for_status()

        data = response.json()

        try:
            transcript = data["results"]["channels"][0]["alternatives"][0]["transcript"]
            confidence = data["results"]["channels"][0]["alternatives"][0].get("confidence", 0.0)
        except Exception:
            transcript = ""
            confidence = 0.0

        return transcript, confidence
