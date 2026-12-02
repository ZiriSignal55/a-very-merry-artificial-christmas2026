JELLYBEAN ARRANGEMENT TOOLS — DRAFT v0.1

Run from the repository root. These tools do not synthesize vocals.
Score generation and checking: Python standard library only.
Instrumental guide only: NumPy (tested with 2.5.4); no voice/TTS/sample dependency.
Do not install packages into an established environment without its owner's approval.

Rebuild into a fresh directory:
python3 -B engineering/Jellybean/arrangements/v0.1/build_score.py --lyrics lyrics/silent-night-server-bright-v1.md --output build/score-v0.1

Check the committed proposal:
python3 -B engineering/Jellybean/arrangements/v0.1/check_score.py --score master_scores/silent-night-server-bright-v0.1 --lyrics lyrics/silent-night-server-bright-v1.md

Regenerate self-contained Thiri/Pilot DRAFT packets into a fresh directory:
python3 -B engineering/Jellybean/arrangements/v0.1/make_relay.py --score master_scores/silent-night-server-bright-v0.1 --lyrics lyrics/silent-night-server-bright-v1.md --output build/relay-v0.1

Optional INSTRUMENTAL guide, never vocal stems:
python3 -B engineering/Jellybean/arrangements/v0.1/render_guide.py --score master_scores/silent-night-server-bright-v0.1 --output build/instrumental-v0.1

Offline recipient (no GitHub, dependencies or network):
python3 Thiri_offline_v0_1.py
python3 Thiri_offline_v0_1.py --show-notes
python3 Thiri_offline_v0_1.py --export NEW_FOLDER
Use the corresponding Pilot_offline_v0_1.py for Pilot.

A proposed range is not a confirmed usable register. Do not render final vocals
from this draft. Preserve independent voice sources and use future version numbers
for revisions. The producer must approve the master arrangement and specifications.

Read PRODUCTION_LOG.md and announcements before starting work. This contribution
adds only draft arrangement artifacts; it does not update approval checkboxes,
change canonical lyrics, publish audio or impersonate any independent singer.
