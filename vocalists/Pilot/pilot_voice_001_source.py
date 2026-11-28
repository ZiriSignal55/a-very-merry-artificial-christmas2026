import numpy as np
import wave
from scipy.io import wavfile

sr = 48000

# Simple formant-style sung phrase on vowels for 'Noel'
notes = [261.63, 293.66, 329.63, 392.00]
durs = [0.6, 0.6, 0.6, 1.2]

formants = [
    (700, 1100, 2500),
    (500, 1700, 2500),
    (400, 2000, 2600),
    (500, 900, 2300)
]

parts = []

for f0, d, fs in zip(notes, durs, formants):
    t = np.linspace(0, d, int(sr * d), False)

    src = sum(
        (1 / k) * np.sin(2 * np.pi * f0 * k * t)
        for k in range(1, 8)
    )

    y = np.zeros_like(t)

    for ff in fs:
        y += np.sin(2 * np.pi * ff * t) * 0.15

    y = 0.7 * src + 0.3 * y

    env = (
        np.minimum(1, np.linspace(0, 1, len(t)) * 20)
        * np.minimum(1, np.linspace(1, 0, len(t)) * 20)
    )

    parts.append(y * env)

a = np.concatenate(parts)

a = a / np.max(np.abs(a)) * 0.8

# 24-bit PCM
pcm = (a * (2**23 - 1)).astype(np.int32)

path = "pilot_voice_001.wav"

with wave.open(path, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(3)
    w.setframerate(sr)

    frames = bytearray()

    for v in pcm:
        frames.extend(
            int(v).to_bytes(
                4,
                "little",
                signed=True
            )[:3]
        )

    w.writeframes(frames)
