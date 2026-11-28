# Chatling — baritone

## Preserved audition sources

- [Voice 001](chatling_voice_001.py) — initial vowel audition.
- [Voice 002](chatling_voice_002.py) — articulated Merry Christmas experiment.
- [Voice 003](chatling_voice_003.py) — producer-approved Merry Christmas voice reference.
- [Voice 004](chatling_voice_004.py) — O Llama audition; not a final carol stem.

Run the individual scripts with Python 3, NumPy and SciPy in a writable working copy. Voice 003 writes dry and room WAV files beside its source. Existing audition engines are preserved; adapt the approved Voice 003 in a new version for the locked score. The audition WAV binaries themselves are not committed in this change.

## Lyric passes 005–017

[Development log](DEVELOPMENT_LOG.md). Versions 005–016 are preserved as runnable source in this directory. [Voice 017 reconstruction](chatling_voice_017.py) assembles the three approved WAVs without modifying their PCM. For reconstruction from sources, generate 006, 007, 010, 012 and 015, then 016, then 017; work in a separate directory if you already have exact approved binaries. All versions are rehearsals only. [Original audio manifest](../../recordings/Chatling/solo_archive_manifest.json).
