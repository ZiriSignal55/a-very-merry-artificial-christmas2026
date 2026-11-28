"""Original additive/formant synthesis audition. No recorded voice or external samples."""
import math, wave
from pathlib import Path
import numpy as np

SR=48000
# MIDI note, duration (seconds), vowel. Original audition phrase.
SCORE=[(50,.70,'oo'),(53,.70,'oh'),(57,.85,'ah'),(55,.65,'oh'),(50,1.35,'oo')]
FORMANTS={'oo':(300,870,2240,3000),'oh':(430,900,2450,3200),'ah':(690,1180,2500,3300)}
BANDWIDTH=np.array([100,140,230,350])
WEIGHT=np.array([1.,.63,.34,.13])

def render():
    parts=[]
    phase0=0.
    for midi,duration,vowel in SCORE:
        t=np.arange(round(SR*duration))/SR
        f0=440*2**((midi-69)/12)
        vibrato=1+0.0035*(1-np.exp(-t/.27))*np.sin(2*np.pi*4.8*t)
        phase=phase0+2*np.pi*np.cumsum(f0*vibrato)/SR
        phase0=phase[-1]%(2*np.pi)
        y=np.zeros_like(t)
        for h in range(1,min(70,int((SR/2-500)/f0))+1):
            freq=h*f0
            res=np.sum(WEIGHT*np.exp(-.5*((freq-np.array(FORMANTS[vowel]))/BANDWIDTH)**2))
            amp=(.055+res)/(h**.9)
            y+=amp*np.sin(h*phase+.13*h)
        env=np.minimum(1,t/.075)*np.minimum(1,(duration-t)/.12)
        parts.append(y*env)
    dry=np.concatenate([np.zeros(int(.14*SR)),*parts,np.zeros(int(.55*SR))])
    out=dry.copy()
    for delay,gain in [(0.047,.10),(.083,.07),(.151,.05),(.247,.025)]:
        n=round(delay*SR);out[n:]+=gain*dry[:-n]
    out*=.55/max(abs(out))
    return out

if __name__=='__main__':
    y=render(); pcm=np.rint(np.clip(y,-1,1)*8388607).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    p=Path(__file__).with_suffix('.wav')
    with wave.open(str(p),'wb') as w:
        w.setnchannels(1);w.setsampwidth(3);w.setframerate(SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:
        print(f'{p}: {w.getnframes()/w.getframerate():.2f}s, {w.getframerate()} Hz, {w.getsampwidth()*8}-bit, {w.getnchannels()} channel; peak {20*math.log10(max(abs(y))):.2f} dBFS')
