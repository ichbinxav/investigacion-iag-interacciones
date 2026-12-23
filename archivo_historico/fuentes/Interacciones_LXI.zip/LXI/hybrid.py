from pairs import *
from controller import Selector
agent=Selector()
def batches():
 for i,batch in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
    if i>=55:break
    yield from batch.to_pylist()
rows=batches();known=set();cases={}
def fit(X,Y):
 return G(max_iter=135,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=.09,random_state=61,early_stopping=False).fit(np.vstack(X),np.concatenate(Y))
def scores(M,X):
 return np.split(M.predict_proba(np.vstack(X))[:,1],np.cumsum(list(map(len,X)))[:-1])
X=[];Y=[];A=[];B=[];idx=[];old=[]
for i,s in enumerate(rows):
 q,t,d=parts(s)
 if i<4000:known.add(norm(q))
 else:cases[i]=s
 ix,z=agent.select(q,t,d);old.append(ix)
 if z is None:z=np.zeros(len(t))
 x,a,b=pairfeatures(q,t,d);idx.append((a,b));g=np.isin(t,s['supporting_facts']['title'])
 A.append(x.astype('f'));B.append(g[a]&g[b]);X.append(np.c_[features(q,t,d)[0],z]);Y.append(g)
 if i%500==0:print(i,flush=True)
 if i==2499:mp=fit(A,B);md=fit(X,Y)
P=scores(mp,A);D=scores(md,X);out=[]
Z=[(np.bincount(a,v,minlength=len(g))+np.bincount(b,v,minlength=len(g)))/v.sum() for (a,b),g,v in zip(idx,Y,P)]
methods=dict(doc=D,pair=Z,mix=[np.sqrt(z*d) for z,d in zip(Z,D)])
threshold={m:np.sort([min(z[y]) for z,y in zip(V[2500:4000],Y[2500:4000])]) for m,V in methods.items()}

for i in range(4000,5500):
 s=cases[i];q,t,d=parts(s);g=set(s['supporting_facts']['title']);all_=list(range(len(d)))
 sets={'full':all_,'frozen':old[i]}
 for m,V in methods.items():
    for k in (7,11,15):sets[m+str(k)]=np.where(V[i]>=threshold[m][k-1])[0].tolist() if len(set(t))==len(t) else all_
 token={}
 for m,j in sets.items():
    if tuple(j) not in token:token[tuple(j)]=length(q+'\n'+'\n'.join(d[l] for l in j))
    out.append([s['id'],m,token[tuple(j)],int(g<={t[l] for l in j}),len(g),len(j),str(j),int(norm(q) in known)])
df=pd.DataFrame(out,columns='id method tokens hit ngold docs indices dup'.split());df.to_csv('hybrid.csv',index=False)
print(df.groupby('method')[['tokens','hit','docs','dup']].sum());print(df.groupby(['method','ngold']).hit.agg(['sum','count']))
