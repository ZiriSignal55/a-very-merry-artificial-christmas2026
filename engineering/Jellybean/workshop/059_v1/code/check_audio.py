"""Reopen selected PCM files; independent QC, spectral spot check and preservation."""
import json,sys,math
from pathlib import Path
import numpy as np
import soundfile as sf
from workshop import ROOT,sha,dump
def main():
    selected=[]
    for p in sorted((ROOT/'renders').glob('*/QC.json')):
        if p.parent.name in ['repeat_01','01_arrangement'] or p.parent.name.startswith('06_'):continue
        q=json.loads(p.read_text());wav=p.parent/q['file'];peak=0.;count=0;clips=0;ss=np.zeros(2);finite=True;last=np.zeros((1,2));step=0.
        for b in sf.blocks(wav,blocksize=48000,dtype='float64',always_2d=True):
            count+=len(b);peak=max(peak,float(abs(b).max()));clips+=int((abs(b)>=1-1/8388608).sum());finite=finite and bool(np.isfinite(b).all());ss+=b.sum(axis=0);step=max(step,float(abs(np.diff(np.vstack((last,b)),axis=0)).max()));last=b[-1:]
        assert count==q['frames'] and finite and clips==0 and sha(wav)==q['sha256'],str(wav)
        selected.append({'file':str(wav.relative_to(ROOT)),'title':q['title'],'mode':q['mode'],'frames':count,'duration_seconds':q['duration_seconds'],'sha256':q['sha256'],'peak_dbfs':20*math.log10(peak),'clipped_samples':clips,'finite':finite,'mean_dc':list(ss/count),'max_adjacent_sample_step':step,'render_seconds':q['render_seconds'],'peak_process_rss_kib':q['peak_process_rss_kib']})
    assert len(selected)==16
    a=json.loads((ROOT/'renders/01_Carol_of_the_Bits_arrangement/QC.json').read_text());b=json.loads((ROOT/'renders/repeat_01/QC.json').read_text());assert a['sha256']==b['sha256']
    # Window lies entirely inside first Bb4 quarter note (0..0.3846 seconds).
    x,_=sf.read(ROOT/'renders/01_Carol_of_the_Bits_arrangement'/a['file'],start=3200,stop=14000);x=x.mean(axis=1);n=2**18;power=abs(np.fft.rfft(x*np.hanning(len(x)),n));freq=np.fft.rfftfreq(n,1/48000);mask=(freq>430)&(freq<500);fund=float(freq[mask][np.argmax(power[mask])]);assert abs(fund-466.164)<2,fund
    for f in (ROOT/'scores/final_packet_001').glob('*.json'):assert f.read_bytes()==(ROOT/'scores/reproduction_001'/f.name).read_bytes()
    report={'status':'passed numerical file checks; listening and musical review pending','active_audio_files':len(selected),'reproducible_packet_files':11,'deterministic_carol_wav':a['sha256'],'first_carol_note_fft_hz':fund,'expected_Bb4_hz':466.1637615,'files':selected,'maximum_process_rss_kib':max(x['peak_process_rss_kib'] for x in selected),'swap_measurement':'not sampled; do not infer system-wide swap use from RSS','limitations':['Audio has not been auditioned by this agent.','Traditional tune variants, stress and harmonization require independent listening review.','Voice017 backing is source-grid aligned; approved WAV is absent.','Sugar Plum Processor remains score research, not a completed adaptation.']}
    dump(Path(sys.argv[1]),report);print(json.dumps({k:v for k,v in report.items() if k!='files'},indent=2))
if __name__=='__main__':main()
