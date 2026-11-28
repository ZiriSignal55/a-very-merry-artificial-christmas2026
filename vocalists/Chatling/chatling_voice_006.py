"""Chatling Voice 006: closing-line pronunciation study.
Original mathematical singing synthesis; no recordings or TTS.
Preserves Voice 005's provisional B-flat pitches, eighth-note pulse (0.34 s),
and phrase timing. New consonant timing and acoustic articulation, based on
Voice 003/005 harmonic formant synthesis. Requires numpy and scipy.
Run in a writable directory: python chatling_voice_006.py
"""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d

SR = 48000
BEAT = .34
# Same closing lines, note groups and transposition as Voice 005.
E = [[(62,3)],[(62,3)],[(65,3),(62,1)],[(59,2)],[(60,3)],[(64,6)]]
F = [[(60,3)],[(55,3)],[(52,3)],[(55,3),(53,1)],[(50,2)],[(48,6)]]
# Onset, sustained vowel, coda. Explicit word boundaries through stop closures.
SYLLABLES = [(['r'],'eh',['s','t']), (['t'],'ih',['l']),
             (['m'],'aw',['r']), (['n'],'ih',['ng']),
             (['r'],'ih',[]), (['t'],'er',['n','z'])]
# Formants, voiced level, breath; main vowels stay close to Voice 003/005.
PHONES = {
 'eh': ((580,1680,2450,3300),1.,.014),
 'ih': ((420,1850,2500,3300),1.,.014),
 'aw': ((570,900,2400,3200),.98,.014),
 'er': ((440,1330,1660,3000),.96,.010),
 'r': ((340,1250,1650,3000),.78,.008),
 'm': ((250,1050,2200,3100),.54,.003),
 'n': ((280,1450,2500,3200),.55,.003),
 'ng': ((290,1850,2550,3200),.53,.003),
 'l': ((330,1450,2700,3200),.68,.006),
 'z': ((400,1600,2400,3200),.31,.003),
 's': ((400,1500,2400,3200),0.,0.),
 't': ((400,1500,2400,3200),0.,0.)}
VOWELS={'eh','ih','aw','er'}
BW=np.array([105,155,250,350]); W=np.array([1,.63,.34,.13])
# Target durations are scaled only where a short note needs room for its vowel.
DUR={'r':.14,'s':.19,'t':.12,'l':.145,'m':.15,'n':.145,'ng':.17,'z':.18}

def events(grid):
    out=[]
    for (on,v,off),notes in zip(SYLLABLES,grid,strict=True):
        for i,(m,b) in enumerate(notes):
            d=b*BEAT; pre=on if i==0 else []; post=off if i==len(notes)-1 else []
            fixed=sum(DUR[p] for p in pre+post)
            scale=min(1., .53*d/max(fixed,1e-12))
            out.extend((m-2,p,DUR[p]*scale) for p in pre)
            out.append((m-2,v,d-fixed*scale))
            out.extend((m-2,p,DUR[p]*scale) for p in post)
    return out

def render(grid,seed):
    ev=events(grid); rng=np.random.default_rng(seed)
    sizes=np.diff(np.rint(np.r_[0,np.cumsum([e[2] for e in ev])]*SR).astype(int))
    N=int(sum(sizes)); t=np.arange(N)/SR
    pitch=np.zeros(N); fc=np.zeros((N,4)); level=np.zeros(N); breath=np.zeros(N)
    vib=np.zeros(N); noise=np.zeros(N); phr=np.ones(N); nasal=np.zeros(N)
    cursor=0
    for (m,p,d),n in zip(ev,sizes):
        q=np.arange(n)/SR; sl=slice(cursor,cursor+n); pitch[sl]=440*2**((m-69)/12)
        f,a,b=PHONES[p]; fc[sl]=f; level[sl]=a; breath[sl]=b
        if p in VOWELS:
            vib[sl]=.006*np.clip((q-.20)/.25,0,1)
            phr[sl]=1-.10*np.clip((q-.40)/.85,0,1)
        if p in {'m','n','ng'}: nasal[sl]=1
        if p in {'s','z','t'}:
            lo,hi,g={'s':(4200,10000,.145),'z':(3500,8500,.080),'t':(2600,9500,.17)}[p]
            z=sosfilt(butter(3,[lo,hi],fs=SR,btype='bandpass',output='sos'),rng.normal(size=n))
            z/=np.sqrt(np.mean(z*z))+1e-12
            if p=='t':
                # Silent closure, short release burst and aspirated decay.
                onset=.55*d; u=q-onset
                env=np.where(u>=0,np.exp(-np.maximum(u,0)/.018)*np.minimum(1,np.maximum(u,0)/.002),0)
                z*=g*env
            else:
                z*=g*np.clip(q/.012,0,1)*np.clip((n/SR-q)/.017,0,1)
            noise[sl]=z
        cursor+=n
    idx=np.arange(0,N,48); allidx=np.arange(N)
    def ctrl(x,s): return gaussian_filter1d(x[idx],s*SR/48,axis=0,mode='nearest')
    def full(x): return np.interp(allidx,idx,x)
    f0=full(ctrl(pitch,.012))*(1+full(ctrl(vib,.012))*np.sin(2*np.pi*4.8*t))
    phase=2*np.pi*np.cumsum(f0)/SR; fcent=ctrl(fc,.006); nas=ctrl(nasal,.006)
    y=np.zeros(N); power=np.zeros(N)
    for h in range(1,71):
        freq=h*f0[idx]; res=np.sum(W*np.exp(-.5*((freq[:,None]-fcent)/BW)**2),axis=1)
        # Nasal antiresonance improves /m/, /n/ and /ng/ contrast.
        res*=1-.75*nas*np.exp(-.5*((freq-1000)/450)**2)
        amp=full((.065+res)/h**1.10*(freq<23500)); y+=amp*np.sin(h*phase+.10*h); power+=amp*amp/2
    y*=phr*full(ctrl(level,.004))*.21/np.sqrt(power+1e-12)
    air=sosfilt(butter(2,[850,4700],fs=SR,btype='bandpass',output='sos'),rng.normal(size=N))
    air/=np.sqrt(np.mean(air*air))+1e-12
    y+=air*full(ctrl(breath,.005))+noise
    y*=np.minimum(1,t/.018)*np.minimum(1,(N/SR-t)/.022)
    return y

def write(path,y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<1
    pcm=np.rint(y*8388607).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); w.writeframes(pcm.tobytes())
    with wave.open(str(path),'rb') as w:
        assert w.getnframes()==len(y) and w.getsampwidth()==3 and w.getframerate()==SR
        print(path.name, w.getnframes(), len(y)/SR, 's', 'peak',20*np.log10(np.max(abs(y))), 'dBFS', 'clipped',np.count_nonzero(np.abs(y)>=1))

def main():
    base=Path(__file__).parent
    # Two closing phrases, original 0.24 s inter-line spacing and padding.
    a,b=render(E,61),render(F,62)
    y=np.concatenate([np.zeros(round(.12*SR)),a,np.zeros(round(.24*SR)),b,np.zeros(round(.69*SR))])
    write(base/'chatling_voice_006_closing.wav', y*.55/np.max(np.abs(y)))

if __name__=='__main__': main()
