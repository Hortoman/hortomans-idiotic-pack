import sys,io,base64,json; sys.path.insert(0,"tools")
import numpy as np
from PIL import Image
from scipy import ndimage
def cut(p,box,w,label=26):
    im=np.array(Image.open(p).convert("RGB")).astype(int); x0,y0,x1,y1=box; a=im[y0:y1,x0:x1].copy(); bg=im[60,5]; far=np.abs(a-bg).max(-1)>9
    lab,n=ndimage.label(far,np.ones((3,3))); sz=ndimage.sum(far,lab,range(1,n+1)); keep=lab==(1+int(np.argmax(sz)))
    for i,s in enumerate(sz):
        if s>60:
            ys=np.where(lab==i+1)[0]
            if ys.min()>32: keep|=lab==i+1
    out=np.dstack([a,keep*255]).astype(np.uint8); ys,xs=np.where(keep); o=Image.fromarray(out).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); return fit(o,w)
def fit(o,w): return o.resize((w,round(o.height*w/o.width)),Image.LANCZOS) if o.width>w else o
def uri(im,q=88):
    b=io.BytesIO(); im.save(b,"WEBP",quality=q,method=6); return "data:image/webp;base64,"+base64.b64encode(b.getvalue()).decode()
P={}
G="images/guns.png"; O="images/guns_odd.png"; T="images/turds.png"
P["gun"]=cut(G,(0,0,600,400),460); P["shotgun"]=cut(G,(0,400,600,800),460); P["rifle"]=cut(G,(0,800,600,1200),460); P["nail"]=cut(O,(0,0,600,400),460); P["hose"]=cut(O,(0,400,600,800),460)
P["small"]=cut(T,(0,0,400,300),220); P["medium"]=cut(T,(0,300,400,600),220); P["giant"]=cut(T,(400,600,800,900),260)
import feature_pictures as F
m=F.mob("poop_worm",clip="spring",t=1.0,yaw=70,size=(520,400)); b=m.getbbox(); P["worm"]=m.crop(b)
m=F.mob("poop_worm",clip="crawl",t=.4,yaw=60,size=(520,300)); P["crawl"]=m.crop(m.getbbox())
for n in ("qol_poop","qol_poop_bomb"): i=Image.open(f"QoL_RP/textures/items/{n}.png").convert("RGBA"); P[n]=i
sk=Image.open("images/skin_spots.png").convert("RGB"); P["spots"]=sk.resize((1000,520),Image.LANCZOS)
D={}
for k,v in P.items():
    print(k,v.size)
    if k.startswith("qol_"): b=io.BytesIO(); v.save(b,"PNG"); D[k]="data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
    else: D[k]=uri(v)
json.dump(D,open("/tmp/page/pics.json","w")); print(sum(map(len,D.values()))//1024,"KB")
s=Image.new("RGB",(1500,900),(60,120,160)); x=y=0
for k,v in P.items():
    if k=="spots": continue
    v=v.convert("RGBA"); 
    if x+v.width>1500: x=0;y+=300
    s.paste(v,(x,y),v); x+=v.width+10
s.save("/tmp/page/all.png")
