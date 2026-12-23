from adaptive import *
def verify(B):
 q=np.loadtxt(f'minimo{B}.csv',delimiter=',',dtype=int,skiprows=1)
 obs=np.full(N,-1);obs[q[:,0]]=q[:,1]
 y=read()
 assert len(changes(y))<=B and np.array_equal(y[q[:,0]],q[:,1])
 # check lower bound by producing a second table for each indispensable label
 for i in q[:,0]:
  for w in set(range(4))-{y[i]}:
   alt=y.copy();alt[i]=w
   if len(changes(alt))<=B:break
  else:raise ValueError(i)
 seen,cc,_=evidence(obs);free=sorted(set(range(len(P)))-set(cc)-{e[0] for e in seen})
 count=valid=0
 for skip in combinations([e[0] for e in seen]+free,B-len(cc)):
  unknown=[i for i in free if i not in skip]
  for signs in product([0,1],repeat=len(unknown)):
   count+=1
   arcs=[e for e in seen if e[0] not in skip]
   for k,h in zip(unknown,signs):
    i,u,v,_,_=P[k];arcs.append((k,i,u,v) if h else (k,i,v,u))
   # independently propagate inequalities until convergence
   lo=np.maximum(obs,0);hi=np.where(obs<0,3,obs)
   while True:
    old=(lo.sum(),hi.sum())
    for k,i,u,v in arcs:
     a,b=P[k][-2:]
     if u>v:a,b=b,a
     lo[b]=np.maximum(lo[b],lo[a]);hi[a]=np.minimum(hi[a],hi[b])
    if (lo>hi).any():break
    if old==(lo.sum(),hi.sum()):
     assert np.array_equal(lo,hi) and np.array_equal(lo,y)
     valid+=1;break
 print(B,len(q),count,valid,flush=True)
 assert valid>0
for b in (1,2):verify(b)
