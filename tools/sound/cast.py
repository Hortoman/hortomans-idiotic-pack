"""Auditions: measures every outcry of EmoGator into ~/lab/cast.json, for roles.py.   python3 cast.py HOW_MANY (goes on where it stopped)"""
import sys,glob,json,os
import numpy as np, warnings; warnings.filterwarnings('ignore')
from life import *; from throat import *; from multiprocessing import Pool
CAT={'02':'amuse','03':'anger','10':'disgust','11':'distress','12':'ecstasy','15':'fear','19':'pain','24':'sad','27':'shock','30':'triumph'}
def job(p):
    try:
        m=load(p).mean(0); 
        if len(m)<SR*.3: return []
        L=loud(m); base=np.percentile(L,8); out=[]
        clipx=float((np.abs(m)>.985*np.abs(m).max()).mean()); F=np.abs(np.fft.rfft(m))**2; f=np.fft.rfftfreq(len(m),1/SR); roll=float(f[np.searchsorted(np.cumsum(F)/F.sum(),.98)])
        for a,b,c in cries(m,-26,.1,.3)[:4]:
            r=life(m[a:b]); 
            if not r: continue
            P=pitch(m[a:b],lo=90); s=P[:,1]>.5; out.append(dict(f=os.path.basename(p)[:-4],k=CAT[os.path.basename(p)[7:9]],a=round(a/SR,3),b=round(min(len(m),c)/SR,3),long=round((b-a)/SR,2),hz=float(np.median(P[s,0])) if s.any() else 0,top=float(np.percentile(P[s,0],90)) if s.any() else 0,snr=float(L[a//H:b//H].max()-base),clip=clipx,roll=roll,**dict(zip(N,map(float,r))),colour=colour(m[a:b])))
        return out
    except Exception as e: return []
if __name__=='__main__':
    done=json.load(open('/root/lab/cast.json')) if os.path.exists('/root/lab/cast.json') else {}
    F=[p for p in sorted(glob.glob('/root/lab/src/EmoGator/data/mp3/*.mp3')) if os.path.basename(p)[:-4] not in done and os.path.basename(p)[7:9] in CAT][:int(sys.argv[1])]
    with Pool(2) as q:
        for p,o in zip(F,q.imap(job,F,16)): done[os.path.basename(p)[:-4]]=o
    json.dump(done,open('/root/lab/cast.json','w')); print(len(done))
