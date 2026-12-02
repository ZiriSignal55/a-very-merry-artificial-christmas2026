"""Independent file/QC checks and portable score exports. Never overwrites outputs."""
import csv,hashlib,json,math,struct,sys,wave
from pathlib import Path
import numpy as np
import soundfile as sf
from workshop import ROOT,SR,sha,dump
import xml.etree.ElementTree as X

def var(n):
    b=[n&127];n>>=7
    while n:b.insert(0,(n&127)|128);n>>=7
    return bytes(b)
def track(events):
    data=b'';prev=0
    for tick,priority,msg in sorted(events):data+=var(tick-prev)+msg;prev=tick
    data+=b'\0\xff\x2f\0';return b'MTrk'+struct.pack('>I',len(data))+data
def export_midi(d,path):
    bpm=d['bpm_quarter'];tempo=round(60000000/bpm);ppq=960
    def tick(frame):return round(frame/SR*bpm/60*ppq)
    tracks=[track([(0,0,b'\xff\x51\x03'+tempo.to_bytes(3,'big'))])]
    instruments=sorted(set(e['instrument'] for e in d['events']))
    programs={'bell':14,'glass':8,'strings':48,'pad':89,'bass':38,'pluck':10,'chip':80,'guide':80,'kick':118,'shaker':115}
    for ch,inst in enumerate(instruments):
        ch=ch if ch<9 else ch+1
        ev=[(0,0,bytes([0xC0+ch,programs[inst]]))]
        for e in d['events']:
            if e['instrument']!=inst:continue
            ev.extend([(tick(e['start_sample']),2,bytes([0x90+ch,e['midi'],max(1,min(127,round(e['gain']*250)))])),(tick(e['end_sample']),1,bytes([0x80+ch,e['midi'],0]))])
        tracks.append(track(ev))
    ev=[]
    for sy in d['syllables']:
        text=sy['syllable'].encode('utf8');ev.append((tick(sy['start_sample']),0,b'\xff\x05'+var(len(text))+text))
    if ev:tracks.append(track(ev))
    with path.open('xb') as f:f.write(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),ppq)+b''.join(tracks))
def musicxml(d,path):
    # Readable lead score, not the authoritative sample clock. Conventional 4/4
    # display for Twelve Days; short bars/rests are shown explicitly.
    if not d['syllables']:return
    score=X.Element('score-partwise',version='4.0');work=X.SubElement(score,'work');X.SubElement(work,'work-title').text=d['title']+' — DRAFT 059'
    pl=X.SubElement(score,'part-list');sp=X.SubElement(pl,'score-part',id='P1');X.SubElement(sp,'part-name').text='Chatling proposed lead'
    part=X.SubElement(score,'part',id='P1');beats=3 if d['meter']=='3/4' else 4;bar=beats*960
    total=round(d['total_samples']/SR*d['bpm_quarter']/60*960)
    events=[]
    for sy in d['syllables']:
        for k,n in enumerate(sy['notes']):events.append((round(n['start_sample']/SR*d['bpm_quarter']/60*960),round(n['end_sample']/SR*d['bpm_quarter']/60*960),n['midi'],sy['syllable'] if k==0 else None))
    cursor=0;filled=[]
    for a,b,p,ly in events:
        if a>cursor:filled.append((cursor,a,None,None))
        filled.append((a,b,p,ly));cursor=b
    if total>cursor:filled.append((cursor,total,None,None))
    measures={}
    for a,b,p,ly in filled:
        start=a
        while a<b:
            number=a//bar;end=min(b,(number+1)*bar)
            if number not in measures:
                m=X.SubElement(part,'measure',number=str(number+1));measures[number]=m
                if number==0:
                    at=X.SubElement(m,'attributes');X.SubElement(at,'divisions').text='960';tm=X.SubElement(at,'time');X.SubElement(tm,'beats').text=str(beats);X.SubElement(tm,'beat-type').text='4';cl=X.SubElement(at,'clef');X.SubElement(cl,'sign').text='F';X.SubElement(cl,'line').text='4'
            m=measures[number];n=X.SubElement(m,'note')
            if p is None:X.SubElement(n,'rest')
            else:
                names=['C','C','D','D','E','F','F','G','G','A','A','B'];pi=X.SubElement(n,'pitch');X.SubElement(pi,'step').text=names[p%12]
                if p%12 in [1,3,6,8,10]:X.SubElement(pi,'alter').text='1'
                X.SubElement(pi,'octave').text=str(p//12-1)
            X.SubElement(n,'duration').text=str(end-a)
            if p is not None:
                if a>start:X.SubElement(n,'tie',type='stop')
                if end<b:X.SubElement(n,'tie',type='start')
                if a>start or end<b:
                    nt=X.SubElement(n,'notations')
                    if a>start:X.SubElement(nt,'tied',type='stop')
                    if end<b:X.SubElement(nt,'tied',type='start')
            if ly and a==start:X.SubElement(X.SubElement(n,'lyric'),'text').text=ly
            a=end
    with path.open('xb') as f:f.write(X.tostring(score,encoding='utf-8',xml_declaration=True))
def main():
    source=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);results=[]
    for p in sorted(source.glob('*.json')):
        if p.name=='INDEX.json':continue
        d=json.loads(p.read_text());N=d['total_samples'];prev=-1
        for e in d['events']:
            assert 0<=e['start_sample']<e['end_sample']<=N and 0<=e['midi']<=127
        for sy in d['syllables']:
            assert sy['start_sample']>=prev
            assert sy['notes'][0]['start_sample']==sy['start_sample'] and sy['notes'][-1]['end_sample']==sy['end_sample']
            for x,y in zip(sy['notes'],sy['notes'][1:]):assert x['end_sample']==y['start_sample']
            prev=sy['end_sample']
        for phrase in d['phrases']:
            if d['kind']!='vocal':continue
            syll=[s for s in d['syllables'] if s['line']==phrase['line']]
            assert syll and syll[0]['start_sample']==phrase['start_sample'] and syll[-1]['end_sample']==phrase['end_sample']
            # Reconstruct whole text from word boundary duplication plus spelled syllables.
            assert ''.join(x['syllable'] for x in syll).lower()==''.join(phrase['text'].split()).lower()
        export_midi(d,out/(d['id']+'.mid'));musicxml(d,out/(d['id']+'.musicxml'))
        with (out/(d['id']+'_notes.csv')).open('x',newline='') as f:
            w=csv.writer(f);w.writerow(['instrument','midi','start_sample','end_sample','gain','pan'])
            for e in d['events']:w.writerow([e[k] for k in ['instrument','midi','start_sample','end_sample','gain','pan']])
        with (out/(d['id']+'_BRIEF.txt')).open('x') as f:
            f.write(f"{d['title']}\nDRAFT 059: independent listening review pending.\n{d['artist']}\n{d['key']}; {d['meter']}; quarter={d['bpm_quarter']}\nA4=440; MIDI60=C4; 48000 Hz; end samples exclusive.\n{N} total frames; {N/SR:.6f} seconds.\nJSON and CSV sample positions are authoritative. MIDI/MusicXML are rounded notation exports.\nNo generic TTS, samples, cloning or rendered vocals.\n\n")
            for phrase in d['phrases']:f.write(f"{phrase['start_sample']/SR:9.3f}–{phrase['end_sample']/SR:9.3f}  {phrase['text']}\n")
            f.write('\n'+json.dumps(d.get('pronunciation',{}),indent=2)+'\n')
        results.append({'id':d['id'],'syllables':len(d['syllables']),'events':len(d['events']),'range':([min(n['midi'] for sy in d['syllables'] for n in sy['notes']),max(n['midi'] for sy in d['syllables'] for n in sy['notes'])] if d['syllables'] else None),'sample_coverage':'all events in bounds; syllable note chains exact; phrase text reconstructs'})
    dump(out/'score_validation.json',results)
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
