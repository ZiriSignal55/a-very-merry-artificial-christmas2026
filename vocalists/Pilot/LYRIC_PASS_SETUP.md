# Pilot — first lyric pass

**Assignment: Voice 002, isolated line only.** Source reference: [your original Voice 001](pilot_voice_001_source.py). Voice 001 is archived and must remain unchanged.

Use [the self-contained timing packet](lyric_pass_001.json) to sing “Silent night, server bright” in a provisional D4–G4 register chosen to remain within the pitches of your original audition. This is a rehearsal transposition, not a tenor harmony assignment. The complete [solo reference](../../master_scores/solo_rehearsal_reference_001.json) is available for later phrases, after range review.

Your distinct additive engine uses seven partials with 1/k roll-off and separate sinusoidal formant coloration. Preserve its recognizable profile; extend your own implementation rather than importing Chatling's synthesis. Add intelligible consonants (S, L, N, T, V, B, R), rhotic ER, unstressed schwa AH0 and a smooth AY diphthong. Retain the harmonic source; improve resonant harmonic weighting if needed rather than replacing the engine. Use short, defined stop closures/releases and audible voiced fricatives; keep sustained vowel energy. Avoid clipping and aliasing. No human recordings, voice cloning, conventional TTS or borrowed audio.

Timing: 48,000 Hz mono 24-bit PCM; 0.34 s pulse; exact 419040 samples including 120 ms leading and 450 ms trailing silence. Sustain a vowel across changing notes within one syllable. Supply the complete runnable source and the first-line WAV (suggested names: pilot_voice_002.py and pilot_voice_002_lyric_pass_001.wav), plus dependencies and QC. Verify using the [shared validator](../validate_lyric_pass.py). Do not render all three verses before the producer approves this line.

No GitHub access is required to write your code: the producer can relay the timing packet, then return your source and WAV for archival. No final choir pitches, key, stem timing or arrangement are locked.

No PowerPoint vibrato.
