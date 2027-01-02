import numpy as np, json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=np.fromfile('/tmp/doors.bin',np.uint32).reshape(-1,4).astype(np.int64); S=np.fromfile('/tmp/comps.bin',np.uint32).reshape(-1,5).astype(np.int64); I={r[0]:r[1:] for r in S}
D=D[[d in I for d in D[:,0]]]
def group(P,r):
    t=cKDTree(np.c_[P[:,0]%8192,P[:,1]+10.,np.zeros(len(P))] if P.shape[1]==2 else P,boxsize=[8192,1e9,1e9]); e=t.query_pairs(r,output_type='ndarray'); return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(P),len(P))))[1]
# entrance: door cells of one cave within 7 of each other
key=D[:,0]; lab=np.empty(len(D),np.int64); g=group(D[:,1:3].astype(float),7); _,lab=np.unique(np.c_[g,key],axis=0,return_inverse=True); lab=lab.ravel()
ent=[]
for l in range(lab.max()+1):
    q=D[lab==l]; s=I[q[0,0]]; x=np.median((q[:,1]-q[0,1]+4096)%8192-4096)+q[0,1]; k=q[np.argmin(abs(q[:,1]-x)+abs(q[:,2]-np.median(q[:,2])))]; ent.append([q[0,0],k[1],k[2],k[3],len(q),s[0],s[1],s[2],s[3]])
E=np.array(ent); np.save('/tmp/ent.npy',E); print('all holes in the surface',len(E))
deep=E[:,8]>=400; small=(E[:,5]<60); print('tiny nooks <60 floor cells',small.sum(),' caves without underworld',(~deep&~small).sum(),' lead to underworld',deep.sum())
c,n=np.unique(E[:,0],return_counts=True); print('caves (components) with a door',len(c)); 
big=S[np.argsort(-S[:,1])][:12]; print('biggest undergrounds [cells,min,max,low]',big[:,1:].tolist())
R=~deep&~small; 
for a,b in ((60,150),(150,400),(400,1000),(1000,1e9)): print('closed caves of',a,b,'entrances',(R&(E[:,5]>=a)&(E[:,5]<b)).sum(),'caves',len(set(E[R&(E[:,5]>=a)&(E[:,5]<b),0])))
# through caves: same cave, two doors over 40 apart
t=0
for k in set(E[R,0]):
    q=E[(E[:,0]==k)]; 
    if len(q)>1 and max(np.hypot((a[1]-b[1]+4096)%8192-4096,a[2]-b[2]) for a in q for b in q)>40: t+=1
print('closed caves that come out elsewhere',t)
q=E[deep]; print('undergrounds reached',len(set(q[:,0])),sorted([int((q[:,0]==k).sum()) for k in set(q[:,0])],reverse=True)[:20])
for r in (16,32,64,96,128,192,256,340): print('merge',r,len(set(group(q[:,1:3].astype(float),r))))
json.dump(q[:,[1,2,3,4,0]].tolist(),open('/tmp/q.json','w'))
