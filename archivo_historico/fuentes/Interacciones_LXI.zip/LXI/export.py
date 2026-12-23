from retrieval import *
import itertools
def pairfeatures(q,t,d):
 x,_,_=features(q,t,d);T=[norm(v.split(' (')[0]) for v in t];D=list(map(norm,d))
 n=len(d);W=[set(z.split()) for z in D];Q=set(norm(q).split());A=[set(z.split()) for z in T]
 a,b=np.triu_indices(n,1)
 B=[]
 for i,j in zip(a,b):
    if x[i,1]<x[j,1]:i,j=j,i
    C=W[i]&W[j];U=W[i]|W[j];Z=A[i]|A[j]
    B.append([D[i].find(T[j]),D[j].find(T[i]),len(C),len(C)/len(U),len(C&Q),len(Q-U),len(Q&U),len((W[j]-W[i])&Q),len((W[i]-W[j])&Q),len(Z&Q),len(Z-Q),len(A[i]&W[j]),len(A[j]&W[i]),len(A[i]&A[j]),len(A[i]-W[j]),len(A[j]-W[i]),len((C-Q)-{'the','is','a','of','in','on','and','was','for'}),sum(len(w)>=5 for w in C-Q),sum(len(w)>=5 for w in Q-U)])
 return np.c_[np.maximum(x[a],x[b]),np.minimum(x[a],x[b]),B],a,b
def run():
 rows=next(pq.ParquetFile(p).iter_batches(batch_size=3200)).to_pylist();X=[];Y=[];items=[]
 for i,s in enumerate(rows):
    if 4200<=i<6200:continue
    q,t,d=parts(s);x,a,b=pairfeatures(q,t,d);gold=set(s['supporting_facts']['title'])
    g=np.array([v in gold for v in t]);items.append((i,a,b,g));Y.append(g[a]&g[b]);X.append(x.astype('f'))
    if i==3199:
        model=G(max_iter=135,max_leaf_nodes=15,min_samples_leaf=40,learning_rate=.09,random_state=61,early_stopping=False).fit(np.vstack(X),np.concatenate(Y))
        from controller import save;save(model);return
 vals=np.split(model.predict_proba(np.vstack(X))[:,1],np.cumsum(list(map(len,X)))[:-1])
 mins=[];scores=[]
 for (i,a,b,g),v in zip(items,vals):
    z=(np.bincount(a,v,minlength=len(g))+np.bincount(b,v,minlength=len(g)))/v.sum()
    scores.append(z);mins.append(min(z[g]))
 c=np.sort(mins[:1000]);print(c[9],c[4])
 with open('pairs.csv','w') as f,open('pairs.jsonl','w') as out:
    w=csv.writer(f);w.writerow('i method tokens full evidence selected'.split())
    for (i,a,b,g),z in zip(items[1000:],scores[1000:]):
        q,t,d=parts(rows[i])
        def size(ix):return length(q+'\n'+'\n'.join(d[j] for j in ix))
        sets=dict(full=list(range(len(d))),p99=np.where(z>=c[9])[0].tolist(),p995=np.where(z>=c[4])[0].tolist(),top3=sorted(np.argsort(-z)[:3].tolist()))
        full=size(sets['full'])
        for m,use in sets.items():w.writerow([i,m,size(use),full,int(set(np.where(g)[0])<=set(use)),len(use)])
        out.write(json.dumps(dict(i=i,sets=sets,scores=z.tolist()))+'\n')
 print(pd.read_csv('pairs.csv').groupby('method').sum())
if __name__=='__main__':run()
