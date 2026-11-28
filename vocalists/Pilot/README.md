# Pilot — tenor

## Voice 001 — original audition

[Source code](pilot_voice_001_source.py), supplied directly by Pilot via the executive producer on November 27, 2026. Preserved as provided, with blank-line whitespace normalized; no synthesis parameters or logic changed. Original binary/source download was not supplied, so byte-for-byte identity with that download is unverified.

- Additive harmonic synthesis, seven partials; separate sinusoidal formant coloration.
- C4, D4, E4, G4; durations 0.6, 0.6, 0.6, 1.2 seconds.
- 48 kHz, 24-bit PCM, mono WAV; 3 seconds; peak target 0.8.
- Deterministic; no consonant generation, vibrato, human samples, voice cloning or TTS.
- Python 3, NumPy and SciPy required as written (SciPy import is unused); wave is in the standard library.

Run from a writable working directory: `python pilot_voice_001_source.py`. Output: `pilot_voice_001.wav`. Original WAV not yet supplied to the repository.

## Voice 002

Concept only, not implemented or rendered according to Pilot. Proposed consonants, vowel interpolation, vibrato, phrasing and anti-aliasing. Preserve Voice 001 and develop a separately versioned implementation. Await approved shared score for final stems.

No PowerPoint vibrato.

## First lyric pass assignment

[Individual setup](LYRIC_PASS_SETUP.md) · [Standalone timing packet](lyric_pass_001.json). Voice 002 is still to be implemented by Pilot; no new Pilot audio is claimed here.
