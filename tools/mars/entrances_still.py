import numpy as np,json
def load(f,c):
    D=np.fromfile(f,np.uint32).reshape(-1,4).astype(np.int64);S=np.fromfile(c,np.uint32).reshape(-1,5).astype(np.int64);deep={r[0] for r in S if r[4]>=400};return D[[d in deep for d in D[:,0]]]
D=load('/tmp/doors.bin','/tmp/comps.bin'); Q=json.load(open(__file__.replace('_still.py','.json'))); gone=[]
for q in Q:
    dx=abs(D[:,1]-q[0]);dx=np.minimum(dx,8192-dx)
    if np.hypot(dx,D[:,2]-q[1]).min()>12: gone.append(q)
print(len(Q),'natural ways down; closed by what was built:',len(gone),gone)
