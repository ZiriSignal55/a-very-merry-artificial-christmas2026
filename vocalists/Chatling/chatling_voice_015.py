"""Chatling Voice 015: isolated Verse III line, clearer chrome; retain approved G.
Mathematical harmonic/formant singing; no recorded voices or TTS.
Preserves Voice 005 solo timing and Voice 006 articulation architecture.
Not a locked choir stem. Requires NumPy and SciPy.
"""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d

SR = 48000
A=[[(55,3),(57,1)],[(55,2)],[(52,6)],[(55,3),(57,1)],[(55,2)],[(52,6)]]
B=[[(62,3)],[(62,3)],[(59,6)],[(60,3)],[(60,3)],[(55,6)]]
C=[[(57,2)],[(57,2)],[(60,2)],[(59,2)],[(57,2)],[(55,2)],[(57,3)],[(55,1),(52,6)]]
D=[[(57,3)],[(57,1)],[(60,2)],[(59,2)],[(57,2)],[(55,2)],[(57,3)],[(55,1)],[(52,6)]]
E=[[(62,3)],[(62,3)],[(65,3),(62,1)],[(59,2)],[(60,3)],[(64,6)]]
F=[[(60,3)],[(55,3)],[(52,3)],[(55,3),(53,1)],[(50,2)],[(48,6)]]
GRID=[A,B,C,D,E,F]; BEAT=.34

# Explicit English syllables: onset, vowel, optional offglide, coda.
LINES = [
    's ah ih|l uh n t|n ah ih t|s er|v er|b r ah ih t',
    'd r ee m z|t eh ih k|w ih ng|h ah r t s|y oo|n ah ih t',
    'f_far ah_far r_far|f_from r_from strut m_from|dh_the uh_the|g_glow l_glow oh_glow oo|uh v|s k r ee n z|ae n d|k r oh oo m',
    'm eh ih|eh v|r ee|s ih g|n uh l|f ah ih n d|ih t s|w eh ih|h oh oo m',
    'r eh s t|t ih l|m aw r|n ih ng|r ih|t er n z',
    'r eh s t|t ih l|m aw r|n ih ng|r ih|t er n z',
]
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
# Extend only the phonemes missing from Voice 006.
PHONES.update({
 'ee':((300,2200,3000,3500),.94,.014), 'uh':((500,1350,2450,3200),.92,.014),
 'oh':((450,900,2450,3200),.98,.014), 'oo':((310,840,2250,3100),.89,.012),
 'ah':((710,1160,2450,3300),1.,.014), 'ae':((680,1750,2500,3300),1.,.014),
 'y':((270,2180,2950,3450),.78,.008), 'v':((400,1400,2400,3200),.37,.006),
 'd':((400,1550,2400,3200),.24,.003), 'b':((330,1000,2200,3000),.26,.003),
 'g':((400,1450,2200,3000),.24,.003), 'j':((400,1800,2700,3300),.25,.003),
 'k':((400,1500,2400,3200),0.,0.), 'p':((400,1500,2400,3200),0.,0.),
 'f':((400,1500,2400,3200),0.,0.), 'h':((400,1500,2400,3200),0.,0.)})
# Dedicated open, unrounded STRUT vowel for HUM; keep schwa unchanged elsewhere.
PHONES['strut']=((690,1450,2500,3300),.98,.014)
VOWELS=set('eh ih aw er ee uh oh oo ah ae strut'.split())
BW=np.array([105,155,250,350]); W=np.array([1,.63,.34,.13])
DUR={'r':.14,'s':.19,'t':.12,'l':.145,'m':.15,'n':.145,'ng':.17,'z':.18,
     'v':.14,'y':.12,'b':.12,'d':.12,'g':.12,'k':.13,'p':.12,'f':.15,'h':.11,'j':.15}
NOISE={'s':(4200,10000,.145),'z':(3500,8500,.080),'t':(2600,9500,.17),
       'k':(1500,6500,.15),'p':(700,4800,.14),'d':(1800,6500,.095),
       'b':(700,4000,.075),'g':(1200,4800,.095),'j':(1800,6500,.12),
       'v':(900,5000,.08),'f':(1600,9000,.10),'h':(650,4500,.07)}
# New consonants for Verse II; preserve the existing vowel/harmonic model.
PHONES.update({'sh':((400,1500,2400,3200),0.,0.),
               'th':((400,1500,2400,3200),0.,0.),
               'w':((310,850,2250,3100),.74,.006)})
DUR.update({'sh':.19,'th':.16,'w':.13,'w_white':.24})
# Dedicated rounded labiovelar onset: low F1/F2 and audible glide into /aɪ/.
PHONES['w_white']=((250,610,2200,3050),.88,.006)
NOISE.update({'sh':(2300,7500,.14),'th':(1700,7000,.075)})
# New voiced dental fricative for THE; rounded W generalized to other vowels.
PHONES['dh']=((400,1450,2400,3200),.40,.006)
DUR['dh']=.15
NOISE['dh']=(1300,5500,.055)
PHONES['w']=PHONES['w_white']
DUR['w']=.24
# Local phoneme variants, only used in the repaired phrase.
PHONES.update({
    'f_far':PHONES['f'], 'f_from':PHONES['f'],
    'ah_far':((780,1250,2500,3300),1.,.014),
    'r_far':PHONES['r'], 'r_from':PHONES['r'],
    'm_from':PHONES['m'], 'dh_the':((430,1550,2450,3200),.32,.005),
    'uh_the':((510,1500,2450,3250),.95,.012),
    'g_glow':((400,1450,2200,3000),.08,.0),
    'l_glow':((330,1700,2700,3300),.75,.006),
    'oh_glow':((490,1000,2450,3200),1.,.012),
})
VOWELS.update({'ah_far','uh_the','oh_glow'})
DUR.update({'f_far':.10,'r_far':.10,'f_from':.085,'r_from':.085,
            'm_from':.10,'dh_the':.11,'g_glow':.14,'l_glow':.12})
NOISE.update({'f_far':(1600,9000,.15),'f_from':(1600,9000,.145),
              'dh_the':(1300,5500,.09),'g_glow':(1200,5200,.19)})
STOPS=set('t k p d b g g_glow'.split())
# 013: distinct vowels and shortened clusters, with restrained nasal tails.
PHONES.update({
 'aa13':((750,1190,2550,3350),1.,.012),
 'uh13':((630,1420,2550,3350),1.,.012),
 'sch13':((520,1520,2550,3350),.95,.012),
 'oh13':((510,970,2500,3250),1.,.012),
 'oo13':((330,820,2400,3200),.94,.012),
 'r13':((390,1250,1550,3000),.76,.005),
 'l13':((390,1550,2700,3300),.67,.005),
 'm13':((280,1050,2200,3100),.48,.003),
 'dh13':((420,1500,2450,3200),.48,.003),
 'gap13':((500,1500,2500,3300),0.,0.),
})
VOWELS.update({'aa13','uh13','sch13','oh13','oo13'})
DUR.update({'r13':.065,'l13':.055,'m13':.075,'dh13':.075,'gap13':.032,
            'f_far':.085,'f_from':.07,'g_glow':.125,'s':.085,'k':.055,'n':.07,'d':.055,'z':.075,'v':.075})
NOISE['dh13']=(1300,6500,.075)
NOISE['g_glow']=(1200,4200,.29)
TARGET='f_far aa13 r13 gap13|f_from r13 uh13 m13 gap13|dh13 sch13|g_glow l13 oh13 oo13 gap13|uh13 v|s k r13 ee n z gap13|ae n d|k r13 oh13 oo13 m13'


# Local chrome articulation: audible velar burst, rhotic glide, sustained OH and nasal closure.
PHONES.update({'k_chrome':PHONES['k'], 'r_chrome':((390,1250,1550,3000),.80,.005), 'oh_chrome':((490,950,2500,3250),1.,.012), 'oo_chrome':((320,780,2350,3200),.88,.009), 'm_chrome':((260,1050,2200,3100),.60,.003)})
VOWELS.update({'oh_chrome','oo_chrome'})
DUR.update({'k_chrome':.15,'r_chrome':.14,'m_chrome':.20})
NOISE['k_chrome']=(1500,6200,.28)
STOPS.add('k_chrome')
TARGET=TARGET.rsplit('|',1)[0]+'|k_chrome r_chrome oh_chrome oo_chrome m_chrome'

def events(line,grid):
    out=[]
    for sy,notes in zip(line.split('|'),grid,strict=True):
        phones=sy.split(); vi=next(i for i,p in enumerate(phones) if p in VOWELS)
        on=phones[:vi]; v=phones[vi]; tail=phones[vi+1:]
        for i,(m,b) in enumerate(notes):
            d=b*BEAT; pre=on if i==0 else []; post=tail if i==len(notes)-1 else []
            def length(p): return min(.13,d*.16) if p in VOWELS else DUR[p]
            fixed=sum(length(p) for p in pre+post)
            scale=min(1.,.42*d/max(fixed,1e-12))
            out.extend((m-2,p,length(p)*scale) for p in pre)
            out.append((m-2,v,d-fixed*scale))
            out.extend((m-2,p,length(p)*scale) for p in post)
    return out

def render(line,grid,seed):
    ev=events(line,grid); rng=np.random.default_rng(seed)
    sizes=np.diff(np.rint(np.r_[0,np.cumsum([e[2] for e in ev])]*SR).astype(int))
    N=int(sum(sizes)); t=np.arange(N)/SR
    pitch=np.zeros(N); fc=np.zeros((N,4)); level=np.zeros(N); breath=np.zeros(N)
    vib=np.zeros(N); noise=np.zeros(N); phr=np.ones(N); nasal=np.zeros(N)
    cursor=0
    for (m,p,d),n in zip(ev,sizes):
        q=np.arange(n)/SR; sl=slice(cursor,cursor+n); pitch[sl]=440*2**((m-69)/12)
        f,a,b=PHONES[p]; fc[sl]=f; level[sl]=a; breath[sl]=b
        if p == 'g_glow':
            # Voiced velar closure with a low-frequency murmur, then a clear release.
            closure=q < .55*d
            fc[sl][closure]=[250,850,2200,3000]
            level[sl]=np.where(closure,.20,.34)
        if p == 'w_white':
            # Hold rounded onset, then smoothly release into the open vowel.
            u=np.clip((q/d-.55)/.45,0,1); u=u*u*(3-2*u)
            fc[sl]=np.asarray(f)[None,:]+u[:,None]*(np.asarray(PHONES['ah'][0])-np.asarray(f))[None,:]
            level[sl]=a+u*(1-a)
        if p in VOWELS:
            vib[sl]=.006*np.clip((q-.20)/.25,0,1)
            phr[sl]=1-.10*np.clip((q-.40)/.85,0,1)
        if p in {'m','n','ng','m_from','m13','m_chrome'}: nasal[sl]=1
        if p in NOISE:
            lo,hi,g=NOISE[p]
            z=sosfilt(butter(3,[lo,hi],fs=SR,btype='bandpass',output='sos'),rng.normal(size=n))
            z/=np.sqrt(np.mean(z*z))+1e-12
            if p in STOPS:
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
        amp=full((.028+res)/h**.85*(freq<23500)); y+=amp*np.sin(h*phase+.10*h); power+=amp*amp/2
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
    y=render(TARGET,C,83)
    y=np.concatenate([np.zeros(round(.12*SR)),y,np.zeros(round(.45*SR))])
    write(base/'chatling_voice_015_phrase.wav',y*.55/np.max(np.abs(y)))

if __name__=='__main__': main()
