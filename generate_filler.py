import requests
import os
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("DEEPGRAM_API_KEY")
assert API_KEY, "❌ DEEPGRAM_API_KEY not found in .env"

# Create cache directory
os.makedirs("audio_cache", exist_ok=True)

# Filler phrases to generate
FILLERS = {
    "okay": "Okay.",
    "alright": "Alright.",
    "i_see": "I see.",
    "got_it": "Got it.",
    "sure": "Sure.",
    "hmm" : "Hmm."
}

print("🎧 Generating filler audio files...")

for name, text in FILLERS.items():
    print(f" → Generating {name}.wav")

    r = requests.post(
        "https://api.deepgram.com/v1/speak"
        "?model=aura-asteria-en"
        "&encoding=linear16"
        "&container=wav",
        headers={
            "Authorization": f"Token {API_KEY}",
            "Content-Type": "application/json"
        },
        json={"text": text},
        timeout=10
    )

    if r.status_code != 200:
        print(f" ❌ Failed to generate {name}.wav:", r.text)
        continue

    with open(f"audio_cache/{name}.wav", "wb") as f:
        f.write(r.content)

    print(f" ✅ Saved audio_cache/{name}.wav")

print("\n🎉 All fillers generated successfully.")
