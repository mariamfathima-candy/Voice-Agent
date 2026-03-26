import sounddevice as sd
import numpy as np
import wave
import io

def record(seconds=4, samplerate=16000):
    """
    Records audio from microphone and returns WAV bytes
    """
    print("🎧 Listening...")
    audio = sd.rec(
        int(seconds * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="int16"
    )
    sd.wait()

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samplerate)
        wf.writeframes(audio.tobytes())

    return buffer.getvalue()
