"""Chatling Voice 004: O Llama, Ye Faithful, first phrase.
Uses the public-domain ADESTE FIDELES melody in F major.
All sounds generated mathematically; no samples or TTS. NumPy, SciPy.
Run: python chatling_voice_004.py
"""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d

SR=48000
# MIDI note, syllable, phoneme durations. F3 F3 C3 F3 G3 C4.
SCORE=[(53,'O',[('oh',.42),('oo',.13)]),
       (53,'Lla',[('l',.085),('ah',.43)]),
       (48,'ma',[('m',.12),('uh',.41)]),
       (53,'ye',[('y',.07),('ee',.48)]),
       (55,'faith',[('f',.085),('eh',.62),('ih',.18),('th',.085)]),
       (60,'ful',[('f',.08),('uh',.67),('dark_l',.22)])]
# Formant centers Hz, relative voiced amplitude, breath noise contribution.
PHONES={'m':((250,1050,2200,3100),.44,.008),
        'eh':((580,1680,2450,3300),1.,.018),
        'r':((340,1250,1650,3000),.73,.012),
        'ee':((300,2200,3000,3500),.94,.018),
        'ih':((420,1850,2500,3300),1.,.018),
        'uh':((500,1350,2450,3200),.92,.018),
        'oh':((450,900,2450,3200),.98,.018),
        'oo':((310,840,2250,3100),.89,.016),
        'ah':((710,1160,2450,3300),1.,.018),
        'l':((330,1450,2700,3200),.66,.010),
        'dark_l':((340,900,2450,3100),.55,.010),
        'y':((270,2180,2950,3450),.78,.012)}
BW=np.array([105,155,250,350]); W=np.array([1,.63,.34,.13])

def smooth(x,seconds):
    # Smooth control signals on a 1 kHz grid for computational efficiency.
    step=48; idx=np.arange(0,len(x),step)
    return np.interp(np.arange(len(x)),idx,gaussian_filter1d(x[idx],seconds*SR/step,mode='nearest'))

def render():
    rng=np.random.default_rng(19)
    pitch=[]; centers=[]; levels=[]; breaths=[]; noise=[]; vib=[]; phr=[]
    for midi,syll,phones in SCORE:
        elapsed=0
        for p,d in phones:
            n=round(d*SR); t=np.arange(n)/SR; q=t+elapsed
            base=440*2**((midi-69)/12)
            # Delayed vibrato, about +/- 10 cents at full depth.
            pitch.extend(np.full(n,base)); vib.extend(.006*np.clip((q-.20)/.25,0,1))
            f,a,b=PHONES.get(p,((400,1500,2400,3200),0.,0.))
            centers.extend([f]*n); levels.extend(np.full(n,a)); breaths.extend(np.full(n,b))
            phr.extend(1-.10*np.clip((q-.40)/.85,0,1))
            z=np.zeros(n)
            if p in ('s','k','f','th'):
                band={'s':(4200,10000),'k':(1500,6000),'f':(1600,9000),'th':(2000,6500)}[p]
                z=sosfilt(butter(3,band,fs=SR,btype='bandpass',output='sos'),rng.normal(size=n))
                z/=np.sqrt(np.mean(z*z))+1e-12
                if p=='k': z*=.095*np.exp(-((t-.032)/.009)**2)
                else: z*={'s':.072,'f':.055,'th':.045}[p]*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.017)
            noise.extend(z); elapsed+=d
    pitch=smooth(np.array(pitch),.012); levels=smooth(np.array(levels),.009)
    centers=np.array(centers,float); centers=np.column_stack([smooth(centers[:,i],.012) for i in range(4)])
    vib=smooth(np.array(vib),.012); t=np.arange(len(pitch))/SR
    f0=pitch*(1+vib*np.sin(2*np.pi*4.8*t))
    phase=2*np.pi*np.cumsum(f0)/SR
    # Resonant harmonic source; normalized by theoretical local RMS, not per phoneme.
    y=np.zeros(len(t)); power=np.zeros(len(t))
    for h in range(1,71):
        freq=h*f0
        res=np.sum(W*np.exp(-.5*((freq[:,None]-centers)/BW)**2),axis=1)
        amp=(.065+res)/h**1.10
        y+=amp*np.sin(h*phase+.10*h); power+=amp*amp/2
    y*=np.array(phr)*levels*.21/np.sqrt(power+1e-12)
    # Filtered aspiration mixed under voiced segments, then mathematical consonants.
    air=sosfilt(butter(2,[850,4700],fs=SR,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    air/=np.sqrt(np.mean(air*air))+1e-12
    y+=air*smooth(np.array(breaths),.008)+np.array(noise)
    y*=np.minimum(1,t/.032)*np.minimum(1,(len(t)/SR-t)/.032)
    dry=np.concatenate([np.zeros(round(.12*SR)),y,np.zeros(round(.45*SR))]); room=dry.copy()
    for delay,gain in [(0.047,.065),(.083,.042),(.151,.023),(.247,.012)]:
        n=round(delay*SR); room[n:]+=gain*dry[:-n]
    gain=.65/max(np.max(np.abs(room)),np.max(np.abs(dry)))
    return dry*gain,room*gain

def write(path,y):
    assert np.all(np.isfinite(y)) and np.max(np.abs(y))<1
    pcm=np.rint(y*8388607).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(3);w.setframerate(SR);w.writeframes(pcm.tobytes())
    with wave.open(str(path),'rb') as w:
        assert w.getnframes()==len(y) and w.getsampwidth()==3 and w.getframerate()==SR
        print(path.name, f'{len(y)/SR:.2f} s; peak {20*np.log10(np.max(np.abs(y))):.2f} dBFS; clipped 0')

if __name__=='__main__':
    dry,room=render(); base=Path(__file__).parent
    write(base/'chatling_voice_004_dry.wav',dry)
    write(base/'chatling_voice_004.wav',room)
