from optical_lib import *
import pandas as pd
def get(key,ch):return np.stack([data[key][i][:,ch] for i in range(1,11)])
S=np.stack([np.stack([get(k,c).mean(0) for k in train]) for c in [0,1]])
S[:,:,0]=0
P=(S**2/np.sum(S**2,axis=2,keepdims=True)).mean((0,1))
order=np.argsort(-P)
def repair(order,m):
 ids=list(order[:m])
 for _ in range(m):
    if dist(ids)>=9:return np.array(ids)
    V=H[ids,1:].sum(0)
    def score(V):return np.maximum(abs(V)-(m-18),0).sum(axis=-1)
    base=score(V)
    extras=np.setdiff1d(order,ids)
    best=(base,1e9)
    for i in reversed(range(m)):
        ss=score(V-H[ids[i],1:]+H[extras,1:])
        j=np.lexsort((-P[extras],ss))[0]
        if (ss[j],P[ids[i]]-P[extras[j]])<best:
            best=ss[j],P[ids[i]]-P[extras[j]];step=i,extras[j]
    if best[0]>=base:return None
    ids[step[0]]=step[1]
 return None
with open('greedy.csv','w') as f:
 w=csv.writer(f);w.writerow(['m','match','d','seconds','ch','bg','fl','tv'])
 for m in [32,36,38,40,41,42,43,44,45,46,48,56]:
    cert=np.loadtxt('joint%d.txt'%m,dtype=int)
    start=clock();ii=repair(order,m);elapsed=clock()-start
    if ii is None:print('no feasible solution found',m);continue
    match=int(set(ii)==set(cert))
    print(m,match,dist(ii),elapsed,flush=True)
    for c in range(2):
        for key in test:
            w.writerow([m,match,dist(ii),elapsed,c,*key,loss(measure(get(key,c),ii)[1])])
