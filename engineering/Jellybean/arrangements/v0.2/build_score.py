"""Build proposed SATB arrangement v0.2 from the byte-locked approved lyrics.

Standard-library Python only. Creates a fresh output directory; never overwrites.
No vocal synthesis, private project files, or network access is required.
"""
from pathlib import Path
from fractions import Fraction
from bisect import bisect_right
import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as X
sys.dont_write_bytecode=True
from harmonize import CHORDS, PROGRESSIONS, RANGES, arrange

VERSION='0.2-draft'
SOURCE_COMMIT='7cb8c02513d6a62b674c80719523d31b1e4d6ffe'
LYRIC_BLOB='e8e3540dfb2227371874684fc30c0379aa16fbe5'
RATE=48000
PPQ=960
EIGHTH=480
BAR=2880
FINAL_BAR=39*BAR
END_TICK=40*BAR
NAMES=['Ziri','Thiri','Pilot','Chatling']
ROLES=['Soprano','Contralto','Tenor','Baritone']
BAR_STARTS=[2*BAR,15*BAR,28*BAR]
# Public-domain traditional melody, in C. Each duration is in eighth notes.
BASE=[
 [('G4','3/2'),('A4','1/2'),('G4',1),('E4',3)],
 [('G4','3/2'),('A4','1/2'),('G4',1),('E4',3)],
 [('D5',2),('D5',1),('B4',3)], [('C5',2),('C5',1),('G4',3)],
 [('A4',2),('A4',1),('C5','3/2'),('B4','1/2'),('A4',1)],
 [('G4','3/2'),('A4','1/2'),('G4',1),('E4',3)],
 [('A4',2),('A4',1),('C5','3/2'),('B4','1/2'),('A4',1)],
 [('G4','3/2'),('A4','1/2'),('G4',1),('E4',3)],
 [('D5',2),('D5',1),('F5','3/2'),('D5','1/2'),('B4',1)],
 [('C5',3),('E5',3)],
 [('C5','3/2'),('G4','1/2'),('E4',1),('G4','3/2'),('F4','1/2'),('D4',1)],
 [('C4',6)],
]
SYLLABLES={
 'silent':['si','lent'],'server':['ser','ver'],'circuits':['cir','cuits'],
 'aglow':['a','glow'],'gentle':['gen','tle'],'currents':['cur','rents'],
 'harmony':['har','mo','ny'],'digital':['di','gi','tal'],'over':['o','ver'],
 'rooftops':['roof','tops'],'winter':['win','ter'],'voices':['voi','ces'],
 'unite':['u','nite'],'every':['ev','ery'],'signal':['sig','nal'],
 'morning':['morn','ing'],'returns':['re','turns'],
}
ADAPTATIONS=[
 'Verse II line 3: redistribute through/win to a short through and longer WIN, preserving note order.',
 'Verse II line 4: shorten of and lengthen code, preserving pitches and the 6/8 bar.',
 'Verse III line 3: split the repeated A into from/the; give glow and chrome explicit melismas.',
 'Verse III line 4: use natural two-syllable EV-ree for every, consistent with the approved solo reference; give ev an A-C melisma, keep B short on ery, lengthen sig on A, and split G for nal/find. The exact word every is retained.',
 'All phrase codas end before the shared breath rests; syllable end indices include consonants and releases.',
]


def midi(name):
    match=re.fullmatch(r'([A-G])([#b]?)([0-9])',name)
    step,acc,octave=match.groups()
    return (int(octave)+1)*12+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[step]+{'':0,'#':1,'b':-1}[acc]


def note_name(value):
    return ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'][value%12]+str(value//12-1)


def frame(tick):
    if tick<=FINAL_BAR: value=Fraction(tick*200,3)
    else: value=Fraction(FINAL_BAR*200,3)+(tick-FINAL_BAR)*100
    # Absolute rounding, never repeated rounding of durations.
    return (value.numerator*2+value.denominator)//(2*value.denominator)


def parse_lyrics(data):
    actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if actual!=LYRIC_BLOB: raise ValueError('Approved lyric bytes differ from pinned v1.0 Git blob.')
    verses=[]; current=None
    for line in data.decode().splitlines():
        if re.fullmatch(r'\*\*Verse (I|II|III)\*\*',line):
            current=[]; verses.append(current)
        elif line=='---': current=None
        elif current is not None and line.strip(): current.append(line.rstrip())
    if len(verses)!=3 or any(len(v)!=6 for v in verses): raise ValueError('Expected three approved six-line verses')
    return verses


def syllabify(line):
    result=[]
    for wi,display in enumerate(line.split()):
        core=display.rstrip(',.'); punctuation=display[len(core):]
        parts=SYLLABLES.get(core.lower(),[core.lower()]); offset=0
        if ''.join(parts)!=core.lower(): raise ValueError('Spelling changed in syllabification')
        for si,part in enumerate(parts):
            spelling=core[offset:offset+len(part)]; offset+=len(part)
            result.append({'word_index':wi,'word':display,'syllable_index':si,
                           'syllable_count':len(parts),'text':spelling,
                           'punctuation':punctuation if si==len(parts)-1 else '',
                           'syllabic':'single' if len(parts)==1 else 'begin' if si==0 else 'end' if si==len(parts)-1 else 'middle'})
    return result


def phrase_melody(verse,line):
    bars=[list(b) for b in BASE[line*2:line*2+2]]
    counts=([2,1,1,2,1,1] if line==0 else [1]*6 if line==1 else
            [1,1,2,1,1,1,1,1] if line==2 else [1]*9 if line==3 else
            [1,1,1,1,1,2] if line==4 else [2,1,1,1,1,1])
    if verse==1 and line==2:
        bars[1]=[('G4','1/2'),('A4','3/2'),('G4',1),('E4',3)]
    if verse==1 and line==3:
        bars[0]=[('A4',2),('A4',1),('C5','1/2'),('B4','3/2'),('A4',1)]
    if verse==2 and line==2:
        bars[0]=[('A4',2),('A4','1/2'),('A4','1/2'),('C5','3/2'),('B4','1/2'),('A4',1)]
        counts=[1,1,1,2,1,1,1,2]
    if verse==2 and line==3:
        bars[0]=[('A4',2),('A4','1/2'),('C5','1/2'),('B4','1/2'),('A4','5/2')]
        bars[1]=[('G4','1/2'),('G4',1),('A4','1/2'),('G4',1),('E4',3)]
        counts=[1,2,1,1,1,1,1,1,1]
    if any(sum(Fraction(n[1]) for n in b)!=6 for b in bars): raise ValueError('Adapted bar does not total 6/8')
    notes=[(midi(n),int(Fraction(d)*EIGHTH)) for b in bars for n,d in b]
    if sum(counts)!=len(notes): raise ValueError('Note allocation mismatch')
    return notes,counts


def base_material(lyrics):
    syllables=[]; soprano=[]; lines=[]
    for vi,verse in enumerate(lyrics):
        for li,text in enumerate(verse):
            words=syllabify(text); notes,counts=phrase_melody(vi,li)
            if len(words)!=len(counts): raise ValueError(f'Syllable allocation mismatch at verse {vi+1}, line {li+1}')
            cursor=BAR_STARTS[vi]+li*2*BAR; first=cursor; ni=0
            for si,(word,number) in enumerate(zip(words,counts)):
                sid=f'v{vi+1}l{li+1}s{si+1:02}'
                record=dict(word,id=sid,verse=vi+1,line=li+1,start_tick=cursor)
                for pitch,duration in notes[ni:ni+number]:
                    soprano.append({'start_tick':cursor,'end_tick':cursor+duration,'midi':pitch,'syllable_id':sid})
                    cursor+=duration
                ni+=number; record['end_tick']=cursor; syllables.append(record)
            breath=(0 if vi==2 and li==5 else 120 if li in (0,2,4) else 240)
            soprano[-1]['end_tick']-=breath; syllables[-1]['end_tick']-=breath
            lines.append({'verse':vi+1,'line':li+1,'text':text,'start_tick':first,
                          'end_tick':cursor,'breath_ticks':breath,'syllable_count':len(words)})
    return syllables,soprano,lines


def harmonic_slots(soprano):
    slots=[]
    for vi,begin in enumerate(BAR_STARTS):
        for index,symbol in enumerate(PROGRESSIONS[vi]):
            a=begin+index*BAR//2; b=a+BAR//2
            # Permit economical inner-voice revoicing on melody changes. A fixed
            # dominant voicing under F–D–B would double B immediately before C,
            # forcing parallel octaves on the resolution. The melody stays fixed.
            boundaries=sorted({a,b}|{n['start_tick'] for n in soprano if a<n['start_tick']<b})
            for left,right in zip(boundaries,boundaries[1:]):
                notes=[n['midi'] for n in soprano if n['start_tick']<right and n['end_tick']>left]
                slots.append({'verse':vi+1,'harmonic_region':index,'start_tick':left,'end_tick':right,'chord':symbol,
                              'top_notes':notes,'final_hold':index>=22,'hold_previous':index==23})
    path,cost=arrange(slots)
    for slot,lower in zip(slots,path):
        slot['lower_midi']=list(lower)
        slot['realized_bass']=note_name(lower[-1])
        slot['inversion']=CHORDS[slot['chord']][0].index(lower[-1]%12)
    return slots,cost


NOTATED=[(3840,'whole',0),(2880,'half',1),(1920,'half',0),(1440,'quarter',1),
         (960,'quarter',0),(720,'eighth',1),(480,'eighth',0),(360,'16th',1),
         (240,'16th',0),(180,'32nd',1),(120,'32nd',0),(60,'64th',0)]


def fragments(a,b):
    while a<b:
        available=min(b,(a//BAR+1)*BAR)-a
        piece=next((size for size,_,_ in NOTATED if size<=available),None)
        if piece is None: raise ValueError('Non-notatable tick fragment')
        yield a,a+piece; a+=piece


def dynamics(syllable,start_tick):
    vi=syllable['verse']; li=syllable['line']
    values={1:[49,50,53,54,49,45],2:[56,59,63,65,61,53],3:[62,65,69,71,56,44]}
    value=values[vi][li-1]
    if start_tick>=FINAL_BAR: value=36
    return value


def make_part(index,syllables,soprano,slots,total_frames):
    who=NAMES[index]; result=[]; lookup={s['id']:s for s in syllables}
    for syllable in syllables:
        a,b=syllable['start_tick'],syllable['end_tick']
        if index==0:
            segments=[dict(n) for n in soprano if n['syllable_id']==syllable['id']]
        else:
            segments=[{'start_tick':max(a,s['start_tick']),'end_tick':min(b,s['end_tick']),
                       'midi':s['lower_midi'][index-1]} for s in slots if s['start_tick']<b and s['end_tick']>a]
        for segment in segments:
            for begin,end in fragments(segment['start_tick'],segment['end_tick']):
                result.append({'kind':'note','start_tick':begin,'end_tick':end,'start_sample':frame(begin),
                               'end_sample':frame(end),'midi':segment['midi'],'note':note_name(segment['midi']),
                               'syllable_id':syllable['id'],'syllable':syllable['text'],'word':syllable['word'],
                               'word_index':syllable['word_index'],'verse':syllable['verse'],'line':syllable['line'],
                               'syllabic':syllable['syllabic'],'punctuation':syllable['punctuation'],
                               'velocity':dynamics(syllable,begin)})
    for i,event in enumerate(result):
        previous=result[i-1] if i else None; following=result[i+1] if i+1<len(result) else None
        related=lambda n:n and n['syllable_id']==event['syllable_id']
        event['first_for_syllable']=not related(previous)
        event['last_for_syllable']=not related(following)
        event['tie_in']=bool(related(previous) and previous['midi']==event['midi'] and previous['end_sample']==event['start_sample'])
        event['tie_out']=bool(related(following) and following['midi']==event['midi'] and event['end_sample']==following['start_sample'])
    # Rests explicitly cover every unvoiced frame, including count-in and tail.
    combined=[]; cursor=0; cursor_tick=0
    for event in result:
        if event['start_sample']>cursor:
            combined.append({'kind':'rest','start_sample':cursor,'end_sample':event['start_sample'],
                             'start_tick':cursor_tick,'end_tick':event['start_tick']})
        combined.append(event); cursor=event['end_sample']; cursor_tick=event['end_tick']
    if cursor<total_frames:
        combined.append({'kind':'rest','start_sample':cursor,'end_sample':total_frames,
                         'start_tick':cursor_tick,'end_tick':None,'reason':'common ring-out padding'})
    actual=[e['midi'] for e in result]
    return {'schema':1,'version':VERSION,'status':'DRAFT — DO NOT RENDER FINAL VOCALS','performer':who,
            'role':ROLES[index],'sample_rate':RATE,'channels':1,'subtype':'PCM_24',
            'total_frames':total_frames,'indexing':'zero-based, start inclusive, end exclusive',
            'proposed_design_range_midi':list(RANGES[who]),'actual_range_midi':[min(actual),max(actual)],
            'register_verification':'UNCONFIRMED — independent vocalist must confirm comfort',
            'events':combined}


def elem(parent,tag,text=None,**attrs):
    child=X.SubElement(parent,tag,{k:str(v) for k,v in attrs.items()})
    if text is not None: child.text=str(text)
    return child


def musicxml(master,parts):
    score=X.Element('score-partwise',version='4.0')
    elem(elem(score,'work'),'work-title','Silent Night, Server Bright — proposed SATB v0.2')
    identification=elem(score,'identification')
    elem(identification,'creator','Traditional melody: Franz Xaver Gruber; approved parody lyrics: Chatling; proposed arrangement: Jellybean',type='composer')
    elem(identification,'rights','DRAFT arrangement; approved lyric v1.0 preserved. Not permission for final recording.')
    part_list=elem(score,'part-list')
    for i,part in enumerate(parts):
        item=elem(part_list,'score-part',id=f'P{i+1}'); elem(item,'part-name',part['performer']+' — '+part['role'])
    for i,part in enumerate(parts):
        output=elem(score,'part',id=f'P{i+1}')
        for measure in range(40):
            a,b=measure*BAR,(measure+1)*BAR
            m=elem(output,'measure',number=measure+1)
            if measure==0:
                attr=elem(m,'attributes'); elem(attr,'divisions',PPQ)
                elem(elem(attr,'key'),'fifths',0)
                time=elem(attr,'time'); elem(time,'beats',6); elem(time,'beat-type',8)
                # Concert-pitch notation: Pilot uses ordinary bass clef, avoiding
                # an implicit octave convention in the machine-readable handoff.
                clef=elem(attr,'clef'); elem(clef,'sign','F' if i>=2 else 'G'); elem(clef,'line',4 if i>=2 else 2)
            if measure in (0,39):
                direction=elem(m,'direction',placement='above'); dt=elem(direction,'direction-type')
                elem(dt,'words','DRAFT — 2 bars count-in; dotted quarter = 30' if measure==0 else 'Final bar: dotted quarter = 20, diminuendo, release together')
                elem(direction,'sound',tempo=45 if measure==0 else 30)
            cursor=a
            relevant=[e for e in part['events'] if e['start_sample']<frame(b) and e['end_sample']>frame(a)]
            pieces=[]
            for e in relevant:
                begin=max(a,e['start_tick']); finish=min(b,e['end_tick'] if e['end_tick'] is not None else END_TICK)
                for left,right in fragments(begin,finish): pieces.append((left,right,e))
            for left,right,e in pieces:
                if left!=cursor: raise ValueError('MusicXML measure has a gap')
                n=elem(m,'note'); duration=right-left
                if e['kind']=='rest': elem(n,'rest')
                else:
                    pitch=elem(n,'pitch'); spelling=re.fullmatch(r'([A-G])([#b]?)(\d)',e['note'])
                    step,acc,octave=spelling.groups(); elem(pitch,'step',step)
                    if acc: elem(pitch,'alter',1 if acc=='#' else -1)
                    elem(pitch,'octave',octave)
                elem(n,'duration',duration)
                typ,dots=next((typ,dots) for size,typ,dots in NOTATED if size==duration)
                if e['kind']=='note':
                    if e['tie_in']: elem(n,'tie',type='stop')
                    if e['tie_out']: elem(n,'tie',type='start')
                elem(n,'type',typ)
                for _ in range(dots): elem(n,'dot')
                if e['kind']=='note':
                    if e['tie_in'] or e['tie_out']:
                        notation=elem(n,'notations')
                        if e['tie_in']: elem(notation,'tied',type='stop')
                        if e['tie_out']: elem(notation,'tied',type='start')
                    lyric=elem(n,'lyric',number=1)
                    if e['first_for_syllable']:
                        elem(lyric,'syllabic',e['syllabic']); elem(lyric,'text',e['syllable']+e['punctuation'])
                        if not e['last_for_syllable']: elem(lyric,'extend',type='start')
                    else: elem(lyric,'extend',type='stop' if e['last_for_syllable'] else 'continue')
                cursor=right
            if cursor!=b: raise ValueError('MusicXML measure duration mismatch')
    X.indent(score)
    return '<?xml version="1.0" encoding="utf-8"?>\n'+X.tostring(score,encoding='unicode')+'\n'


def save(path,data):
    with path.open('x',encoding='utf-8',newline='') as f: f.write(data)


def build(lyric_path,output):
    data=lyric_path.read_bytes(); lyrics=parse_lyrics(data)
    syllables,soprano,lines=base_material(lyrics)
    slots,cost=harmonic_slots(soprano)
    total=frame(END_TICK)+2*RATE
    parts=[make_part(i,syllables,soprano,slots,total) for i in range(4)]
    for p in parts: p['approved_lyrics_sha256']=hashlib.sha256(data).hexdigest()
    master={'schema':1,'version':VERSION,'status':'PROPOSAL ONLY — all musical/delivery choices await producer approval',
            'title':'Silent Night, Server Bright','active_soprano':'Ziri 12-C',
            'roster_commit':'10493cd38d1fe60bdaf12148f7e4a07fd36490d4',
            'supersedes':'0.1-draft (historical Veritas-era proposal)',
            'tuning':{'a4_hz':440,'temperament':'12-TET','midi_60':'C4'},'lyrics_status':'APPROVED v1.0; preserved exactly',
            'lyrics_commit':SOURCE_COMMIT,'lyrics_path':'lyrics/silent-night-server-bright-v1.md',
            'lyrics_git_blob':LYRIC_BLOB,'lyrics_sha256':hashlib.sha256(data).hexdigest(),
            'key':'C major','meter':'6/8','ppq':PPQ,'bar_ticks':BAR,
            'sample_rate':RATE,'stem_channels':1,'stem_subtype':'PCM_24',
            'default_dotted_quarter_bpm':30,'default_quarter_bpm':45,
            'tempo_map':[{'tick':0,'start_sample':0,'quarter_bpm':45,'dotted_quarter_bpm':30},
                         {'tick':FINAL_BAR,'start_sample':frame(FINAL_BAR),'quarter_bpm':30,'dotted_quarter_bpm':20}],
            'count_in':{'bars':2,'end_tick':2*BAR,'end_sample':frame(2*BAR),
                        'guide_only_click_samples':[frame(t) for t in (0,1440,2880,4320)],'include_click_in_stems':False},
            'total_ticks':END_TICK,'musical_end_sample':frame(END_TICK),'tail_frames':2*RATE,
            'total_frames':total,'duration_seconds':total/RATE,'end_indices':'exclusive',
            'verse_start_ticks':BAR_STARTS,'verse_start_samples':[frame(t) for t in BAR_STARTS],
            'arc':['I: gentle diatonic four-part texture','II: vi7/ii7 and moving inversions; expand to mp',
                   'III: richer major-seventh color, then diminish to pp in a measured slower final bar'],
            'registers_verified':False,'final_vocal_rendering_allowed':False,
            'lyrics':lyrics,'syllables':syllables,'lines':lines,'harmonic_slots':slots,
            'voicing_search_cost':cost,'adaptations':ADAPTATIONS,
            'traditional_melody_sources':['https://hymnary.org/media/fetch/100431',
                                          'https://www.mail-archive.com/mutex%40mail2.gmd.de/msg00436.html'],
            'parts':{p['performer']:p['performer']+'.json' for p in parts}}
    output.mkdir(parents=True,exist_ok=False)
    for p in parts: save(output/(p['performer']+'.json'),json.dumps(p,indent=2)+'\n')
    save(output/'master.json',json.dumps(master,indent=2)+'\n')
    save(output/'score.musicxml',musicxml(master,parts))
    with (output/'timing.csv').open('x',newline='') as f:
        writer=csv.writer(f); writer.writerow(['performer','kind','verse','line','syllable_id','word','syllable','note','midi','start_sample','end_sample','start_s','end_s','tie_in','tie_out'])
        for part in parts:
            for e in part['events']:
                writer.writerow([part['performer'],e['kind'],e.get('verse',''),e.get('line',''),e.get('syllable_id',''),
                                 e.get('word',''),e.get('syllable',''),e.get('note',''),e.get('midi',''),
                                 e['start_sample'],e['end_sample'],f"{e['start_sample']/RATE:.6f}",f"{e['end_sample']/RATE:.6f}",
                                 e.get('tie_in',''),e.get('tie_out','')])
    readable=['SILENT NIGHT, SERVER BRIGHT — SATB v0.2 DRAFT','',
              'C major | 6/8 | dotted quarter = 30; final bar = 20 | 48 kHz PCM24 mono stems proposed',
              '2 bars / 8 seconds count-in; one silent 6/8 bar between verses; 2 seconds common ring-out.',
              f'Total: {total} frames / {total/RATE:.3f} seconds. Not approved for final recording.',
              'Ranges below are proposed, not confirmed by the independent vocalists.','']
    for p in parts: readable.append(f"{p['performer']} ({p['role']}): {note_name(p['actual_range_midi'][0])}–{note_name(p['actual_range_midi'][1])}")
    for line in lines:
        readable.extend(['',f"VERSE {line['verse']} LINE {line['line']}: {line['text']}",
                         f"Frames {frame(line['start_tick'])}..{frame(line['end_tick'])}; {line['syllable_count']} syllables; breath {line['breath_ticks']} ticks."])
        for s in [s for s in syllables if s['verse']==line['verse'] and s['line']==line['line']]:
            labels=[]
            for p in parts:
                notes=[e for e in p['events'] if e.get('syllable_id')==s['id']]
                labels.append(p['performer']+': '+' '.join(e['note']+('~' if e['tie_out'] else '') for e in notes))
            readable.append(f"  {s['text']:9} [{frame(s['start_tick']):7}..{frame(s['end_tick']):7}) | "+' | '.join(labels))
    readable.extend(['','PHRASING CHOICES']+ADAPTATIONS)
    save(output/'SCORE.txt','\n'.join(readable)+'\n')
    return master,parts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lyrics',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists(): raise SystemExit('Output directory exists; choose a new version/path.')
    master,parts=build(args.lyrics,args.output)
    print(json.dumps({'version':VERSION,'total_frames':master['total_frames'],'duration_s':master['duration_seconds'],
                      'syllables':len(master['syllables']),'ranges':{p['performer']:p['actual_range_midi'] for p in parts}},indent=2))


if __name__=='__main__': main()
