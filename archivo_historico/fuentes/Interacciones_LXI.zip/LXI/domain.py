from retrieval import *
from controller import Selector,save
a=Selector()
rows=next(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=2500)).to_pylist()[300:]
X=[];Y=[];old=[]
for i,s in enumerate(rows):
 q,t,d=parts(s);ix,z=a.select(q,t,d);old.append(ix)
 if z is None:z=np.zeros(len(t))
 X.append(np.c_[features(q,t,d)[0],z]);Y.append(np.isin(t,s['supporting_facts']['title']))
 if i%200==0:print(i,flush=True)
model=G(max_iter=100,max_leaf_nodes=12,min_samples_leaf=15,learning_rate=.08,random_state=61,early_stopping=False).fit(np.vstack(X[:600]),np.concatenate(Y[:600]))
v=np.split(model.predict_proba(np.vstack(X))[:,1],np.cumsum(list(map(len,X)))[:-1])
mins=np.sort([min(z[y]) for z,y in zip(v[600:1200],Y[600:1200])])
print(mins[2],mins[5]);out=[]
for i in range(1200,len(X)):
 s=rows[i];q,t,d=parts(s);g=set(s['supporting_facts']['title']);all_=list(range(len(d)))
 def ids(k):return np.where(v[i]>=mins[k])[0].tolist() if len(set(t))==len(t) else all_
 for m,j in [('full',all_),('frozen',old[i]),('local995',ids(2)),('local99',ids(5))]:
    out.append([s['id'],m,length(q+'\n'+'\n'.join(d[l] for l in j)),int(g<={t[l] for l in j}),len(g),len(j),str(j)])
df=pd.DataFrame(out,columns='id method tokens hit ngold docs indices'.split());df.to_csv('domain.csv',index=False)
print(df.groupby('method')[['tokens','hit','docs']].sum());print(df.groupby(['method','ngold']).hit.agg(['sum','count']))
