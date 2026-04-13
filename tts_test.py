import requests
import uuid
import os
import pygame
import time

text = "This is a test. You should clearly understand this sentence."

filename = f"{uuid.uuid4()}.wav"

r = requests.post(
    "https://api.deepgram.com/v1/speak"
    "?model=aura-asteria-en"
    "&encoding=linear16"
    "&container=wav",
    headers={
        "Authorization": f"Token {os.getenv('DEEPGRAM_API_KEY')}",
        "Content-Type": "application/json",
    },
    json={"text": text},
    timeout=10,
)

with open(filename, "wb") as f:
    f.write(r.content)

pygame.mixer.init(frequency=16000)
pygame.mixer.music.load(filename)
pygame.mixer.music.play()

while pygame.mixer.music.get_busy():
    time.sleep(0.1)

pygame.mixer.quit()
os.remove(filename)
