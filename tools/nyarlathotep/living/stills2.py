"""The stills of the second body: python3 stills2.py -> pictures/two, two_face, two_poses"""
import sys; sys.path.insert(0,'.')
from king import *; sys.path.insert(0,'.')
from stance import *; from moves import sand_; from PIL import Image
G=sand_(); M=King(phase=2); sky=(30,32,40); P=finish(M,[king(M)])[0]; print('faces',len(M.B.quads),'bones',len(M.S.b),{k:round(float(v),1) for k,v in P.miss.items() if v>1})
S=lambda Q,y,p,sc,at,W,H: scene(M.B.quads,Q.bones(),y,p,sc,W,H,at,G if p>0 else None,2,sky,(),(130,70))
Image.fromarray(np.concatenate([S(P,170,4,6.6,(0,56,-12),900,1000),S(P,128,7,6.6,(0,56,-14),900,1000)],1)).save('pictures/two.png')
h=P.at('skull',M.skull(0,7,-3)); Image.fromarray(np.concatenate([S(P,y,p,15,h,640,760) for y,p in ((184,0),(140,4),(232,3))],1)).save('pictures/two_face.png')
A=dict(a0=(-60,60,10,1),a4=(60,60,10,1)); K=[dict(bite=(6,112,-30,1),face=(26,0,-10),jaw=6.,bow=(0,-2,-2)), dict(bite=(-4,20,-66,1),face=(18,0,0),jaw=52.,hips=V(0,-9,-4),bow=(16,16,12),armR=V(-30,30,10),armL=V(30,30,10),**A), dict(bite=(34,74,28,1),face=(8,-165,8),jaw=22.), dict(bite=(-4,64,-44,1),face=(8,0,0),jaw=30.,armR=V(-20,58,-36),armL=V(20,56,-38),poleR=V(-1,.5,.4),poleL=V(1,.5,.4),curlR=-22.,curlL=-22.,hips=V(0,-7,-2),bow=(12,12,8))]
R=[finish(M,[king(M,**k)])[0] for k in K]; Image.fromarray(np.concatenate([S(Q,y,6,4.7,(0,56,-10),560,760) for Q,y in zip(R,(145,120,150,150))],1)).save('pictures/two_poses.png')
