"""The models, clips and skins for the introduction page (index.html, bones.js), out of the files of the game.
    python3 export.py REPOSITORY FOLDER     the repository on a branch that has the mob in it (hold/jawbone)"""
import json,re,sys
from pathlib import Path
import numpy as np
from PIL import Image
W=Path(sys.argv[1]); RP=W/'QoL_RP'; O=Path(sys.argv[2]); [(O/d).mkdir(parents=True,exist_ok=True) for d in 'mc']; K=['jawbone','thighbone','spare_arm','legless','legs']
E=json.loads((RP/'animations/evil_skeleton.animation.json').read_text())['animations']; M=json.loads((RP/'animations/marrow_skeleton.animation.json').read_text())['animations']
def num(v): return round(float(v),2)
def ch(c):                                            # {t:[x,y,z]} -> [[t,x,y,z]...]; fixed -> [x,y,z]
    if isinstance(c,dict): return [[round(float(t),3),*[num(x) for x in v]] for t,v in sorted(c.items(),key=lambda q:float(q[0]))]
    return [[0,*[num(x) for x in (c if isinstance(c,list) else [c]*3)]]]
def clip(a): return dict(n=round(a['animation_length'],3),l=a.get('loop') is True,b={b:[ch(c[w]) if w in c else 0 for w in('rotation','position','scale')] for b,c in a['bones'].items() if b!='look'})
walk='idle walk run light heavy_up heavy_down throw tear d_idle d_light d_heavy_up d_heavy_down quit leave mock dance d_dance moon heap assemble'.split(); own={'legless':walk+['perch'],'legs':'idle walk run skid boo nod sleep wake'.split()}
ctl=json.loads((RP/'entity/marrow_skeleton.entity.json').read_text())['minecraft:client_entity']['description']['animations']
def save(p,d): p.write_text(json.dumps(d,separators=(',',':')))
for k in K:
    names=own.get(k,walk); save(O/f'c/evil_{k}.json',{n:clip(E[f'animation.qol_evil_skeleton.{k}_{n}']) for n in names})
    extra=[n for n in names+['crumble','blow'] if ctl.get(f'{k}_{n}','').startswith('animation.qol_marrow')]; save(O/f'c/marrow_{k}.json',{n:clip(M[ctl[f'{k}_{n}']]) for n in extra}); print(k,'own marrow clips',extra)
def faces(c,b):
    o,s=c['origin'],c['size']; x0,y0,z0=o; x1,y1,z1=(a+b_ for a,b_ in zip(o,s)); P=dict(north=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],south=[(x1,y1,z1),(x0,y1,z1),(x0,y0,z1),(x1,y0,z1)],east=[(x0,y1,z1),(x0,y1,z0),(x0,y0,z0),(x0,y0,z1)],west=[(x1,y1,z0),(x1,y1,z1),(x1,y0,z1),(x1,y0,z0)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]); N=dict(north=(0,0,-1),south=(0,0,1),up=(0,1,0),down=(0,-1,0),east=(-1,0,0),west=(1,0,0))
    a,b2,c3=[np.radians(v) for v in (c.get('rotation') or (0,0,0))]; x,y,z=-a,b2,-c3; cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z); R=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]]); pv=np.array(c.get('pivot') or b.get('pivot') or (0,0,0),float)
    for k,f in c['uv'].items():
        u,v=f['uv']; w,h=f.get('uv_size',(1,1))
        if w and h: yield [R@(np.array(p,float)-pv)+pv for p in P[k]],R@np.array(N[k],float),[(u,v),(u+w,v),(u+w,v+h),(u,v+h)]
for mob in('evil','marrow'):
    for k in K:
        g=json.loads((RP/f'models/entity/{mob}_skeleton_{k}.geo.json').read_text())['minecraft:geometry'][0]; d=g['description']; up={b['name']:b.get('parent') for b in g['bones']}; deep=lambda n:0 if not up[n] else 1+deep(up[n]); B=sorted(g['bones'],key=lambda b:deep(b['name'])); ix={b['name']:i for i,b in enumerate(B)}; V=[]
        for b in B:
            for c in b.get('cubes',()):
                for q,n,t in faces(c,b):
                    for j in(0,1,2,0,2,3): V.append([*q[j],*n,t[j][0]/d['texture_width'],t[j][1]/d['texture_height'],ix[b['name']]])
        V=np.array(V,np.float32); Q=np.zeros((len(V),9),np.int16); Q[:,:3]=np.round(V[:,:3]*64); Q[:,3:6]=np.round(V[:,3:6]*100); Q[:,6:8]=np.round(V[:,6:8]*16384); Q[:,8]=V[:,8]
        # one picture of the bytes: a page may serve json, png and friends; numbers go as base64 text
        import base64; save(O/f'm/{mob}_{k}.json',dict(bones=[[b['name'],ix[b['parent']] if b.get('parent') else -1,b.get('pivot',[0,0,0]),b.get('rotation',[0,0,0])] for b in B],count=len(V),v=base64.b64encode(Q.tobytes()).decode()))
        Image.open(RP/f'textures/entity/qol_{mob}_skeleton_{k}.png').convert('RGBA').save(O/f'm/{mob}_{k}.png',optimize=True); print(mob,k,len(B),len(V)//6)
WHO=dict(circle='MJ',xylo='ATMJ',nose='JT',shake='JM',stool='LJ',lift='TH',scare='JA',dice='JTAM',scratch='MT',smoke='JM',whisper='JT',spin='J',harp='A',greet='AM',football='JTH',swap='JM',conga='JTM',tug='JL'); BODY=dict(J='evil_jawbone',T='evil_thighbone',M='marrow_jawbone',A='evil_spare_arm',L='evil_legless',H='evil_legs'); LET=dict(J='w',T='w',M='w',A='a',L='l',H='h')
t=(W/'QoL_BP/scripts/skeleton_gang_data.js').read_text(); S=json.loads(re.search(r'export const SCENES = (.*?);\n',t).group(1))
for s in S: save(O/f"c/scene_{s['id']}.json",[dict(body=BODY[w],role=r['name'],x=r['x'],z=r['z'],yaw=r['yaw'],clip=clip(E[f"animation.qol_evil_skeleton.gang_{LET[w]}_{r['name']}"])) for w,r in zip(WHO[s['id']],s['roles'])])
