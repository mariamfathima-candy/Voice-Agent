import os
import asyncio
import sounddevice as sd
from dotenv import load_dotenv
from deepgram import Deepgram

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
SAMPLE_RATE = 16000


class DeepgramStreamingSTT:
    def __init__(self, language="en"):
        self.language = language

    async def listen(self):
        dg = Deepgram(DEEPGRAM_API_KEY)

        transcript = None
        done = asyncio.Event()

        print(f" STT config → language={self.language}, model=nova-2")

        socket = await dg.transcription.live(
            {
                "model": "nova-2",
                "language": self.language,
                "punctuate": True,
                "encoding": "linear16",
                "sample_rate": SAMPLE_RATE,
                "channels": 1,
                "endpointing": 300,
            }
        )

        # ---------- HANDLE TRANSCRIPTS ----------
        def on_message(msg):
            nonlocal transcript

            if msg.get("is_final"):
                text = msg["channel"]["alternatives"][0]["transcript"]

                if text.strip():
                    print(" Streaming STT:", text)
                    transcript = text
                    done.set()

        socket.register_handler(socket.event.TRANSCRIPT_RECEIVED, on_message)

        # ---------- AUDIO STREAM ----------
        def audio_callback(indata, frames, time, status):
            if status:
                print(" Audio status:", status)
            socket.send(indata.tobytes())

        print(" Listening... Speak now")

        try:
            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="int16",
                callback=audio_callback,
            ):
                await done.wait()

        except Exception as e:
            print(f" Audio stream error: {e}")

        finally:
            try:
                await socket.finish()
            except Exception as e:
                print(f" Socket close error: {e}")

        return transcript or ""