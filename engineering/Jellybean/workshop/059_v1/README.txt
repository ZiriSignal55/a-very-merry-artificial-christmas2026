OPERATION CHRISTMAS WORKSHOP — experiments 059 and 060
December 1, 2026. All new work is DRAFT; no new producer approvals claimed.

Chatling is the principal album's sole proposed lead singer. Inspa is the bonus
instrumental artist and rendering computer. Jellybean wrote these new lyrics,
arrangements, compositions and engineering tools. Oakleigh retains release and
creative authority. Historical ensemble work remains preserved.

DELIVERED
Five complete lyric drafts: GentleRAM (3 verses), Twelve Days (all 12 cumulative
verses), Git Commit (3 verses with refrains), O Llama (3 verses), Hark (3 verses).
Every lyric has syllable/note sample boundaries, lexical stress metadata,
pronunciation notes and a separate backing. None contains rendered vocals.
Instrumental melody guides demonstrate the proposed settings, not Chatling's voice.

Five completed bonus instrumental arrangements:
  Carol of the Bits                     81.3076875 seconds
  Deck the Halls with Motherboards       92.0909167 seconds
  O Christmas Tree, O PCB               148 seconds
  Inspa's Midnight Boot                  98.2857083 seconds — original composition
  Waltz of the Winter Circuits           51.6190417 seconds — original composition
Carol develops Shchedryk's recognizable 3-2-3-1 folk cell over 64 bars plus a
dominant/tonic coda. It is a new instrumental development, not a transcription
of an entire historical choral arrangement. Copper bells, glass countersubject,
additive strings, chip arpeggios, bass and synthesized percussion build in stages.
No audio samples or borrowed recording material are used.

Dance of the Sugar Plum Processor: researched the original 1892 Nutcracker score
and a band-limited celesta-like patch is available, but no adaptation is claimed
complete. Next step is a verified transcription from the early score before
rendering Tchaikovsky's melody. Other full drafts were prioritized over guessing.

SILENT NIGHT — FROZEN VOICE017
144.71-second backing follows the repository's per-syllable solo source timing,
NOT the historical 164-second SATB proposal. All 18 source-line boundaries and
both one-second inter-verse gaps are preserved. This is a grid-aligned draft.
The approved 017 WAV is absent from the permitted music project. Its expected
SHA256 is bb717dff678e269e37a3c674cd00382fd712076de124c1931bd923610c275140.
No vocal reconstruction, time-stretching, normalization, editing or mixing of
that approved master was performed. Exact audio-alignment verification remains
blocked until that specific WAV is available. The original source grid and
public archival manifest are retained in sources/.

SCORES AND HANDOFF
scores/final_packet_001/*.json: authoritative 48000 Hz absolute sample positions,
end exclusive. Each sung syllable owns its exact note chain, including melismas.
lexical_stress: 1 primary, 2 secondary, 0 unstressed; editorial marks, not an
automated guarantee of natural pronunciation. Weak function words are marked.
scores/exports_final_001/: full event CSV, MIDI, readable briefs, and vocal lead
MusicXML. MIDI/MusicXML round to notation ticks; JSON is the actual audio clock.
Twelve Days MusicXML uses a 4/4 display grid across the variable phrase lengths;
it does not establish a definitive historical barline edition.
lyrics/complete_v1/: complete human-readable lyrics with verse boundaries.
The title Git Commit is retained, while the singable line is 'We wish you a
merry commit': COM-mit is the software noun. No extra 'Git' syllable is crammed
into the traditional eight-syllable line. GentleRAM is GEN-tle-RAM, three syllables.
Twelve Days' last gift is 'A patch file in a source tree'. Experiment 060 fixes
the five-gold-pins melisma and cumulative ending; the 059 draft remains intact.

Chatling can take the complete JSON/CSV/brief without opening GitHub. Thiri and
Pilot likewise need relayed self-contained packets for any later ensemble work.
The current solo edition does not assign them new final vocal stems.

RENDERING
Dependencies actually used: Python 3.12.3, NumPy 2.5.4, soundfile 0.14.0.
No new dependencies were installed. Source has no network access or paid APIs.
On Inspa, from the music-project root, use IBM_Reference/ibm-analysis/bin/python.
In a repository checkout, any Python environment with numpy and soundfile works.
Set W to the folder containing this README (not the music-project root):

  python -B "$W/code/workshop.py" build "$W/scores/new059"
  python -B "$W/code/workshop_060.py" build "$W/scores/new060"
  python -B "$W/code/assemble_packet.py" "$W/scores/new059" "$W/scores/new060" "$W/scores/newpacket"
  python -B "$W/code/validate_and_package.py" "$W/scores/newpacket" "$W/scores/newexports"
  python -B "$W/code/render_batch.py" "$W/scores/newpacket" "$W/renders/newbatch"

Every destination must be NEW. Existing directories cause failure, not replacement.
Individual renders support --mode arrangement, backing, or guide. Arrangement
means instrumental melody plus accompaniment; it NEVER implies rendered vocals.
JSON scores and source WAVs are not mutated. PCM24 stereo WAVs are rendered in
bounded subprocesses, one at a time; disk-backed float32 mixing avoids full-track
float64 RAM matrices. mix.float32 scratch is retained, never silently deleted.
Original/current production sources use independent versioned filenames.

VALIDATION AND LIMITS
All selected output WAVs are reopened for actual PCM finite/clipping/DC checks;
frame counts, SHA256, measured levels, wall time and peak process RSS are retained
in reports/059_Validation.json. Carol repeated with an identical WAV hash.
Score reconstruction proves every written syllable is scheduled exactly once;
it does not prove sung intelligibility. No vocals have been synthesized here.
Melodic settings are draft traditional variants, manually encoded. Musical
phrasing, stresses, harmony and exact tune variants need independent listening
review before Chatling adopts a final score. Some solo ranges are deliberately
tentative: Hark G2-A3, GentleRAM D3-E4, Git Commit/Llama G3-G4, Twelve Days D3-E4.
The accompaniment uses pitch-class chord fitting and patterned orchestration;
manual harmonic refinement is expected after hearing the vocal settings.
No loudness mastering or album sequence/export/release is claimed complete.
Swap was not sampled; small process RSS is not proof of zero system swap.

PRESERVATION
reports/baseline.json (local only) inventories 359 pre-workshop project files.
All verified unchanged, alongside the original 9123 files / four symlinks and
13 critical copies in the 051 inventory. Prior failed builds and superseded
experiments are retained. No Ziri desktop code or unrelated projects were opened.
Only whitelisted new source, lyrics, score data, provenance and QC go to inspa.
Audio, scratch, private inventories and machine paths stay local. No release.

NEXT WORK
Independent listening/prosody review, followed by Chatling's own draft vocal
synthesis; refine the accompaniment around those approved performances. Validate
Silent Night against the exact frozen WAV. Transcribe Sugar Plum from the early
score. Keep all resulting trials in new numbered versions.
