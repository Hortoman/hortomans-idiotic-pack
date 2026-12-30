"""Is anything of the inside to be seen while the body is shut? Empty brackets are good. python3 poke.py"""
import final as F, unborn as U, head as H, numpy as np, collections
F.Final.shade=lambda s:None; b=F.Final(); N=900
for name,qs in (("wait",b.pose(U.WAIT,U.LEGS)),("squeeze",b.pose(U.SQUEEZE,U.LEGS)),("strike",b.pose(U.STRIKE,U.LEGS)),("lying",b.pose(U.LYING,U.DOWN))):
    A=np.concatenate([q.K for q in qs]); mid=(A.min(0)+A.max(0))/2; f=N*.48/np.linalg.norm(A-mid,axis=1).max(); C=collections.Counter()
    for pt in (-40,0,40,70):
        for yw in range(0,360,30):
            im=np.zeros((N,N,3),np.float32); zb=np.zeros((N,N)); cam=H.rot(yw,pt)
            for k,q in enumerate(qs):
                c=(q.K-mid)@cam.T; Z=1500-c[:,2]; X,Y=N/2+c[:,0]*f*1500/Z,N/2-c[:,1]*f*1500/Z; t=np.where(q.tex<0,-1,k+1.).astype(np.float32)
                for I in ((0,1,2),(0,2,3)): i=np.array(I); H._tri(im,zb,X[i],Y[i],1/Z[i],np.array((0,1,1,0.))[i],np.array((0,0,1,1.))[i],t,1.)
            n=np.bincount(np.round(im[...,0]).astype(int).ravel(),minlength=len(qs)+1)[1:]
            for k in np.nonzero(n>3)[0]:
                q=qs[k]
                if q.part in("bone","rib","chest"): a=b.loc.get(q.n); C[(q.part,q.side,round(a[0],1) if a else 0)]=max(C[(q.part,q.side,round(a[0],1) if a else 0)],n[k])
    print(name,dict(C))
