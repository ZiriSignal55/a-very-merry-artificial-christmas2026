"""Chatling 002: original formant-synthesized 'Merry Christmas' audition.
No recorded speech, TTS or external samples. Requires numpy and scipy.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import wave
SR=48000
# MIDI, syllable, phone durations in seconds. Original four-note melody.
SCORE=[(50,'Mer',[('m',.14),('eh',.46),('r',.11)]),
       (53,'ry',[('r',.07),('ee',.50)]),
       (57,'Christ',[('k',.08),('r',.10),('ih',.64),('s',.13)]),
       (50,'mas',[('m',.15),('uh',.90),('s',.19)])]
F={'m':(250,1050,2200,3100),'eh':(580,1680,2450,3300),'r':(340,1250,1650,3000),'ee':(300,2200,3000,3500),'ih':(420,1850,2500,3300),'uh':(500,1350,2450,3200)}
BW=np.array([100,150,250,350]); W=np.array([1,.63,.34,.13])
LEVEL={'m':.48,'r':.72,'eh':1,'ee':.94,'ih':1,'uh':1}
def render():
    rng=np.random.default_rng(19); parts=[]; phase=0.
    for midi,word,phones in SCORE:
        f0=440*2**((midi-69)/12); elapsed=0.
        for i,(p,d) in enumerate(phones):
            n=round(d*SR); t=np.arange(n)/SR
            if p in F:
                freq=f0*(1+.0035*(1-np.exp(-(t+elapsed)/.27))*np.sin(2*np.pi*4.8*(t+elapsed)))
                ph=phase+2*np.pi*np.cumsum(freq)/SR; phase=ph[-1]%(2*np.pi)
                centers=np.tile(np.array(F[p],float),(n,1))
                if i and phones[i-1][0] in F:
                    mix=np.clip(t/.045,0,1)[:,None]; centers=centers*mix+np.array(F[phones[i-1][0]])*(1-mix)
                if i+1<len(phones) and phones[i+1][0] in F:
                    mix=np.clip((t-d+.045)/.045,0,1)[:,None]; centers=centers*(1-mix)+np.array(F[phones[i+1][0]])*mix
                y=np.zeros(n)
                for h in range(1,min(70,int(23500/(f0*1.004)))+1):
                    res=np.sum(W*np.exp(-.5*((h*f0-centers)/BW)**2),axis=1)
                    y+=(.055+res)/h**.9*np.sin(h*ph+.13*h)
                y*=LEVEL[p]*.23/(np.sqrt(np.mean(y*y))+1e-10)
                y*=np.minimum(1,t/.012)*np.minimum(1,(d-t)/.016)
            else:
                lo,hi=(4200,10500) if p=='s' else (1200,6500)
                y=sosfilt(butter(3,[lo,hi],fs=SR,btype='bandpass',output='sos'),rng.normal(size=n))
                y*= (.065 if p=='s' else .08)/(np.sqrt(np.mean(y*y))+1e-10)
                if p=='k': y*=np.exp(-((t-.025)/.013)**2)
                else: y*=np.minimum(1,t/.025)*np.minimum(1,(d-t)/.04)
            parts.append(y); elapsed+=d
    dry=np.concatenate([np.zeros(round(.12*SR)),*parts,np.zeros(round(.45*SR))]); out=dry.copy()
    for delay,gain in [(0.047,.08),(.083,.05),(.151,.035),(.247,.015)]:
        n=round(delay*SR); out[n:]+=gain*dry[:-n]
    return out*.65/np.max(np.abs(out))
if __name__=='__main__':
    y=render(); pcm=np.rint(y*8388607).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    p=Path(__file__).with_suffix('.wav')
    with wave.open(str(p),'wb') as w:
        w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w: print(w.getparams(), 'seconds',w.getnframes()/SR,'peak',np.max(np.abs(y)), 'clipped',np.count_nonzero(np.abs(y)>=1))
