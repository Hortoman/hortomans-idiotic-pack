"""Flat first, then fat: a trial, not yet a step of the mob recipe. Why, and what it is good for: .synaptic/knowledge/building/flat-first.md
    python3 tools/remodel/flat_first.py look_megatherium_adult --out DIR [--keep body,chest,...] [--boxes body=2,head=3] [--texels head=3]
Takes a finished animal as if it were the finished drawing and leaves in DIR: `flat` (one painted card a moving part), `few` (a few boxes that lean with the body, every texel of
which looks straight in at the drawing; no holes) and `look.png`, both beside today's. Right legs wear the left ones turned over. Nothing in the pack is written over.
    build()  cards, and boxes that stand level and read the same pictures (more steps, more faces)      tilted()  the leaning boxes: the better of the two
Known faults: paint of a side can land on top of a box (a second eye on the head); flat animals seen from the side (trilobite) come out wrong. Needs numpy, pillow, scipy."""
import argparse, sys, json, math
from pathlib import Path
HOME = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(HOME / "light"), str(HOME / "ik")]
import numpy as np, lean as L, bedrock
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from unseen import rot,faces,picture,sides,pose
def view(right,up): right,up=np.array(right,float),np.array(up,float); return np.stack([right,up,np.cross(right,up)])
# file axes are mirrored against the eye, as in lean.compare: toward = -(right x up)
def vm(right,up): v=view(right,up); v[2]*=-1; return v
PL={'side':((0,0,-1),(0,1,0)),'front':((1,0,0),(0,1,0)),'back':((-1,0,0),(0,1,0)),'top':((-1,0,0),(0,0,-1)),'under':((1,0,0),(0,0,-1))}
def plate(P,im,kind,lo,hi,den):
    r,u=PL[kind]; V=vm(r,u); mid=(lo+hi)/2; ext=hi-lo; W=max(1,round(abs(np.array(r))@ext*den)); H=max(1,round(abs(np.array(u))@ext*den))
    who,tx,zb=L.raster(P,V,den,(W,H),mid,im); k=who[0]>=0; o=np.zeros((H,W,4),np.uint8)
    o[k]=im[tx[0][k][:,0],tx[0][k][:,1]]; o[k,3]=255
    return o
def window(kind,F,lo,hi,shape,mid):
    """rectangle of the plate that lies behind a flat face F=(corner,right,down)"""
    r,u=map(np.array,PL[kind]); H,W=shape; ext=hi-lo; sx=W/(abs(r)@ext); sy=H/(abs(u)@ext); a,R_,D_=F; f=lambda p:((p-mid)@r*sx+W/2, H/2-(p-mid)@u*sy); x0,y0=f(a); x1,y1=f(a+R_+D_); return [x0,y0,x1-x0,y1-y0]
def segments(prof,K,cost_w):
    """best K runs; prof n x c values (lo,hi,w); each run = one box at the mean"""
    n=len(prof); cs=np.vstack([np.zeros(prof.shape[1]),prof.cumsum(0)]); c2=np.vstack([np.zeros(prof.shape[1]),(prof**2).cumsum(0)])
    def c(i,j): m=j-i; return (((c2[j]-c2[i])-(cs[j]-cs[i])**2/m)*cost_w).sum()
    K=min(K,n); D=np.full((K+1,n+1),1e18); B=np.zeros((K+1,n+1),int); D[0,0]=0
    for k in range(1,K+1):
        for j in range(k,n+1):
            v=[D[k-1,i]+c(i,j) for i in range(k-1,j)]; q=int(np.argmin(v)); D[k,j]=v[q]; B[k,j]=q+k-1
    out=[];j=n
    for k in range(K,0,-1): i=B[k,j]; out.append((i,j)); j=i
    return out[::-1]
def build(a,groups,den,K,fins=True,plus=True,mirror=None,small=1.0,side_only=False,flat=False,wide=1.0):
    """groups {lead:[members]}; mirror {right lead: left lead}"""
    F=a['F'] if 'F' in a else (L.posed(a),a['F'])[1]; T=pose(a['g'],{},0); im=a['ims'][0]; B={b['name']:b for b in a['g']['bones']}; U=a['U']; names=[f[0] for f in F]
    plates=[];geo={};lead_of={m:l for l,ms in groups.items() for m in ms}
    for lead,ms in groups.items():
        if mirror and lead in mirror: continue
        R0,t0=T[lead]; idx=[i for i,n in enumerate(names) if n in ms]
        if not idx: continue
        A=np.array([R0.T@(T[names[i]][0]@F[i][3]+T[names[i]][1]-t0) for i in idx]); Rr=np.array([R0.T@T[names[i]][0]@F[i][4] for i in idx]); Dd=np.array([R0.T@T[names[i]][0]@F[i][5] for i in idx]); u=U[idx]
        piv=np.array(B[lead]['pivot'],float); d=den.get(lead,den['*'])
        # main axis in the z-y plane, from the painted side picture
        C=np.concatenate([A+x*Rr+y*Dd for x in(0,1) for y in(0,1)]); s=plate((A,Rr,Dd,u),im,'side',C.min(0)-.5,C.max(0)+.5,2); yy,xx=np.nonzero(s[...,3]); q=np.cov(np.stack([xx,-yy])); w,v=np.linalg.eigh(q); vx,vy=v[:,1]; ang=math.degrees(math.atan2(vy,vx)) ; ang=(ang+45)%90-45
        if w[1]<2.2*w[0] or lead in den.get('straight',()): ang=0
        Q=rot(-ang*-1,0,0)
        # choose the sign that makes the picture level
        best=None
        for sg in(ang,-ang):
            Q=rot(sg,0,0); c2=(C-piv)@Q; e=np.ptp(c2,0); ar=e[1]*e[2]
            if best is None or ar<best[0]-1e-6: best=(ar,sg,Q)
        _,sg,Q=best; A2=(A-piv)@Q+piv; R2=Rr@Q; D2=Dd@Q; P=(A2,R2,D2,u); C=np.concatenate([A2+x*R2+y*D2 for x in(0,1) for y in(0,1)]); lo,hi=C.min(0),C.max(0)
        if lead not in (mirror or {}).values(): m=max(-lo[0],hi[0]); lo[0],hi[0]=-m,m
        mid=(lo+hi)/2; pl={k:plate(P,im,k,lo,hi,d if k!='under' else d*.5) for k in PL}
        S=pl['side'][...,3]>0; Tt=pl['top'][...,3]>0; W=S.shape[1]; H=S.shape[0]
        ext=hi-lo; along='z' if ext[2]>=ext[1] else 'y'
        if along=='y':  # a limb: rows
            n=H; lo_c=np.array([np.nonzero(S[i])[0].min() if S[i].any() else np.nan for i in range(n)]); hi_c=np.array([np.nonzero(S[i])[0].max()+1 if S[i].any() else np.nan for i in range(n)]); Fm=pl['front'][...,3]>0; x0=np.array([np.nonzero(Fm[i])[0].min() if Fm[i].any() else np.nan for i in range(n)]); x1=np.array([np.nonzero(Fm[i])[0].max()+1 if Fm[i].any() else np.nan for i in range(n)])
        else:
            n=W; SS=S; lo_c=np.array([np.nonzero(SS[:,i])[0].min() if SS[:,i].any() else np.nan for i in range(n)]); hi_c=np.array([np.nonzero(SS[:,i])[0].max()+1 if SS[:,i].any() else np.nan for i in range(n)]); Tm=np.array([[0]]); TT=Tt[::1]; h=TT.shape[0]; rows=[min(h-1,int((i+.5)*h/n)) for i in range(n)]; x0=np.array([np.nonzero(TT[r])[0].min() if TT[r].any() else np.nan for r in rows]); x1=np.array([np.nonzero(TT[r])[0].max()+1 if TT[r].any() else np.nan for r in rows])
            # side picture: right is -z ; top picture: up is -z, so row 0 = smallest z = right edge of the side picture
            w_=TT.shape[1]; x0,x1=(w_-x1)[::-1],(w_-x0)[::-1]
        pr=np.stack([lo_c,hi_c,x0,x1],1)/d
        for c in range(4): bad=np.isnan(pr[:,c]); pr[bad,c]=np.interp(np.nonzero(bad)[0],np.nonzero(~bad)[0],pr[~bad,c])
        cubes=[]; g=dict(plates=pl,lo=lo,hi=hi,mid=mid,cubes=cubes,rot=sg,piv=piv,d=d); geo[lead]=g
        if not flat:
          for i,j in segments(pr,K.get(lead,K['*']),np.array([1,1,.7,.7])):
            p=pr[i:j]; a0,a1,b0,b1=np.median(p,0) if fins else p.mean(0)
            cb=(b0+b1)/2; hw=(b1-b0)/2*wide; cv=(a0+a1)/2; hv=(a1-a0)/2; l0,l1=i/d,j/d
            shapes=[(.98,.66),(.70,.98)] if plus and min(hw,hv)>1.2*small else [(.97,.92)]
            for kv,kw in shapes:
                v0,v1=cv-hv*kv,cv+hv*kv; w0,w1=lo[0]+cb-hw*kw,lo[0]+cb+hw*kw
                if along=='z': z1=hi[2]-l0; z0=hi[2]-l1; y1=hi[1]-v0; y0=hi[1]-v1
                else: y1=hi[1]-l0; y0=hi[1]-l1; z1=hi[2]-v0; z0=hi[2]-v1
                cubes.append((np.array([w0,y0,z0]),np.array([w1,y1,z1]),'all'))
        if fins or flat:
            cubes.append((np.array([mid[0],lo[1],lo[2]]),np.array([mid[0],hi[1],hi[2]]),'side'))
            if along=='z' and not flat:
                ym=hi[1]-float(np.median((pr[:,0]+pr[:,1])/2)); cubes.append((np.array([lo[0],ym,lo[2]]),np.array([hi[0],ym,hi[2]]),'top'))
            elif not flat: zm=hi[2]-float(np.median((pr[:,0]+pr[:,1])/2)); cubes.append((np.array([lo[0],lo[1],zm]),np.array([hi[0],hi[1],zm]),'front'))
    # paint: fill windows of boxes, then one sheet
    KIND={'east':'side','west':'side','north':'front','south':'back','up':'top','down':'under'}
    tex=[];key=[];wins={}
    for lead,g in geo.items():
        for k,p in g['plates'].items():
            al=p[...,3]>0
            if al.any(): i=edt(~al,return_distances=False,return_indices=True); full=p[i[0],i[1]]
            else: full=p.copy()
            g['plates'][k]=(p,full,al.copy())
        for lo,hi,what in g['cubes']:
            if what!='all': continue
            f=faces({'bones':[{'name':'x','cubes':[{'origin':list(lo),'size':list(hi-lo),'uv':{n:{'uv':[0,0],'uv_size':[1,1]} for n in KIND}}]}]},np.full((1,1),255))
            for _,_,n,at,r,dn,_ in f:
                k=KIND[n]; p,full,al=g['plates'][k]; x,y,w,h=window(k,(at,r,dn),g['lo'],g['hi'],al.shape,g['mid']); xs,ys=sorted((x,x+w)),sorted((y,y+h)); al[max(0,int(np.floor(ys[0]))):int(np.ceil(ys[1])),max(0,int(np.floor(xs[0]))):int(np.ceil(xs[1]))]=True
    for lead,g in geo.items():
        use={KIND[n] for _,_,w in g['cubes'] if w=='all' for n in KIND}|{w for _,_,w in g['cubes'] if w!='all'}
        for k in use:
            p,full,al=g['plates'][k]; t=full[...,:3].astype(float); t[~al]=np.nan; key.append((lead,k)); tex.append(t)
    sheet,pos=bedrock.pack(tex); top=max(pos[i][1]+tex[i].shape[0] for i in pos); top+=-top%16; sheet=sheet[:top]; at={key[i]:pos[i] for i in pos}
    # bones
    keepb=set(); 
    for l in groups:
        b=l
        while b: keepb.add(b); b=B[b].get('parent')
    bones=[]
    for b in a['g']['bones']:
        n=b['name']
        if n not in keepb: continue
        nb={k:v for k,v in b.items() if k in('name','parent','pivot','rotation','locators')}; src=(mirror or {}).get(n,n)
        if src in geo:
            g=geo[src]; fl=src!=n; cs=[]
            for lo,hi,what in g['cubes']:
                lo2,hi2=(lo*(-1,1,1),hi*(-1,1,1)) if fl else (lo,hi); lo3=np.minimum(lo2,hi2); sz=np.abs(hi2-lo2); uv={}
                fs=list(KIND) if what=='all' else {'side':['east'],'top':['up'],'front':['north']}[what]
                box={'origin':[float(v) for v in lo3],'size':[float(v) for v in sz]}
                for _,_,nf,at_,r,dn,_ in faces({'bones':[{'name':'x','cubes':[{**box,'uv':{q:{'uv':[0,0],'uv_size':[1,1]} for q in fs}}]}]},np.full((1,1),255)):
                    k=KIND[nf]; m=np.array([-1,1,1]) if fl else np.ones(3); x,y,w,h=window(k,(at_*m,r*m,dn*m),g['lo'],g['hi'],g['plates'][k][2].shape,g['mid']); ox,oy=at[(src,k)]; uv[nf]={'uv':[ox+x,oy+y],'uv_size':[w,h]}
                box['uv']=uv
                if abs(g['rot'])>.01: box['rotation']=[g['rot'],0,0]; box['pivot']=[float(v) for v in (g['piv']*(-1,1,1) if fl else g['piv'])]
                cs.append(box)
            nb['cubes']=cs
        bones.append(nb)
    G={'description':{'identifier':'geometry.flat','texture_width':sheet.shape[1],'texture_height':sheet.shape[0]},'bones':bones}
    return {'g':G,'ims':[sheet],'clips':a['clips'],'parts':{key[i]:(*pos[i],tex[i].shape[1],tex[i].shape[0]) for i in pos}}
def prune(b,n=2):
    """faces no pose shows go"""
    a=dict(b); a.pop('F',None); L.posed(a); seen=np.zeros(len(a['F']),bool); S=list(sides()); M=[(None,0)]+[(k,v.get('animation_length',1)*.37) for k,v in a['clips'].items() if v.get('bones')][:12]
    for m,(k,t) in enumerate(M):
        T=pose(a['g'],L.fixed(a['clips'][k]) if k else {},t); q=[(T[f[0]][0]@f[3]+T[f[0]][1],T[f[0]][0]@f[4],T[f[0]][0]@f[5],f[6]) for f in a['F']]
        for j in range(6): picture(q,seen,S[(m*6+j)*11%48])
    L.drop(a,set(np.nonzero(~seen)[0])); [a.pop(k,None) for k in('F','U')]; return a
def shot(a,yaw,tip,px,box,clip=None,t=0,lit=True,P0=None):
    P=L.posed(a,clip,t); mid=L.middle(P0 or P)[0]; V=rot(-tip,0,0)@rot(0,yaw,0)@np.diag([-1.,1,1]); who,tx,_=L.raster(P,V,px,box,mid,a['ims'][0]); return L.colour(who[0],tx[0],a['ims'][0],L.light(P,V,True) if lit else np.ones(len(P[0]))).astype(np.uint8)

def tighten(a):
    """pictures nobody reads leave the sheet, the rest is cut to what is read"""
    im=a['ims'][0]; qs=[q for b in a['g']['bones'] for c in b.get('cubes',[]) for q in c['uv'].values()]; E={}
    for q in qs:
        (x,y),(w,h)=q['uv'],q['uv_size']; cx,cy=x+w/2,y+h/2; k=next(k for k,(X,Y,W,H) in a['parts'].items() if X<=cx<=X+W and Y<=cy<=Y+H); q['k']=k; X,Y,W,H=a['parts'][k]; r=(max(X,int(np.floor(min(x,x+w)+1e-6))),max(Y,int(np.floor(min(y,y+h)+1e-6))),min(X+W,int(np.ceil(max(x,x+w)-1e-6))),min(Y+H,int(np.ceil(max(y,y+h)-1e-6)))); e=E.get(k,r); E[k]=(min(e[0],r[0]),min(e[1],r[1]),max(e[2],r[2]),max(e[3],r[3]))
    ks=list(E); tex=[]
    for k in ks: x0,y0,x1,y1=E[k]; t=im[y0:y1,x0:x1].astype(float); t[t[...,3]<128]=np.nan; tex.append(t[...,:3])
    sh,pos=bedrock.pack(tex); top=max(pos[i][1]+tex[i].shape[0] for i in pos); top+=-top%16
    for q in qs: i=ks.index(q.pop('k')); q['uv']=[q['uv'][0]-E[ks[i]][0]+pos[i][0],q['uv'][1]-E[ks[i]][1]+pos[i][1]]
    a['ims']=[sh[:top]]; a['g']['description'].update(texture_width=sh.shape[1],texture_height=top); [a.pop(k,None) for k in('F','U')]; a['pictures']=len(ks); return a
def density(a):
    L.posed(a); r=[]
    for f,u in zip(a['F'],a['U']): r.append((abs(u[2]*u[3])/max(1e-6,np.linalg.norm(f[4])*np.linalg.norm(f[5])),np.linalg.norm(f[4])*np.linalg.norm(f[5])))
    r=np.array(r); return float(np.sqrt(np.average(r[:,0],weights=r[:,1])))
def tilted(a,groups,den,K,mirror,two=(),grow=(.96,.92),cards=()):
    """few boxes, each leaning with its stretch of the body; then every texel of a box looks straight in at the finished paint"""
    L.posed(a); F=a['F']; T=pose(a['g'],{},0); im=a['ims'][0]; B={b['name']:b for b in a['g']['bones']}; U=a['U']; names=[f[0] for f in F]; geo={}; tex=[]; ref=[]
    for lead,ms in groups.items():
        if lead in mirror: continue
        idx=[i for i,n in enumerate(names) if n in ms]
        if not idx: continue
        R0,t0=T[lead]; A=np.array([R0.T@(T[names[i]][0]@F[i][3]+T[names[i]][1]-t0) for i in idx]); Rr=np.array([R0.T@T[names[i]][0]@F[i][4] for i in idx]); Dd=np.array([R0.T@T[names[i]][0]@F[i][5] for i in idx]); u=U[idx]; d=den.get(lead,den['*'])
        C=np.concatenate([A+x*Rr+y*Dd for x in(0,1) for y in(0,1)]); lo,hi=C.min(0)-.5,C.max(0)+.5; q=3.
        if lead not in mirror.values(): m=max(-lo[0],hi[0]); lo[0],hi[0]=-m,m
        P=(A,Rr,Dd,u); S=plate(P,im,'side',lo,hi,q)[...,3]>0; cubes=[]; k=K.get(lead,K['*'])
        # the painted outline, cut into runs along its long axis
        yy,xx=np.nonzero(S); pts=np.stack([hi[2]-(xx+.5)/q, hi[1]-(yy+.5)/q],1)      # z, y
        c=pts.mean(0); w,v=np.linalg.eigh(np.cov((pts-c).T)); ax=v[:,1]; ax=ax*np.sign(ax[0] or 1)
        if w[1]<1.6*w[0]: ax=np.array([1.,0])
        nx=np.array([-ax[1],ax[0]]); s=(pts-c)@ax; h=(pts-c)@nx; n=max(6,int(np.ptp(s)*1.)); e=np.linspace(s.min(),s.max()+1e-6,n+1); bi=np.clip(np.digitize(s,e)-1,0,n-1); pr=np.array([[h[bi==i].min(),h[bi==i].max()] if (bi==i).any() else [np.nan]*2 for i in range(n)]); 
        for z in(0,1): bad=np.isnan(pr[:,z]); pr[bad,z]=np.interp(np.nonzero(bad)[0],np.nonzero(~bad)[0],pr[~bad,z])
        mids=(e[:-1]+e[1:])/2
        # runs by straight-line fit
        def cost(i,j):
            if j-i<2: return 0 if j-i==1 and n<=k else 1e3
            X=mids[i:j]-mids[i:j].mean(); r=0
            m0=(pr[i:j]-pr[i:j].mean(0)); b=(X[:,None]*m0).sum(0)/(X**2).sum(); bm=b.mean(); return ((m0-bm*X[:,None])**2).sum()
        D=np.full((k+1,n+1),1e18); Bk=np.zeros((k+1,n+1),int); D[0,0]=0
        CC={(i,j):cost(i,j) for i in range(n) for j in range(i+1,n+1)}
        for kk in range(1,k+1):
            for j in range(kk,n+1):
                v_=[D[kk-1,i]+CC[i,j] for i in range(kk-1,j)]; z=int(np.argmin(v_)); D[kk,j]=v_[z]; Bk[kk,j]=z+kk-1
        runs=[]; j=n
        for kk in range(k,0,-1): i=Bk[kk,j]; runs.append((i,j)); j=i
        W=None
        for i,j in runs[::-1]:
            X=mids[i:j]-mids[i:j].mean(); m0=pr[i:j].mean(0); b=((X[:,None]*(pr[i:j]-m0)).sum(0)/max((X**2).sum(),1e-6)).mean() if j-i>1 else 0
            th=math.atan(b); dirn=ax*math.cos(th)+nx*math.sin(th); cen=c+ax*mids[i:j].mean()+nx*m0.mean(); ln=(e[j]-e[i])/math.cos(th); ht=(m0[1]-m0[0])*math.cos(th); ln+=min(1.2,.12*ht)*(1 if len(runs)>1 else 0)      # a little overlap hides the joint
            # width: painted width over this run
            o=(C-np.array([0,c[1],c[0]])); 
            sel=[x for x in range(len(A)) if e[i]-.2<=((np.array([A[x][2]+(Rr[x][2]+Dd[x][2])/2,A[x][1]+(Rr[x][1]+Dd[x][1])/2])-c)@ax)<=e[j]+.2]; sel=sel or range(len(A)); cx=np.concatenate([[A[x][0],A[x][0]+Rr[x][0]+Dd[x][0]] for x in sel]); ar=np.array([np.linalg.norm(Rr[x])*np.linalg.norm(Dd[x]) for x in sel]); x0,x1=cx.min(),cx.max()
            if lead not in mirror.values(): m=max(-x0,x1); x0,x1=-m,m
            ang=math.degrees(math.atan2(dirn[1],dirn[0]))     # leaning from +z towards +y
            cc=np.array([(x0+x1)/2,cen[1],cen[0]]); best=min((ang,-ang),key=lambda g:-abs((rot(g,0,0)@np.array([0,0,1.]))@np.array([0,dirn[1],dirn[0]]))); wd=x1-x0
            shapes=[(ht*grow[0],wd*grow[1])] if lead not in two else [(ht*.97,wd*.68),(ht*.66,wd*.98)]
            for hh,ww in shapes: cubes.append((cc-np.array([ww,hh,ln])/2,np.array([ww,hh,ln]),best,cc))
        geo[lead]=[]
        for org,sz,an,cc in cubes:
            sz=np.maximum(sz,.4); org=cc-sz/2; cube={'origin':org,'size':sz,'rotation':[an,0,0],'pivot':cc,'uv':{}}
            for _,_,nf,at,r,dn,_ in faces({'bones':[{'name':'x','cubes':[{'origin':list(org),'size':list(sz),'rotation':[an,0,0],'pivot':list(cc),'uv':{x:{'uv':[0,0],'uv_size':[1,1]} for x in('north','south','east','west','up','down')}}]}]},np.full((1,1),255)):
                if nf=='east' : continue                      # wears the other side's paint, turned over
                lr,ld=np.linalg.norm(r),np.linalg.norm(dn); W_,H_=max(1,round(lr*d)),max(1,round(ld*d)); nn=np.cross(r,dn); nn/=np.linalg.norm(nn); axn={'north':2,'south':2,'east':0,'west':0,'up':1,'down':1}[nf]; outw=(at+(r+dn)/2-cc); nn=nn*np.sign(nn@outw); V=np.stack([r/lr,-dn/ld,nn]); mc=at+(r+dn)/2
                # only paint that lies near this face counts
                who,tx,zb=L.raster(P,V,d,(W_,H_),mc,im); ok=(who[0]>=0)&(abs(zb[0]/d-(V@mc)[2])<max(3,.45*min(sz[axn],99)+.15*sz.max())); t=np.full((H_,W_,3),np.nan); t[ok]=im[tx[0][ok][:,0],tx[0][ok][:,1],:3]
                if ok.any():
                    g=edt(~ok,return_distances=False,return_indices=True); t=t[g[0],g[1]]
                else: t=None
                if t is None: continue
                cube['uv'][nf]=len(tex); tex.append(t)
            geo[lead].append(cube)
    sheet,pos=bedrock.pack(tex); top=max(pos[i][1]+tex[i].shape[0] for i in pos); top+=-top%16; sheet=sheet[:top]; keepb=set()
    for l in groups:
        b=l
        while b: keepb.add(b); b=B[b].get('parent')
    bones=[]
    for b in a['g']['bones']:
        n=b['name']
        if n not in keepb: continue
        nb={x:y for x,y in b.items() if x in('name','parent','pivot','rotation','locators')}; src=mirror.get(n,n); cs=[]
        for cu in geo.get(src,[]):
            fl=src!=n; o,sz,pv=map(np.array,(cu['origin'],cu['size'],cu['pivot'])); 
            if fl: o=o*(-1,1,1)-np.array([sz[0],0,0]); pv=pv*(-1,1,1)
            uv={}
            R=lambda i,f: {'uv':[pos[i][0]+(tex[i].shape[1] if f else 0),pos[i][1]],'uv_size':[tex[i].shape[1]*(-1 if f else 1),tex[i].shape[0]]}
            for nf,i in cu['uv'].items(): uv[nf]=R(i,fl and nf!='west')
            if 'west' in cu['uv']: uv['east']=R(cu['uv']['west'],True); uv['west']=R(cu['uv']['west'],False)
            cs.append({'origin':o.tolist(),'size':sz.tolist(),'rotation':cu['rotation'],'pivot':pv.tolist(),'uv':uv})
        if cs: nb['cubes']=cs
        bones.append(nb)
    return {'g':{'description':{'identifier':'geometry.flat','texture_width':sheet.shape[1],'texture_height':sheet.shape[0]},'bones':bones},'ims':[sheet],'clips':a['clips'],'n':len(tex)}

def groups(a,keep):
    par={b['name']:b.get('parent') for b in a['g']['bones']}
    def lead(n):
        while n is not None and n not in keep: n=par[n]
        return n
    return {k:[n for n in par if lead(n)==k] for k in keep}
def twins(names):
    """right leg -> left leg, by the names used in the pack (legR, FR2, legR0)"""
    return {n:m for n in names for m in {n.replace('R','L',1),n[::-1].replace('R','L',1)[::-1]} if m!=n and m in names}
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('mob'); q.add_argument('--out',required=True); q.add_argument('--keep',default=''); q.add_argument('--boxes',default=''); q.add_argument('--texels',default=''); o=q.parse_args()
    num=lambda s,d:{'*':d,**{k:float(v) for k,v in (x.split('=') for x in s.split(',') if x)}}
    a,_=L.of(o.mob); a['ims']=a['ims'][:1]; names=[b['name'] for b in a['g']['bones']]; keep=[x for x in o.keep.split(',') if x] or [b['name'] for b in a['g']['bones'] if b.get('cubes')]; mir=twins(keep); G=groups(a,keep); den=num(o.texels,round(density(a),2)); K={k:int(v) for k,v in num(o.boxes,1).items()}
    flat=tighten(build(a,G,den,K,flat=True,mirror=mir)); few=prune(tilted(a,G,den,K,mir)); print('today',L.count(a))
    for n,b in(('flat',flat),('few',few)): print(n,L.count(b),L.compare(a,b,3,12,300)); L.save(b,n,[n],o.out,f'qol_{o.mob}_{n}')
    P0=L.posed(a); size=L.middle(P0)[1]; px=400/size; Image.fromarray(np.vstack([np.hstack([shot(b,y,p,px,(430,300),P0=P0) for y,p in((90,4),(135,12),(180,4),(35,32))]) for b in(a,flat,few)])).save(Path(o.out)/'look.png')
