"""Reads the files of the GAME: how far every clip jumps into the next one, and how fast the feet go over the ground while they are down (plus: forwards). python3 tools/jawbone/seams.py, after install.py. Speed in the game: 43 x movement squared x multiplier squared, blocks a second."""
import json,os,sys,numpy as np; from pathlib import Path; os.chdir(Path(__file__).resolve().parents[2]); sys.path.insert(0,'tools/ik'); import live
A=json.load(open('QoL_RP/animations/evil_skeleton.animation.json'))['animations']
def rig(k):
    g=json.load(open(f'QoL_RP/models/entity/evil_skeleton_{k}.geo.json'))['minecraft:geometry'][0]; B={b['name']:b for b in g['bones']}; up=lambda n:0 if not B[n].get('parent') else 1+up(B[n]['parent']); return B,sorted(B,key=up)
def pose(k,c,t,R_):
    B,names=R_; a=A[f'animation.qol_evil_skeleton.{k}_{c}']; W={}; O={}
    for n in names:
        b,ch=B[n],a['bones'].get(n,{}); p=np.array(b.get('pivot',(0,0,0)),float); R=live.turn(live.value(ch.get('rotation'),t,(0,0,0))+np.array(b.get('rotation',(0,0,0)),float)); x=p+live.value(ch.get('position'),t,(0,0,0))-R@p
        if b.get('parent'): Rp,tp=W[b['parent']]; R,x=Rp@R,Rp@x+tp
        W[n]=R,x; O[n]=(R@p+x,R)
    return O
L=lambda k,c:A[f'animation.qol_evil_skeleton.{k}_{c}']['animation_length']
if __name__=='__main__':
    S=[('light','idle'),('light','stalk'),('light','run'),('heavy_up','heavy_down'),('heavy_down','idle'),('heavy_down','stalk'),('rise','run'),('quit','leave'),('assemble','idle'),('assemble','run'),('stalk','idle'),('idle','light'),('stalk','light'),('idle','heavy_up'),('stalk','heavy_up'),('run','stalk'),('run','mock')]
    for k in ('jawbone','thighbone','spare_arm','legless','legs'):
        R=rig(k); SS=S if k!='legs' else [('run','skid'),('skid','idle'),('skid','run'),('boo','run'),('sleep','idle'),('idle','boo'),('sleep','boo'),('idle','nod'),('nod','sleep'),('sleep','wake'),('wake','idle')]
        if k=='legless': SS=S+[('perch_hit','perch')]
        print('==',k); 
        for a,b in SS:
            e=L(k,a) if b!='light' and b!='heavy_up' and a not in('run','sleep','idle','stalk') else 0; P,Q=pose(k,a,e,R),pose(k,b,0,R); d=sorted(((np.linalg.norm(P[n][0]-Q[n][0]),n) for n in P),reverse=True)[0]; r=sorted(((np.degrees(np.arccos(np.clip((np.trace(P[n][1].T@Q[n][1])-1)/2,-1,1))),n) for n in P),reverse=True)[0]
            print(f'  {a:>10} -> {b:10} far {d[0]:5.1f} {d[1]:8} turned {r[0]:4.0f} {r[1]}')
        for c in [c for c in('walk','run','stalk','leave') if f'animation.qol_evil_skeleton.{k}_{c}' in A]:
            n=40; T=L(k,c); sp=[]
            feet=('footR','footL') if k!='legless' else ('handL','handR')
            for f in feet:
                X=np.array([pose(k,c,T*i/n,R)[f][0] for i in range(n+1)]); V_=np.diff(X[:,2])/(T/n)*.54/16; y=(X[:-1,1]+X[1:,1])/2; g=y<y.min()+1.2; sp.append((round(float(np.median(V_[g])),2),int(100*g.mean())))
            print(f'  {c}: {T:.2f} s, ground speed blocks/s (share of time down): {sp}')
