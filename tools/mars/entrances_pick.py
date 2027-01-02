import json,numpy as np
Q=json.load(open('/tmp/q2.json')); ids=[q[4] for q in Q]; main=max(set(ids),key=ids.count); M=[q for q in Q if q[4]==main]; print('into the one big underworld',len(M),'into small separate ones',len(Q)-len(M))
def dist(a,b): x=abs(a[0]-b[0]);x=min(x,8192-x);return np.hypot(x,a[1]-b[1])
rank=sorted(M,key=lambda q:({'tube':0,'hollow':1,'worm':2}[q[5]],-q[3]))
for r in (48,200,300,400,500,700):
    keep=[]; [keep.append(q) for q in rank if all(dist(q,k)>=r for k in keep)]; print(r,len(keep),{k:sum(q[5]==k for q in keep) for k in('tube','hollow','worm')},'away from towns',sum(q[7]>120 for q in keep))
