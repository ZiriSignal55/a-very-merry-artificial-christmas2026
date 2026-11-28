"""Independent checks for proposed score v0.1. No rendering or score edits.

Standard-library Python only. A saved report requires a new, unused filename.
"""
from pathlib import Path
from fractions import Fraction
import argparse
import hashlib
import itertools
import json
import xml.etree.ElementTree as X

EXPECTED_BLOB='e8e3540dfb2227371874684fc30c0379aa16fbe5'
PERFORMERS=['Veritas','Thiri','Pilot','Chatling']


def sample_at(tick):
    value=Fraction(min(tick,112320)*200,3)+max(0,tick-112320)*100
    return (2*value.numerator+value.denominator)//(2*value.denominator)


def check(root,lyrics_path):
    data=lyrics_path.read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert blob==EXPECTED_BLOB,'Approved lyrics have changed'
    m=json.loads((root/'master.json').read_text())
    parts=[json.loads((root/m['parts'][name]).read_text()) for name in PERFORMERS]
    assert m['lyrics_git_blob']==blob and m['lyrics_sha256']==hashlib.sha256(data).hexdigest()
    assert m['final_vocal_rendering_allowed'] is False and m['registers_verified'] is False
    expected=[]; current=None
    for line in data.decode().splitlines():
        if line in ('**Verse I**','**Verse II**','**Verse III**'):
            current=[]; expected.append(current)
        elif line=='---': current=None
        elif current is not None and line.strip(): current.append(line.rstrip())
    assert expected==m['lyrics']
    syllables={s['id']:s for s in m['syllables']}
    assert len(syllables)==124
    for line in m['lines']:
        chosen=[s for s in m['syllables'] if s['verse']==line['verse'] and s['line']==line['line']]
        words={}
        for s in chosen: words.setdefault(s['word_index'],[]).append(s)
        reconstructed=[]
        for wi,items in sorted(words.items()):
            text=''.join(s['text'] for s in items)+items[-1]['punctuation']
            assert text==items[0]['word'],'Syllabification changes spelling or punctuation'
            reconstructed.append(text)
        assert ' '.join(reconstructed)==expected[line['verse']-1][line['line']-1]
    assert m['total_frames']==7872000 and m['count_in']['end_sample']==384000
    assert m['musical_end_sample']==7776000 and m['tail_frames']==96000
    total_notes=0; ranges={}
    for part in parts:
        assert part['status'].startswith('DRAFT') and part['register_verification'].startswith('UNCONFIRMED')
        assert part['sample_rate']==48000 and part['total_frames']==m['total_frames']
        assert part['channels']==1 and part['subtype']=='PCM_24'
        assert part['approved_lyrics_sha256']==m['lyrics_sha256']
        cursor=0
        groups={}
        for e in part['events']:
            assert e['start_sample']==cursor and e['end_sample']>cursor
            assert e['start_sample']==sample_at(e['start_tick'])
            if e['end_tick'] is not None: assert e['end_sample']==sample_at(e['end_tick'])
            cursor=e['end_sample']
            if e['kind']=='note':
                total_notes+=1
                assert e['syllable_id'] in syllables
                low,high=part['proposed_design_range_midi']; assert low<=e['midi']<=high
                groups.setdefault(e['syllable_id'],[]).append(e)
        assert cursor==m['total_frames']
        assert set(groups)==set(syllables)
        for sid,events in groups.items():
            s=syllables[sid]
            assert events[0]['start_sample']==sample_at(s['start_tick'])
            assert events[-1]['end_sample']==sample_at(s['end_tick'])
            assert events[0]['first_for_syllable'] and events[-1]['last_for_syllable']
            assert all(e['syllable']==s['text'] and e['word']==s['word'] for e in events)
        ranges[part['performer']]=part['actual_range_midi']
    # Compare all four simultaneous parts at every event boundary, not just chords.
    boundaries=sorted({e['start_sample'] for p in parts for e in p['events']}|{m['total_frames']})
    indexes=[0]*4; previous=None; crossings=[]; parallels=[]; max_leap=[0]*4; last_pitches=[None]*4
    for a,b in zip(boundaries,boundaries[1:]):
        sounding=[]
        for i,p in enumerate(parts):
            while p['events'][indexes[i]]['end_sample']<=a: indexes[i]+=1
            e=p['events'][indexes[i]]
            sounding.append(e['midi'] if e['kind']=='note' else None)
        if all(n is not None for n in sounding):
            if not all(x>y for x,y in zip(sounding,sounding[1:])): crossings.append(a)
            for i,n in enumerate(sounding):
                if last_pitches[i] is not None: max_leap[i]=max(max_leap[i],abs(n-last_pitches[i]))
                last_pitches[i]=n
            if previous is not None:
                for high,low in itertools.combinations(range(4),2):
                    before=(previous[high]-previous[low])%12; after=(sounding[high]-sounding[low])%12
                    if before in (0,7) and before==after and (sounding[high]-previous[high])*(sounding[low]-previous[low])>0:
                        parallels.append({'sample':a,'parts':[PERFORMERS[high],PERFORMERS[low]]})
            previous=sounding
        else: previous=None
    assert not crossings, crossings
    assert not parallels, parallels
    # Notated score independently reproduces each part's notes/rest timing.
    xml=X.parse(root/'score.musicxml').getroot()
    assert len(xml.findall('part'))==4
    for i,part in enumerate(xml.findall('part')):
        cursor=0; xml_notes=[]
        assert len(part.findall('measure'))==40
        for measure in part.findall('measure'):
            duration=0
            for note in measure.findall('note'):
                ticks=int(note.findtext('duration')); pitch=note.find('pitch')
                if pitch is not None:
                    step=pitch.findtext('step'); octave=int(pitch.findtext('octave')); alter=int(pitch.findtext('alter','0'))
                    midi=(octave+1)*12+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[step]+alter
                    xml_notes.append((cursor,cursor+ticks,midi))
                cursor+=ticks; duration+=ticks
            assert duration==2880
        grid_notes=[(e['start_tick'],e['end_tick'],e['midi']) for e in parts[i]['events'] if e['kind']=='note']
        assert xml_notes==grid_notes,'MusicXML and machine grid disagree'
        assert cursor==115200
    # Disclosed standard inner-voice cadential exception, rather than hiding it.
    frustrated=[]
    for old,new in zip(m['harmonic_slots'],m['harmonic_slots'][1:]):
        if old['chord'] in ('V','V7') and new['chord'] in ('I','I6','I64','vi7'):
            for who,before,after in zip(PERFORMERS[1:],old['lower_midi'],new['lower_midi']):
                if before%12==11 and after-before==-4:
                    frustrated.append({'performer':who,'sample':sample_at(new['start_tick']),'from_midi':before,'to_midi':after})
                if old['chord']=='V7' and before%12==5: assert after-before==-1
    return {'version':m['version'],'status':'draft numerical QC passed; musical/register approval pending',
            'approved_lyric_blob_unchanged':blob,'approved_lyric_bytes':len(data),
            'syllables_per_part':124,'notated_note_events_all_parts':total_notes,
            'total_frames':m['total_frames'],'duration_seconds':m['duration_seconds'],
            'sample_rate':48000,'shared_syllable_onset_error_frames':0,
            'gaps_or_overlaps_in_delivery_grid':0,'voice_crossings':0,'parallel_fifths_or_octaves':0,
            'actual_ranges_midi':ranges,'largest_pitch_changes_semitones':dict(zip(PERFORMERS,max_leap)),
            'musicxml_matches_machine_grid':True,'explicitly_disclosed_frustrated_inner_leading_tones':frustrated,
            'register_suitability_verified':False,'final_vocal_rendering_permitted':False,
            'notes':['Timing, note spelling, lyric preservation and the chosen voice-leading checks are numerical checks, not listening approval.',
                     'At low tonic cadences an inner leading tone may fall B-to-G while the soprano reaches C; this is explicitly disclosed.',
                     'The separate instrumental guide is a score demonstration, not any named vocalist.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score',type=Path,required=True)
    parser.add_argument('--lyrics',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    result=check(args.score,args.lyrics)
    if args.report:
        with args.report.open('x') as f: json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
