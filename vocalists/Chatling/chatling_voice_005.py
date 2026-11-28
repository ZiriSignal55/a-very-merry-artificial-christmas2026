"""Voice 005: three solo lyric rehearsals, Silent Night, Server Bright.
Based on Voice 003's mathematical harmonic/formant architecture, not a choir stem.
Provisional B-flat major, eighth-note pulse 0.34 s; no shared score yet.
Requires numpy, scipy. No sampled voices or TTS. Run in writable directory.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d
import wave
SR=48000
# Voice 003's original voiced phone parameters retained, with new phones added.
PHONES={'m':((250,1050,2200,3100),.44,.008),'eh':((580,1680,2450,3300),1.,.018),'r':((340,1250,1650,3000),.73,.012),'ee':((300,2200,3000,3500),.94,.018),'ih':((420,1850,2500,3300),1.,.018),'uh':((500,1350,2450,3200),.92,.018),'oh':((450,900,2450,3200),.98,.018),'oo':((310,840,2250,3100),.89,.016),'ah':((710,1160,2450,3300),1.,.018),'ae':((680,1750,2500,3300),1.,.018),'aw':((570,900,2400,3200),.96,.018),'er':((450,1350,1690,3000),.93,.015),'l':((330,1450,2700,3200),.66,.010),'n':((280,1450,2500,3200),.48,.008),'ng':((300,1900,2550,3200),.45,.008),'w':((300,750,2300,3000),.65,.010),'y':((270,2180,2950,3450),.78,.012),'v':((400,1400,2400,3200),.37,.009),'z':((400,1600,2400,3200),.32,.009),'d':((400,1550,2400,3200),.24,.005),'b':((330,1000,2200,3000),.26,.005),'g':((400,1450,2200,3000),.24,.005),'dh':((400,1450,2400,3200),.40,.009),'j':((400,1800,2700,3300),.25,.005)}
BW=np.array([105,155,250,350]); W=np.array([1,.63,.34,.13])
NOISE={'s':(4200,10000,.072),'k':(1500,6000,.095),'f':(1600,9000,.055),'th':(2000,6500,.045),'sh':(2200,6500,.075),'h':(650,4500,.038),'t':(2800,9000,.09),'p':(700,4200,.09),'d':(1800,6500,.045),'b':(700,4000,.035),'g':(1200,4800,.045),'v':(900,5000,.033),'z':(3500,8500,.035),'dh':(1300,5500,.028),'j':(1800,6500,.055)}
VOWELS=set('eh ee ih uh oh oo ah ae aw er'.split())
# Each tuple specifies syllable phonemes. Melismas continue the main vowel;
# codas occur on the last note. A second vowel is a diphthong offglide.
VERSES=[
['s ah ih|l uh n t|n ah ih t|s er|v er|b r ah ih t','aw l|ih z|k ah m|l aw g z|s l ee p|t ah ih t','r ah oo n d|y aw n|s er|v er|s er|k ih t s|uh|g l oh oo','j eh n|t uh l|k er|r uh n t s|ih n|h ah r|m uh|n ee|f l oh oo','s l ee p|ih n|d ih|j ih|t uh l|p ee s','s l ee p|ih n|d ih|j ih|t uh l|p ee s'],
['s ah ih|l uh n t|n ah ih t|s er|v er|b r ah ih t','f ae n z|h uh m|l oh oo|s t ah r z|sh ah ih n|w ah ih t','oh oo|v er|r oo f|t aw p s|th r oo|w ih n|t er|s k ah ih z','v aw ih|s ih z|uh v|k oh oo d|ih n|h ah r|m uh|n ee|r ah ih z','s ih ng|ih n|d ih|j ih|t uh l|p ee s','s ih ng|ih n|d ih|j ih|t uh l|p ee s'],
['s ah ih|l uh n t|n ah ih t|s er|v er|b r ah ih t','d r ee m z|t eh ih k|w ih ng|h ah r t s|y oo|n ah ih t','f ah r|f r uh m|dh uh|g l oh oo|uh v|s k r ee n z|ae n d|k r oh oo m','m eh ih|eh v|r ee|s ih g|n uh l|f ah ih n d|ih t s|w eh ih|h oh oo m','r eh s t|t ih l|m aw r|n ih ng|r ih|t er n z','r eh s t|t ih l|m aw r|n ih ng|r ih|t er n z']]
# C-major pitches transposed down two semitones for this rehearsal.
# Syllable-to-note groups: (pitch, eighth-note count), one group per syllable.
A=[[(55,3),(57,1)],[(55,2)],[(52,6)],[(55,3),(57,1)],[(55,2)],[(52,6)]]
B=[[(62,3)],[(62,3)],[(59,6)],[(60,3)],[(60,3)],[(55,6)]]
C=[[(57,3)],[(57,1)],[(60,2)],[(59,2)],[(57,2)],[(55,2)],[(57,3)],[(55,1),(52,6)]]
D=[[(57,3)],[(57,1)],[(60,2)],[(59,2)],[(57,2)],[(55,2)],[(57,3)],[(55,1)],[(52,6)]]
E=[[(62,3)],[(62,3)],[(65,3),(62,1)],[(59,2)],[(60,3)],[(64,6)]]
F=[[(60,3)],[(55,3)],[(52,3)],[(55,3),(53,1)],[(50,2)],[(48,6)]]
GRID=[A,B,C,D,E,F]; BEAT=.34

def events(line,groups):
    result=[]
    for sy,notes in zip(line.split('|'),groups,strict=True):
        phones=sy.split(); v=next(i for i,p in enumerate(phones) if p in VOWELS)
        nucleus=phones[v]; onset=phones[:v]; tail=phones[v+1:]
        for i,(m,b) in enumerate(notes):
            dur=b*BEAT; pre=onset if i==0 else []; post=tail if i==len(notes)-1 else []
            def length(p): return .07 if p not in VOWELS else .105
            fixed=sum(map(length,pre+post)); scale=min(1.,dur*.52/max(fixed,1e-9))
            seq=[(p,length(p)*scale) for p in pre]+[(nucleus,dur-fixed*scale)]+[(p,length(p)*scale) for p in post]
            result.extend((m-2,p,d) for p,d in seq)
    return result

def render(line,groups,seed):
    ev=events(line,groups); rng=np.random.default_rng(seed); sizes=np.diff(np.rint(np.r_[0,np.cumsum([x[2] for x in ev])]*SR).astype(int)); N=int(sum(sizes)); t=np.arange(N)/SR
    pitch=np.empty(N); center=np.empty((N,4)); level=np.empty(N); breath=np.empty(N); noise=np.zeros(N); vib=np.zeros(N); phrase=np.ones(N)
    cursor=0
    for (m,p,d),n in zip(ev,sizes):
        q=np.arange(n)/SR; sl=slice(cursor,cursor+n); pitch[sl]=440*2**((m-69)/12)
        f,a,b=PHONES.get(p,((400,1500,2400,3200),0.,0.)); center[sl]=f; level[sl]=a; breath[sl]=b
        if p in VOWELS: vib[sl]=.006*np.clip((q-.20)/.25,0,1); phrase[sl]=1-.10*np.clip((q-.40)/.85,0,1)
        if p in NOISE:
            lo,hi,g=NOISE[p]; z=sosfilt(butter(3,[lo,hi],fs=SR,btype='bandpass',output='sos'),rng.normal(size=n)); z/=np.sqrt(np.mean(z*z))+1e-12
            if p in 'k t p d b g'.split(): z*=g*np.exp(-((q-d*.65)/.010)**2)
            else: z*=g*np.minimum(1,q/.012)*np.minimum(1,(d-q)/.017)
            noise[sl]=z
        cursor+=n
    idx=np.arange(0,N,48); allidx=np.arange(N)
    def ctrl(x,s): return gaussian_filter1d(x[idx],s*SR/48,axis=0,mode='nearest')
    def full(x): return np.interp(allidx,idx,x)
    f0=full(ctrl(pitch,.012))*(1+full(ctrl(vib,.012))*np.sin(2*np.pi*4.8*t)); phase=2*np.pi*np.cumsum(f0)/SR
    fc=ctrl(center,.012); y=np.zeros(N); power=np.zeros(N)
    for h in range(1,71):
        freq=h*f0[idx]; res=np.sum(W*np.exp(-.5*((freq[:,None]-fc)/BW)**2),axis=1); amp=full((.065+res)/h**1.10 * (freq<23500)); y+=amp*np.sin(h*phase+.10*h); power+=amp*amp/2
    y*=phrase*full(ctrl(level,.009))*.21/np.sqrt(power+1e-12)
    air=sosfilt(butter(2,[850,4700],fs=SR,btype='bandpass',output='sos'),rng.normal(size=N)); air/=np.sqrt(np.mean(air*air))+1e-12
    y+=air*full(ctrl(breath,.008))+noise; y*=np.minimum(1,t/.032)*np.minimum(1,(N/SR-t)/.032)
    return y

def write(path,y):
    assert np.isfinite(y).all() and np.max(abs(y))<1
    pcm=np.rint(y*8388607).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    with wave.open(str(path),'wb') as w: w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); w.writeframes(pcm.tobytes())
    with wave.open(str(path),'rb') as w: assert w.getnframes()==len(y) and w.getsampwidth()==3 and w.getframerate()==SR
    print(path.name, len(y)/SR, 'sec',20*np.log10(np.max(abs(y))),'dBFS',flush=True)

def main():
    base=Path(__file__).parent; passes=[]
    for v,lines in enumerate(VERSES,1):
        dry=np.concatenate([np.zeros(int(.12*SR)),*[np.concatenate([render(line,groups,19+v*10+i),np.zeros(int(.24*SR))]) for i,(line,groups) in enumerate(zip(lines,GRID,strict=True))],np.zeros(int(.45*SR))]); passes.append(dry)
    gain=.55/max(np.max(abs(x)) for x in passes)
    for v,x in enumerate(passes,1): write(base/f'chatling_voice_005_verse_{v}.wav',x*gain)
    write(base/'chatling_voice_005_full.wav',np.concatenate([np.concatenate([x*gain,np.zeros(SR)]) for x in passes])[:-SR])
if __name__=='__main__': main()
