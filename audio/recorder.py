import sounddevice as sd
import numpy as np

SAMPLE_RATE = 16000

def record(seconds=3):
    print("🎙️ Recording...")
    audio = sd.rec(
        int(seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )
    sd.wait()
    return audio.flatten()
