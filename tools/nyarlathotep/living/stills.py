"""The stills of the first body: python3 stills.py -> pictures/king, king_round, face, details"""
import sys; sys.path.insert(0,'.')
from king import *; sys.path.insert(0,'.')
from stance import *; from moves import sand_; from PIL import Image
G=sand_(); M=King(phase=1); sky=(30,32,40); P=finish(M,[king(M,jaw=8)])[0]; print('faces',len(M.B.quads),'texels',M.B.texels())
S=lambda y,p,sc,at,W,H,Q=P: scene(M.B.quads,Q.bones(),y,p,sc,W,H,at,G if p>0 else None,2,sky,(),(120,70))
Image.fromarray(np.concatenate([S(172,4,7.6,(3,54,-4),860,1000),S(140,7,7.6,(3,54,-4),860,1000)],1)).save('pictures/king.png')
Image.fromarray(np.concatenate([S(y,p,6.4,(2,54,0),640,860) for y,p in ((212,6),(92,5),(28,10))],1)).save('pictures/king_round.png')
h=P.at('skull',M.skull(0,8,-3)); Image.fromarray(np.concatenate([S(y,p,17,h,640,760) for y,p in ((186,0),(152,4),(104,3))],1)).save('pictures/face.png')
f=P.tail('footL'); w=P.tail('handR'); c=P.at('chest',V(0,66,-6)); n=P.at('neck',V(0,82,0))
Image.fromarray(np.concatenate([S(y,p,s,a,520,620) for y,p,s,a in ((196,2,13,c),(150,8,13,n),(120,4,15,w),(140,10,13,f+V(0,10,0)))],1)).save('pictures/details.png')
import moves as MV; P_=MV.crown(M)[0]; Image.fromarray(np.concatenate([scene(M.B.quads,P_[78].bones(),y,p,s_,W,900,at,G if s_<8 else None,2,sky,(),(120,70)) for y,p,s_,W,at in ((168,4,7.4,800,(0,58,0)),(180,4,13,800,(0,84,-6)))],1)).save('pictures/crown.png')
