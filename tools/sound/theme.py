"""python3 theme.py    is the theme of the hydra still heard under everything else? Reads the root of each chord out of the finished loops. New layers on top can hide it: 1 of 8 once (2027-01-01)."""
import sys; import numpy as np, kit as k; from make import load
TH=(0,3,1,6,5,1,-1,0); f=np.fft.rfftfreq(1<<17,1/k.SR)
def score(x):
    X=sum(np.abs(np.fft.rfft(c*np.hanning(len(c)),1<<17))**2 for c in x); S=[]
    w=lambda m,d=0:np.sqrt(X[np.abs(f/(440*2**((m+d-69)/12))-1)<.008].max()+1e-12)
    for c in range(32,40):
        S.append(sum(np.log(w(c+n)/np.median([w(c+n,d) for d in (-.5,.5,-.4,.4)])) for n in (12,19,24,31,36)))
    return int(np.argmax(S))-1
D = "out/hydra"
for n,bar,at,each in (("whole",66,12,33),("whole",66,0,33),("four",40,0,40),("four",40,24,40),("two",42,0,21),("two",42,24,42),("chest",44,24,22)):
    x=load(f"{D}/{n}.ogg"); g=[score(x[:,int((at*bar+i*each+3)*k.TICK):int((at*bar+(i+1)*each-1)*k.TICK)]) for i in range(8)]; print(n,at,g,sum(a==b for a,b in zip(g,TH)),"of 8")
