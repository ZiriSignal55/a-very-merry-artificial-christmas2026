"""Reconstruct the producer-approved Voice 017 solo from exact approved PCM.
Requires Voice 007, 010 and 016 WAVs in the same directory.
No normalization, resampling, fades or other modifications.
"""
from pathlib import Path
import hashlib
import wave

BASE = Path(__file__).parent
SR = 48000
N = 2283360
INPUTS = ("chatling_voice_007_verse_1.wav", "chatling_voice_010_verse_2.wav", "chatling_voice_016_verse_3.wav")
EXPECTED_SHA256 = "bb717dff678e269e37a3c674cd00382fd712076de124c1931bd923610c275140"

def read(name):
    with wave.open(str(BASE / name), "rb") as w:
        assert (w.getframerate(), w.getsampwidth(), w.getnchannels(), w.getnframes(), w.getcomptype()) == (SR, 3, 1, N, "NONE")
        data = w.readframes(N)
    assert len(data) == N * 3
    return data

def main():
    output = (b"\0" * (SR * 3)).join(read(name) for name in INPUTS)
    path = BASE / "chatling_voice_017_complete.wav"
    # Do not overwrite an existing archival recording.
    if path.exists():
        with wave.open(str(path), "rb") as w:
            assert (w.getframerate(), w.getsampwidth(), w.getnchannels(), w.getcomptype()) == (SR, 3, 1, "NONE")
            assert w.readframes(w.getnframes()) == output, "Existing output differs"
    else:
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); w.writeframes(output)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"{path.name}: {len(output)//3} frames; {len(output)/(3*SR):.2f} s; SHA-256 {digest}")
    if digest != EXPECTED_SHA256:
        print("Hash differs from the archived approved WAV; do not label this as the exact approved binary without review.")

if __name__ == "__main__":
    main()
