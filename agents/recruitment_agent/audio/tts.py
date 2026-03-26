import uuid
import os
import requests
import pygame
import time

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

def speak_audio(text: str):
    if not text:
        return

    filename = f"{uuid.uuid4()}.mp3"

    r = requests.post(
        "https://api.deepgram.com/v1/speak?model=aura-asteria-en",
        headers={
            "Authorization": f"Token {DEEPGRAM_API_KEY}",
            "Content-Type": "application/json"
        },
        json={"text": text}
    )
    r.raise_for_status()

    with open(filename, "wb") as f:
        f.write(r.content)

    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        time.sleep(0.05)

    pygame.mixer.quit()
    os.remove(filename)

def deepgram_tts_to_file(
    text: str,
    output_path: str,
    model: str = "aura-asteria-en"
):
    """
    Generate speech using Deepgram Speak API and save as WAV.
    """

    if not DEEPGRAM_API_KEY:
        raise RuntimeError("DEEPGRAM_API_KEY not set")

    # ✅ model, encoding, container go in QUERY PARAMS
    url = (
        "https://api.deepgram.com/v1/speak"
        f"?model={model}&encoding=linear16&container=wav"
    )

    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "application/json",
    }

    # ✅ JSON BODY MUST CONTAIN ONLY ONE FIELD
    payload = {
        "text": text
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code != 200:
        raise RuntimeError(
            f"Deepgram TTS failed: {response.status_code} {response.text}"
        )

    with open(output_path, "wb") as f:
        f.write(response.content)