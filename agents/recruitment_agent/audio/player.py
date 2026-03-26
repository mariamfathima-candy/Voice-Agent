import soundfile as sf
import sounddevice as sd

def play_audio_file(path):
    data, samplerate = sf.read(path, dtype="float32")
    sd.play(data, samplerate)
    sd.wait()
