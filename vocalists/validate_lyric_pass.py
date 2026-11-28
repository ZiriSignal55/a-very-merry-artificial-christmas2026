"""Validate an isolated lyric pass against its timing packet.
Usage: python vocalists/validate_lyric_pass.py path/to/voice.wav path/to/lyric_pass_001.json
Only numerical format/alignment/level QC; does not assess pitch or intelligibility.
"""
import argparse
import hashlib
import json
import math
import wave
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("packet", type=Path)
    args = p.parse_args()
    cfg = json.loads(args.packet.read_text())
    with wave.open(str(args.wav), "rb") as w:
        actual = (w.getframerate(), w.getsampwidth(), w.getnchannels(), w.getnframes(), w.getcomptype())
        expected = (cfg["sample_rate"], cfg["bit_depth"] // 8, cfg["channels"], cfg["total_samples"], "NONE")
        if actual != expected:
            raise SystemExit(f"FAIL: expected {expected}, got {actual}")
        data = w.readframes(w.getnframes())
    if len(data) != cfg["total_samples"] * 3:
        raise SystemExit("FAIL: truncated PCM")
    vals = [int.from_bytes(data[i:i+3], "little", signed=True) for i in range(0, len(data), 3)]
    peak = max(abs(v) for v in vals)
    clips = sum(v in (-8388608, 8388607) for v in vals)
    rms = math.sqrt(sum(v*v for v in vals) / len(vals))
    if not peak or clips:
        raise SystemExit(f"FAIL: peak={peak}, clipped samples={clips}")
    lead = cfg["initial_silence_samples"]
    tail = cfg["tail_samples"]
    # A dry test should keep leading/trailing buffers silent; room tails may ring.
    if any(vals[:lead]):
        raise SystemExit("FAIL: nonzero leading silence")
    print(json.dumps({"file": str(args.wav), "frames": len(vals), "seconds": len(vals)/cfg["sample_rate"],
                      "peak_dbfs": 20*math.log10(peak/8388608), "rms_dbfs": 20*math.log10(rms/8388608),
                      "clipped_samples": clips, "tail_is_silent": not any(vals[-tail:]),
                      "sha256": hashlib.sha256(args.wav.read_bytes()).hexdigest(),
                      "status": "PASS numerical QC only; listening approval required"}, indent=2))

if __name__ == "__main__":
    main()
