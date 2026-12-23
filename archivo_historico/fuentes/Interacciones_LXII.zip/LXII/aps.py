from select62 import *
def mass(v):
 ids=np.argsort(-v,kind='stable')
 a=np.empty_like(v);a[ids]=1-np.r_[0,np.cumsum(v[ids])[:-1]]/v.sum()
 return a
def hull(v,c):
 ids=np.argsort(-v,kind='stable')
 y=np.r_[np.cumprod((1-v[ids])[::-1])[::-1],1.]
 x=np.r_[0,np.cumsum(c[ids])]
 def slope(i,j):return (y[j]-y[i])/(x[j]-x[i])
 h=[]
 for j in range(2,len(v)+1):
    while len(h)>1 and slope(h[-2],h[-1])<=slope(h[-1],j):h.pop()
    h.append(j)
 a=np.full_like(v,np.inf)
 for i,j in zip(h,h[1:]):a[ids[i:j]]=slope(i,j)
 return a
def run():
 M,_=pickle.load(open('local.pkl','rb'));R=[];out=[];known=set()
 for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
    if k>=106:break
    if 40<=k<95:continue
    for j,s in enumerate(b.to_pylist()):
        i=k*100+j
        if i>=10576:break
        q,t,d=parts(s);gold=set(s['supporting_facts']['title']);g=np.isin(t,list(gold))
        if k<40:known.add(norm(q))
        if k<25:continue
        v,z,u=scores(M,*calc(q,t,d));c=np.array([length(r) for r in d])
        A=dict(doc=v,pair=z,mix=u,apsdoc=mass(v),apsmix=mass(u),hull=hull(v,c))
        if k<40:
            R.append([min(a[g]) if len(set(t))==len(t) else np.inf for a in A.values()]);continue
        ix={'full':list(range(len(d)))}
        for (m,a),th in zip(A.items(),h):ix[m]=choose(a,t,th)
        for m,r in ix.items():out.append([i,m,length(prompt(q,d,r)),int(gold<={t[l] for l in r}),len(gold),int(norm(q) in known),str(r)])
    if k==39:h=np.sort(R,axis=0)[6];print(h,flush=True)
    if k%5==0:print(k,flush=True)
 a=pd.DataFrame(out,columns='i method tokens hit ngold duplicate indices'.split());a.to_csv('aps.csv',index=False)
 print(a.groupby('method')[['tokens','hit','duplicate']].sum())
if __name__=='__main__':run()
