import os
import asyncio
import sounddevice as sd
from deepgram import Deepgram

SAMPLE_RATE = 16000


class StreamingSTT:
    def __init__(self, api_key, language="en"):
        self.api_key = api_key
        self.language = language

        self._done = None
        self.transcript = None

        # 🔥 NEW: keep reference for cleanup
        self.socket = None

    async def listen_once(self, timeout=8):
        self.transcript = None
        self._done = asyncio.Event()

        dg = Deepgram(self.api_key)

        # 🔥 store socket
        self.socket = await dg.transcription.live({
            "model": "nova-2",
            "language": self.language,
            "punctuate": True,
            "encoding": "linear16",
            "sample_rate": SAMPLE_RATE,
            "channels": 1,

            # 🔥 tuned params
            "endpointing": 1200,
            "interim_results": True,
        })

        def on_message(msg):
            try:
                if msg.get("is_final"):
                    text = msg["channel"]["alternatives"][0]["transcript"].strip()

                    # ❗ ignore very short / noise
                    if len(text.split()) < 2:
                        return

                    self.transcript = text
                    self._done.set()
            except Exception:
                pass

        self.socket.register_handler(
            self.socket.event.TRANSCRIPT_RECEIVED,
            on_message
        )

        def audio_callback(indata, frames, time, status):
            try:
                # 🔥 prevent sending after close
                if self.socket:
                    self.socket.send(indata.tobytes())
            except Exception:
                pass

        try:
            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="int16",
                callback=audio_callback,
            ):
                await asyncio.wait_for(self._done.wait(), timeout=timeout)

                # 🔥 allow trailing speech to flush
                await asyncio.sleep(0.35)

        except asyncio.TimeoutError:
            pass

        finally:
            try:
                if self.socket:
                    await self.socket.finish()
                    await asyncio.sleep(0.2)
            except Exception:
                pass

        return self.transcript

    # 🔥 CRITICAL FIX: for controller cleanup
    async def close(self):
        try:
            if self.socket:
                await self.socket.finish()
        except Exception:
            pass

        self.socket = None