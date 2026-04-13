import sounddevice as sd
import numpy as np

class AudioPlayer:
    def __init__(self, sample_rate=24000):
        self.sample_rate = sample_rate

    def play(self, pcm_bytes: bytes):
        if not pcm_bytes:
            return

        audio = np.frombuffer(pcm_bytes, dtype=np.int16)
        sd.play(audio, samplerate=self.sample_rate)
        sd.wait()
