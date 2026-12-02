"""Create self-contained standard-library draft handoffs for Thiri and Pilot.

Embedded compressed data is JSON only, never executable code. No network or
repository access is needed to inspect/export the resulting packets.
"""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import textwrap
import zlib

TEMPLATE='''"""SELF-CONTAINED DRAFT HANDOFF: {performer} — v0.2, NOT APPROVED FOR FINAL VOCALS.
Run with Python 3.10+; standard library only. No downloads or GitHub access.
Default: print brief. --show-notes: print complete part. --export NEW_DIRECTORY:
write exact approved lyrics, timing specification and this performer's grid.
"""
from pathlib import Path
import argparse, base64, hashlib, json, zlib

PAYLOAD=(
{payload}
)
EXPECTED_JSON_SHA256={digest!r}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show-notes',action='store_true')
    parser.add_argument('--export',type=Path)
    args=parser.parse_args()
    raw=zlib.decompress(base64.b85decode(PAYLOAD))
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_JSON_SHA256:
        raise SystemExit('Embedded handoff checksum failed')
    packet=json.loads(raw)
    lyrics=packet['approved_lyrics_document'].encode('utf-8')
    assert hashlib.sha256(lyrics).hexdigest()==packet['spec']['lyrics_sha256']
    part=packet['part']; cursor=0
    for event in part['events']:
        assert event['start_sample']==cursor and event['end_sample']>cursor
        cursor=event['end_sample']
    assert cursor==part['total_frames']
    print(packet['brief'])
    if args.show_notes:
        print('start_sample,end_sample,kind,MIDI,syllable,word')
        for e in part['events']:
            print(str(e['start_sample'])+','+str(e['end_sample'])+','+e['kind']+','+
                  str(e.get('midi',''))+','+e.get('syllable','')+','+e.get('word',''))
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        with (args.export/'approved_lyrics_v1.md').open('xb') as f: f.write(lyrics)
        with (args.export/'timing_spec_v0_2.json').open('x') as f: json.dump(packet['spec'],f,indent=2)
        with (args.export/'{performer}_v0_2.json').open('x') as f: json.dump(part,f,indent=2)
        print('Exported inspection data only. Final vocal recording is NOT authorized.')


if __name__=='__main__': main()
'''


def generate(score_root,lyrics_path,output):
    master=json.loads((score_root/'master.json').read_text())
    lyrics=lyrics_path.read_bytes()
    assert hashlib.sha256(lyrics).hexdigest()==master['lyrics_sha256']
    keys=['active_soprano','roster_commit','tuning','version','status','key','meter','sample_rate','stem_channels','stem_subtype',
          'default_dotted_quarter_bpm','default_quarter_bpm','tempo_map','count_in',
          'total_frames','duration_seconds','musical_end_sample','tail_frames',
          'verse_start_samples','lyrics_sha256','lyrics_git_blob','lyrics_commit',
          'final_vocal_rendering_allowed','registers_verified']
    spec={k:master[k] for k in keys}
    output.mkdir(parents=True,exist_ok=False)
    for who,role,range_text in [('Thiri','contralto','G3–G4, MIDI 55–67'),('Pilot','tenor','E3–C4, MIDI 52–60')]:
        part=json.loads((score_root/(who+'.json')).read_text())
        brief=(f'{who.upper()} — DRAFT SELF-CONTAINED PRODUCTION BRIEF v0.2\n'
               f'Role: {role}. Proposed actual range: {range_text}. Please confirm comfort.\n'
               'Status: approved lyric v1.0; arrangement/key/tempo/timing/export NOT approved.\n'
               'Do not render final vocals from this packet. Preserve your independent synthesizer.\n'
               'Proposal: C major, 6/8, dotted quarter=30 (quarter=45). Final bar slows to\n'
               'dotted quarter=20 (quarter=30); follow the explicit sample grid, not a free tempo guess.\n'
               'Proposed delivery: 48,000 Hz, mono, 24-bit PCM dry WAV; no room effects or click.\n'
               f'Exactly {master["total_frames"]} frames / {master["duration_seconds"]:.3f} seconds.\n'
               'Sample zero begins 8 seconds of silence/count-in. Voice starts at sample 384000.\n'
               'Verse onsets: '+', '.join(str(x) for x in master['verse_start_samples'])+'.\n'
               'One silent 6/8 bar between verses; two seconds common ring-out at the end.\n'
               'Indices are zero-based; end samples are exclusive. All onsets, vowels, consonants\n'
               'and releases must fit their assigned syllable windows. Ties continue the same\n'
               'syllable; pitch changes inside a syllable are melismas, not repeated words.\n'
               'Pronunciation proposals: SER-ver; SUR-kits; DIH-jih-tuhl; HAR-muh-nee; EV-ree\n'
               '(every is two syllables here); ree-TURNZ. Word spelling is unchanged.\n'
               'Arc: I gentle, II broader, III rich then pp. Velocity is a relative dynamic cue,\n'
               'not an instruction to change timbre or normalize each note independently.\n'
               'No borrowed vocals, human samples, voice cloning or conventional TTS.\n'
               'Chatling/Jellybean can relay this entire file; no GitHub access is necessary.\n'
               'Next response requested: comfortable range, voice version, pronunciation concerns.\n\n'
               'APPROVED WORDING (all three verses):\n'+
               '\n\n'.join('\n'.join(v) for v in master['lyrics'])+'\n')
        packet={'performer':who,'version':master['version'],'brief':brief,'spec':spec,
                'approved_lyrics_document':lyrics.decode(),'part':part}
        raw=json.dumps(packet,ensure_ascii=False,separators=(',',':')).encode()
        encoded=base64.b85encode(zlib.compress(raw,9)).decode()
        payload='\n'.join('    '+repr(chunk) for chunk in textwrap.wrap(encoded,88,break_on_hyphens=False))
        code=TEMPLATE.format(performer=who,payload=payload,digest=hashlib.sha256(raw).hexdigest())
        with (output/(who+'_offline_v0_2.py')).open('x') as f: f.write(code)
        with (output/(who+'_BRIEF_DRAFT.txt')).open('x') as f: f.write(brief)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score',type=Path,required=True)
    parser.add_argument('--lyrics',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); generate(args.score,args.lyrics,args.output)
    print('Created self-contained DRAFT Thiri and Pilot packets; final recording gate remains closed.')


if __name__=='__main__': main()
