"""One still of each blow of the second body: python3 stills2_blows.py -> pictures/two_blows.png"""
import sys; sys.path.insert(0,'.')
from king import *; sys.path.insert(0,str(HERE))
from moves import *; import moves2; from PIL import Image
M=King(phase=2); G=sand_(); sky=(30,32,40); I=[]
for n,i,y,at,sc in (('strike',21,118,(0,56,-34),3.7),('scythe',42,165,(8,56,-16),4.0),('anvil',30,150,(0,72,-8),3.7),('spew',60,165,(0,62,-14),4.0),('haul',38,118,(0,58,-52),3.5),('behind',32,60,(0,56,28),3.7),('seize',52,150,(0,62,-12),4.0),('birth',74,160,(0,72,-8),3.7)):
    P,x=moves2.MOVES2[n](M); I.append(scene(M.B.quads,shifted(P[i],-x['travel'][i]),y,6,sc,480,620,at,G,2,sky,(),(130,70)))
Image.fromarray(np.concatenate([np.concatenate(I[:4],1),np.concatenate(I[4:],1)],0)).save('pictures/two_blows.png')
