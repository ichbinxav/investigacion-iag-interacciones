"""Auditoría posterior separada del cronometraje y del selector."""
import sys,os,json
import numpy as np
from pathlib import Path
from formato import build,decode
root=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from model import Model
m=Model(70,'safe')
blob=build(m)
u,Q,meta,sums,digest=decode(blob)
W=np.vstack([w for i,w in m.stream('embed_out.weight')]).astype('d')
assert m and len(W)==len(Q)
Y=Q.astype('d')
X=np.vstack([np.load(p+'.npy') for p in ('devStates','70teacher')]).astype('d')
v=np.max(abs(X),axis=1)/int(sys.argv[2])
A=np.rint(X/v[:,None])
d=np.linalg.norm(X-A*v[:,None],axis=1)
res=[];worst=0
for off in range(0,len(X),32):
 sl=slice(off,off+32)
 approx=(A[sl]@Y.T)*v[sl,None]*meta[:,0]+(X[sl]@u)[:,None]*meta[:,3]
 margins=np.linalg.norm(X[sl],axis=1)[:,None]*meta[:,1]+d[sl,None]*meta[:,2]+1e-4
 real=X[sl]@W.T
 worst=max(worst,float(np.max(abs(real-approx)/margins)))
 for z,b,t in zip(approx,margins,real):
    g=int(t.argmax());l=z-b;h=z+b
    value=t[g];h[g]=-np.inf;t[g]=-np.inf
    ids=np.arange(len(h))
    def count(arr,v):return int(np.count_nonzero((arr>v)|((arr==v)&(ids<g))))
    c=1+count(h,value)
    if not count(t,l[g]):c=min(c,count(h,l[g]))
    res.append(c)
assert worst<=1
info=dict(estado_dev=sum(res[:1024]),estado_teacher=sum(res[1024:]),sin_abrir=res.count(0),maximo=max(res),max_error_sobre_cota=worst)
print(info)
(root/('auditoria'+sys.argv[2]+'.json')).write_text(json.dumps(info,indent=2)+'\n')
