from select62 import *
from controller import Selector
def rows():
 for k,b in enumerate(pq.ParquetFile('../hp4.parquet').iter_batches(batch_size=100)):
    if 42<=k<62:continue
    for j,s in enumerate(b.to_pylist()):yield k*100+j,s
X=[];Y=[];agent=Selector();R=[];sel=iter(map(json.loads,open('historical.jsonl')));out=[]
for i,s in rows():
 q,t,d=parts(s);x=features(q,t,d)[0];g=np.isin(t,s['supporting_facts']['title'])
 if i<3200:
    X.append(x);Y.append(g)
    if i==3199:m=model(X,Y,.08)
    continue
 v=m.predict_proba(x)[:,1]
 if i<4200:
    _,z=agent.select(q,t,d)
    u=np.sqrt(v*z) if z is not None else np.ones(len(d))
    R.append(min(u[g]))
    continue
 ref=next(sel);assert ref['i']==i
 u=np.sqrt(v*np.array(ref['scores']))
 def size(ids):return length(q+'\n'+'\n'.join(d[l] for l in sorted(ids)))
 def fit(val,cap):
    a=[]
    for l in np.argsort(-val).tolist():
        if size(a+[l])<=cap:a.append(l)
    return a
 base=ref['sets']['p995'];budget=size(base)
 for k,a in [('full',list(range(len(d)))),('old',base),('doc',fit(v,budget)),('mix',fit(u,budget)),('cal',choose(u,t,sorted(R)[4]))]:
    out.append([i,k,size(a),int(set(np.flatnonzero(g))<=set(a)),str(a)])
df=pd.DataFrame(out,columns='i method tokens hit ids'.split());df.to_csv('hotpot.csv',index=False)
print(df.groupby('method')[['tokens','hit']].sum())
