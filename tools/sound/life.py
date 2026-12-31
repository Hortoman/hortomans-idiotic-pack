"""What moves inside a cry, moment by moment; how his files and mine compare. ridge: how far one screaming line stands out of the rest (his 2.1 to 2.7; a smear of layers 1.6).   python3 life.py"""
import sys
import numpy as np, glob
from throat import *; import warnings; warnings.filterwarnings('ignore')
def mel(m,n=1024,h=220):
    k=(len(m)-n)//h; S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m,n)[::h]*np.hanning(n),axis=1)); f=np.fft.rfftfreq(n,1/SR); e=np.geomspace(150,9000,31); return np.log(np.stack([S[:,(f>=a)&(f<max(b,a+25))].mean(1)+1e-4 for a,b in zip(e[:-1],e[1:])],1))
def life(m):
    """what moves in a cry, moment by moment"""
    M=mel(m); L=M.mean(1); on=L>L.max()-2.5; M=M[on]; 
    if len(M)<12: return None
    d1=np.abs(np.diff(M,axis=0)).mean(); slow=np.abs(M[6:]-M[:-6]).mean(); shape=M-M.mean(1,keepdims=True); travel=shape.std(0).mean()
    P=pitch(m,h=220,n=1024,lo=120); s=P[:,1]>.5; p=np.log2(P[s,0]) if s.sum()>8 else np.zeros(1); dp=np.diff(p); small=np.abs(dp)<.25; jit=np.abs(dp[small]).mean()*1200 if small.any() else 0; jumps=(np.abs(dp)>.35).mean() if len(dp) else 0; rng=(np.percentile(p,95)-np.percentile(p,5))*12 if len(p)>8 else 0
    peak=np.sort(M,1); comb=(peak[:,-3:].mean(1)-np.median(M,1)).mean(); return [d1,slow,travel,jit,jumps,rng,comb,s.mean(),torn(m)]
N='flicker slow travel jitter jumps range ridge voiced torn'.split()
if __name__=='__main__':
    for n in 'orphan cleric amelia fiddle'.split():
        m=load(f'/root/lab/his/{n}.wav').mean(0); R=[life(m[a:b]) for a,b,c in cries(m)][:60]; R=np.array([r for r in R if r]); print(n.ljust(8),' '.join(f'{k}={v:.2f}' for k,v in zip(N,np.median(R,0))))
    for t in ('h1.*','h2.*','h3.*','h4.*','hy.*'):
        R=[]
        for p in glob.glob(f'out/voices/{t}.wav'):
            m=load(p).mean(0); a,b,c=max(cries(m),key=lambda q:q[1]-q[0]); r=life(m[a:b]); R.append(r) if r else 0
        print(t.ljust(8),' '.join(f'{k}={v:.2f}' for k,v in zip(N,np.median(np.array(R),0))))
