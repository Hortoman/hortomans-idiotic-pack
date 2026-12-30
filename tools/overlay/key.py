import numpy as np, glob
from PIL import Image
def key(rgb):
    a=rgb.astype(float); bg=np.array([38,220,0.]) if 0 else BG
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=np.maximum(r,b); spill=np.clip(g-m,0,None); full=BG[1]-max(BG[0],BG[2]); al=1-np.clip(spill/full,0,1)
    al=np.clip((al-.05)/.9,0,1); c=(a-(1-al[...,None])*BG)/np.maximum(al[...,None],.02); c=np.clip(c,0,255); c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])+4)
    return np.dstack([c,al*255]).astype(np.uint8)
f0=np.array(Image.open('raw/0001.png').convert('RGB')); BG=np.median(f0.reshape(-1,3),0).astype(float)
if __name__=='__main__':
    print(BG); on=[]; box=[]
    for f in sorted(glob.glob('raw/*.png')):
        k=key(np.array(Image.open(f).convert('RGB'))); m=k[...,3]>28; on.append(m.sum()); ys,xs=np.nonzero(m); box.append((xs.min(),ys.min(),xs.max(),ys.max()) if len(xs)>40 else None)
    on=np.array(on); s=None
    for i,v in enumerate(on>40):
        if v and s is None: s=i
        if s is not None and (not v or i==len(on)-1):
            b=np.array([q for q in box[s:i] if q]); print(f"frames {s+1}-{i} = {s/29.97:.2f}-{i/29.97:.2f}s box",b[:,0].min(),b[:,1].min(),b[:,2].max(),b[:,3].max()); s=None
