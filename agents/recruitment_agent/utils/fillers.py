import os
import random
import time
import threading
import pygame

FILLER_DIR = "audio/fillers"

FILLER_FILES = [
    "ack_1.wav",
    "ack_2.wav",
    "ack_3.wav",
    "ack_4.wav",
]

# prevent spam / overlap
_MIN_GAP = 2.5
_last_played = 0
_lock = threading.Lock()


def _init_mixer():
    if not pygame.mixer.get_init():
        pygame.mixer.init(
            frequency=16000,
            channels=1,
            buffer=512,   # low latency
        )


def _play():
    global _last_played

    with _lock:
        now = time.time()
        if now - _last_played < _MIN_GAP:
            return

        _last_played = now

        _init_mixer()

        path = os.path.join(FILLER_DIR, random.choice(FILLER_FILES))
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
        except Exception:
            pass  # fillers must NEVER crash the agent


def play_ack_non_blocking():
    """
    Fire-and-forget acknowledgement filler.
    Safe to call inside streaming loops.
    """
    threading.Thread(target=_play, daemon=True).start()
