import math
import os
import struct
import subprocess
import sys
import tempfile
import wave

SAMPLE_RATE = 44100

# name -> (duration in seconds, frequencies in Hz, volume 0..1)
SOUNDS = {
    "move": (0.06, (880,), 0.4),
    "capture": (0.12, (220, 330), 0.6),
}

_paths = {}


def _generate(name):
    duration, freqs, volume = SOUNDS[name]
    n = int(SAMPLE_RATE * duration)
    frames = bytearray()
    for i in range(n):
        t = i / SAMPLE_RATE
        # Exponential decay so the tone sounds like a tap rather than a beep
        envelope = math.exp(-6 * i / n)
        sample = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
        frames += struct.pack("<h", int(sample * envelope * volume * 32767))

    path = os.path.join(tempfile.gettempdir(), f"python_chess_{name}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))
    return path


def play(name):
    try:
        if name not in _paths:
            _paths[name] = _generate(name)
        path = _paths[name]

        if sys.platform == "darwin":
            subprocess.Popen(["afplay", path])
        elif sys.platform == "win32":
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            subprocess.Popen(["aplay", "-q", path])
    except Exception:
        pass
