from select62 import *
import itertools
cfg=list(itertools.product([0,.25,.5,.75,1],[0,.5,1]))
def pred(q,t,d,M):
 v,z,u=scores(M,*calc(q,t,d));cost=np.array([length(r) for r in d])
 vals=np.stack([v**(1-r)*z**r/(cost/100)**p for r,p in cfg])
 return vals,cost
def risk(vals,g):
 a=vals.copy();np.put_along_axis(a,np.argsort(-a,axis=1)[:,:2],1e9,axis=1)
 return a[:,g].min(1)
def go():
 M,_=pickle.load(open('local.pkl','rb'));U=[];C=[];R=[];known=set();out=[]
 for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
    if k==95:break
    if 55<=k<75:continue
    for j,s in enumerate(b.to_pylist()):
        q,t,d=parts(s)
        if k<55:known.add(norm(q))
        if k<25:continue
        a,c=pred(q,t,d,M);gold=set(s['supporting_facts']['title']);g=np.isin(t,list(gold))
        if k<55:
            R.append(risk(a,g) if len(set(t))==len(t) else np.full(len(cfg),1e9))
            if k<40:U.append(a);C.append(c)
            continue
        def size(ix):return length(prompt(q,d,ix))
        sets={'full':list(range(len(d)))}
        for m,l in [('optimized',best),('mix',6),('doc',0),('pair',12)]:
            sets[m]=choose(a[l],t,h[l])
        cap=size(sets['optimized']);sets['matched']=[]
        for r in np.argsort(-a[0]).tolist():
            if size(sets['matched']+[r])<=cap:sets['matched'].append(r)
        for m,v in sets.items():out.append([k*100+j,m,size(v),int(gold<={t[r] for r in v}),len(gold),int(norm(q) in known),str(v)])
    if k==39:
        h=np.sort(R,axis=0)[6];total=np.zeros(len(cfg))
        for a,c in zip(U,C):
            ok=a>=h[:,None];np.put_along_axis(ok,np.argsort(-a,axis=1)[:,:2],True,axis=1);total+=ok@c
        best=int(np.argmin(total));print('dev',list(zip(cfg,total.tolist())),'choice',best,cfg[best],flush=True);R=[]
    if k==54:h=np.sort(R,axis=0)[6];print('cal',h,flush=True)
    if k%5==0:print(k,flush=True)
 a=pd.DataFrame(out,columns='i method tokens hit ngold duplicate indices'.split());a.to_csv('frontier.csv',index=False)
 print(a.groupby('method')[['tokens','hit','duplicate']].sum())
if __name__=='__main__':go()
