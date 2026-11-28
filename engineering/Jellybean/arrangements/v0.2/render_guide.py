"""Stream a DRAFT instrumental score guide. No lyrics are synthesized or sampled.

NumPy is the only non-standard dependency. Does not load any singer or voice.
All files are exclusive; use a new output directory for another preview.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import argparse
import hashlib
import json
import math
import resource
import time
import wave
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists(): raise SystemExit('Guide directory exists; refusing overwrite.')
    m=json.loads((args.score/'master.json').read_text())
    assert m['final_vocal_rendering_allowed'] is False
    parts=[json.loads((args.score/name).read_text()) for name in m['parts'].values()]
    rate=m['sample_rate']; total=m['total_frames']; block=4096
    phase_maps=[]; syllable_ranges=[]
    for p in parts:
        phases={}; groups={}; phase=0; prior=None
        for i,e in enumerate(p['events']):
            if e['kind']=='rest': continue
            sid=e['syllable_id']
            groups.setdefault(sid,[e['start_sample'],e['end_sample']])[1]=e['end_sample']
            if sid!=prior: phase=0
            phases[i]=phase
            frequency=440*2**((e['midi']-69)/12)
            phase=(phase+2*np.pi*frequency*(e['end_sample']-e['start_sample'])/rate)%(2*np.pi)
            prior=sid
        phase_maps.append(phases); syllable_ranges.append(groups)
    indexes=[0]*4; pan=[-.5,-.16,.16,.5]
    gains=[np.array([math.cos((v+1)*np.pi/4),math.sin((v+1)*np.pi/4)]) for v in pan]
    args.output.mkdir(parents=True,exist_ok=False)
    full=args.output/'v0.2_INSTRUMENTAL_ONLY.wav'
    verse=args.output/'v0.2_verse_I_INSTRUMENTAL_ONLY.wav'
    start=time.perf_counter(); peak=0.0
    with full.open('xb') as raw,verse.open('xb') as raw_verse:
        with wave.open(raw,'wb') as out,wave.open(raw_verse,'wb') as excerpt:
            for f in (out,excerpt): f.setnchannels(2); f.setsampwidth(2); f.setframerate(rate)
            for offset in range(0,total,block):
                size=min(block,total-offset); end=offset+size; mix=np.zeros((size,2))
                for part_index,p in enumerate(parts):
                    i=indexes[part_index]
                    while i<len(p['events']) and p['events'][i]['end_sample']<=offset: i+=1
                    indexes[part_index]=i; j=i
                    while j<len(p['events']) and p['events'][j]['start_sample']<end:
                        e=p['events'][j]; a=max(offset,e['start_sample']); b=min(end,e['end_sample'])
                        if e['kind']=='note' and b>a:
                            position=np.arange(a,b)
                            frequency=440*2**((e['midi']-69)/12)
                            phase=phase_maps[part_index][j]+2*np.pi*frequency*(position-e['start_sample'])/rate
                            left,right=syllable_ranges[part_index][e['syllable_id']]
                            attack=np.minimum(1,(position-left)/(.018*rate))
                            release=np.minimum(1,(right-position)/(.040*rate))
                            envelope=np.maximum(0,np.minimum(attack,release))
                            values=.18*(e['velocity']/80)*envelope*(np.sin(phase)+.18*np.sin(2*phase)+.06*np.sin(3*phase))
                            mix[a-offset:b-offset]+=values[:,None]*gains[part_index][None,:]
                        j+=1
                for click in m['count_in']['guide_only_click_samples']:
                    a=max(offset,click); b=min(end,click+round(.035*rate))
                    if b>a:
                        t=(np.arange(a,b)-click)/rate
                        cue=.12*np.sin(2*np.pi*1300*t)*np.exp(-t/0.007)
                        mix[a-offset:b-offset]+=cue[:,None]
                peak=max(peak,float(np.max(np.abs(mix))))
                if peak>=.95: raise ValueError('Unexpected guide peak; stop without clipping')
                pcm=np.rint(mix*32767).astype('<i2')
                out.writeframes(pcm.tobytes())
                # Verse I excerpt includes the common 8-second count-in.
                cutoff=m['verse_start_samples'][1]-4*rate
                if offset<cutoff: excerpt.writeframes(pcm[:min(size,cutoff-offset)].tobytes())
    hashes={}
    for path in (full,verse):
        h=hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
        hashes[path.name]=h.hexdigest()
    report={'status':'INSTRUMENTAL SCORE DEMONSTRATION ONLY; not a named vocalist or final recording',
            'version':m['version'],'frames':total,'duration_s':total/rate,'sample_rate':rate,
            'peak':peak,'wall_s':time.perf_counter()-start,
            'peak_rss_bytes_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
            'no_singers_loaded':True,'no_voice_parameters_changed':True,
            'outputs':hashes}
    with (args.output/'guide.json').open('x') as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))


if __name__=='__main__': main()
