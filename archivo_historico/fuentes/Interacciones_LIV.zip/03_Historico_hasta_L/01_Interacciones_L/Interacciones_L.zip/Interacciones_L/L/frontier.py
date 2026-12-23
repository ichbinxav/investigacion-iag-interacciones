from optical_lib import *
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
with open('front.csv','w') as f,open('frontfit.csv','w') as g:
 w=csv.writer(f);w.writerow(['ch','bg','fl','method','m','d','tv','us'])
 wg=csv.writer(g);wg.writerow(['ch','m','kind','d','seconds','gap','P'])
 for ch in [0,1]:
    def get(key):return np.stack([data[key][i][:,ch] for i in range(1,11)])
    signals=np.stack([get(k).mean(0) for k in train])
    signals[:,0]=0
    P=(signals**2/np.sum(signals**2,axis=1,keepdims=True)).mean(0)
    order=np.argsort(-P)
    for m in [40,42,44,46,48,38,36,34,32,56,256]:
        for k in ['power','cert','repair','cake']:
            gap=0;begin=clock()
            if k=='cert':
                try:ii,gap=optimize(P,m)
                except RuntimeError:continue
            if k=='repair':
                ii=repair(order,m)
                if ii is None:continue
            if k=='power':ii=order[:m]
            if k=='cake':ii=cake[:m]
            d=dist(ii);wg.writerow([ch,m,k,d,clock()-begin,gap,P[ii].sum()]);g.flush()
            if k=='cert':np.savetxt(f'ids{ch}_{m}.txt',ii,fmt='%i')
            for key in test:
                x=get(key);t=clock();v,tv=measure(x,ii);dt=clock()-t
                w.writerow([ch,*key,k,m,d,loss(tv),dt*1e6])
            f.flush()
