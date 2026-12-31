"""Which amp through which speaker comes nearest to the guitars of a song? A riff of mine, ten amps, seventy speakers, the 16 numbers of colour from 250 Hz to 6 kHz. python3 audition.py"""
import sys,json,glob; HERE=__import__('pathlib').Path(__file__).parent; sys.path.insert(0,str(HERE))
import real as R, metal as M, numpy as np
from pathlib import Path
from dissect import COLOUR
SH={'m':(0,7),'o':(0,7,12),'s':(0,),'d':(0,1),'t':(0,6,12)}
def part(riff,step,root):
    N,L=M.read(riff,step,root); y=np.zeros(int(L*2400)+4800,'f'); rng=np.random.default_rng(3)
    for t,l,m,k in N:
        n=int(l*2400)
        for j,c in enumerate(SH.get(k,(0,))): 
            s=R.stroke(m+c,n+300,rng=rng); s=R.palm(s) if k=='m' else s; i=int(t*2400)+j*200; y[i:i+len(s)]+=s[:len(y)-i]*np.concatenate([np.ones(n),np.linspace(1,0,300)])
    return y/2
P={'blood_and_thunder':part("0m 0m 0m 3o - 0m 0m 6o - 0m 0m 5o - 3m 3m 1o "*4,1.625,33),'raining_blood':part("0s 0s 0s 0s 6s 6s 6s 6s 7s 7s 5s 5s 1s 1s 1s 1s 0m 0m 0m 0m 0m 0m 1o - 4m 4m 4m 4m 6o - 5o - "*3,1.75,39),'repulsive':part("0o - - - - - - - - - - - 1o - - - 8o - - - - - - - 7o - - - - - - - "*2,2.25,32),'through_silver':part("0o - - - - - 1o - - - - - 0o - - - 0d - - 0m 0m - 7t - - - 6o - - - 1o - "*2,2.3,32)}
cabs=[str(Path(p).relative_to(R.LAB/'Speaker-Cabinets-IRs')) for g in ('Kalthallen/*V30*.wav','[[]SP[]] NGL*/*New*.wav','[[]SP[]] MB Trad*/*.wav','[[]SP[]] MSH*/*.wav','Orange_Custom*/*57*.wav','Rectifier*/*.wav','Marshall_JCM900_S*/*.wav') for p in sorted(glob.glob(str(R.LAB/'Speaker-Cabinets-IRs'/g)))[:14]]
amps=['Helga B 5150 BlockLetter - Boosted','Helga B 6505+ Red ch - MXR Drive','Helga B 6534+ OD808','Helga B III Red - 805 Boost','Helga B JSX Ultra - OD808','Helga B XXX-6L6-OD808-ESR0015','Mikhail K SovtekMIG50 + ThroneTorcher','Mikhail K SovtekMIG50 + DOD FX56B','Peter N HM-2_SWEDE_Std_ESR-0.0034','Helga B JSX-Crunch-OD808-ESR0,007']
def col(y): S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y,4096)[::2048]*np.hanning(4096),axis=1))**2; ep=S.sum(0); f=np.fft.rfftfreq(4096,1/48000); return np.array([10*np.log10(ep[(f>=q/2**.25)&(f<q*2**.25)].mean()+1e-12) for q in COLOUR])
from scipy.signal import fftconvolve
for song,d in P.items():
    want=np.mean([s['colour'] for s in json.load(open(HERE / f'cards/{song}.json'))['sections'] if s['loud']>-3],0); res=[]
    x=R.filt(d,70,'high',1); x=x+.47*R.filt(x,1500,'high',1)
    for a in amps:
        y=R.net(a)(np.clip(x*.32,-1,1)); 
        for c in cabs: 
            z=col(fftconvolve(y,R.box(c))); e=(z-want)[5:15]; res.append((float(e.std()),a[:34],c[-46:]))
    res.sort(); print(song); [print('   ',round(r[0],2),*r[1:],sep=' | ') for r in res[:7]]; seen=set(); [ (seen.add(r[1]),print('     best of',round(r[0],2),r[1],'|',r[2])) for r in res if r[1] not in seen]
