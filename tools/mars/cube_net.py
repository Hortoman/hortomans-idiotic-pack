# Preview of the six cube faces from real MOLA topography. Usage: python3 cube_net.py megt90n000cb.img (from github.com/jaanga/mars, heightmaps/; NASA MOLA data)
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
a=np.fromfile(sys.argv[1],dtype='>i2').reshape(720,1440).astype(float)
L0=280.0
def sample(P):
    x,y,z=P; r=np.sqrt(x*x+y*y+z*z)
    lat=np.degrees(np.arcsin(y/r)); lon=(L0+np.degrees(np.arctan2(x,z)))%360
    return map_coordinates(a,[(90-lat)*4-0.5,lon*4-0.5],order=1,mode='grid-wrap')
stops=[(-8,(70,25,25)),(-4,(120,45,30)),(-1,(170,75,40)),(1,(200,105,50)),(3,(215,135,70)),(6,(225,165,100)),(11,(200,150,120)),(21.2,(250,235,225))]
def colour(h,dhx,dhy):
    k=h/1000; c=np.stack([np.interp(k,[s[0] for s in stops],[s[1][i] for s in stops]) for i in range(3)],-1)
    sh=np.clip(1+(-dhx-dhy)/2500,0.55,1.35)
    return np.clip(c*sh[...,None],0,255)
F=[("LEFT",(-1,0,0),(0,0,1)),("FRONT (landing)",(0,0,1),(1,0,0)),("RIGHT",(1,0,0),(0,0,-1)),("BACK",(0,0,-1),(-1,0,0)),("NORTH POLE",(0,1,0),(1,0,0)),("SOUTH POLE",(0,-1,0),(1,0,0))]
n=384
def face(i):
    _,N,U=F[i]; N=np.array(N,float); U=np.array(U,float); V=np.cross(U,N)
    g=(np.arange(n)+0.5)/n*2-1; u,v=np.meshgrid(g,g)
    P=[N[k]+u*U[k]+v*V[k] for k in range(3)]
    h=sample(P); return h, colour(h,np.gradient(h,axis=1),np.gradient(h,axis=0))
faces=[face(i) for i in range(6)]
net=Image.new('RGB',(4*n,3*n),(12,10,14))
pos=[(0,1),(1,1),(2,1),(3,1),(1,0),(1,2)]
d=ImageDraw.Draw(net); f=ImageFont.load_default(22); fs=ImageFont.load_default(18)
for i,(cx,cy) in enumerate(pos):
    net.paste(Image.fromarray(faces[i][1].astype(np.uint8)),(cx*n,cy*n))
for i,(cx,cy) in enumerate(pos):
    d.rectangle([cx*n,cy*n,cx*n+n-1,cy*n+n-1],outline=(255,255,255),width=2)
    d.text((cx*n+10,cy*n+8),F[i][0],font=f,fill='white',stroke_width=3,stroke_fill='black')
def mark(name,lat,lon):
    lo=np.radians(lon-L0); la=np.radians(lat)
    p=np.array([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)])
    i=max(range(6),key=lambda k:np.dot(p,F[k][1])); N=np.array(F[i][1],float); U=np.array(F[i][2],float); V=np.cross(U,N)
    q=p/np.dot(p,N); x=(np.dot(q,U)+1)/2*n+pos[i][0]*n; y=(np.dot(q,V)+1)/2*n+pos[i][1]*n
    d.ellipse([x-4,y-4,x+4,y+4],fill='cyan',outline='black'); d.text((x+7,min(y-9,3*n-26)),name,font=fs,fill='white',stroke_width=3,stroke_fill='black')
for m in [("Olympus Mons",18.6,226.2),("Valles Marineris",-13,295),("Arsia",-8.4,239.9),("Ascraeus",11.9,255.5),("Hellas",-42,70),("Argyre",-50,316),("Elysium",25,147)]: mark(*m)
net.save('mars_cube_net.png')
