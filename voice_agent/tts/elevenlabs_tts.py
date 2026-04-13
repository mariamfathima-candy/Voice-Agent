import os
import uuid
import requests
import pygame
import asyncio

ELEVEN_API_KEY = os.getenv("ELEVENLABS_API_KEY")
assert ELEVEN_API_KEY, "❌ ELEVENLABS_API_KEY not found"

VOICE_ID = "EXAVITQu4vr4xnSDxMaL"

AUDIO_DIR = "audio_cache"
os.makedirs(AUDIO_DIR, exist_ok=True)


async def speak_elevenlabs(text: str):
    print("[TTS] ElevenLabs")

    filename = os.path.join(
        AUDIO_DIR,
        f"{uuid.uuid4()}.mp3"
    )

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"

    headers = {
        "xi-api-key": ELEVEN_API_KEY,
        "Content-Type": "application/json",
        "accept": "audio/mpeg"
    }

    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.6,
            "similarity_boost": 0.8
        }
    }

    loop = asyncio.get_event_loop()

    def request():
        return requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=10
        )

    response = await loop.run_in_executor(None, request)

    if response.status_code != 200:
        print("❌ ElevenLabs TTS error:", response.text)
        return

    with open(filename, "wb") as f:
        f.write(response.content)

    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.05)

    pygame.mixer.quit()
    os.remove(filename)
