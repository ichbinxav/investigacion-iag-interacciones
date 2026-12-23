from pairs import *
import pickle
def prompt(q,d,j):
 return 'Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+'\n'.join(d[l] for l in sorted(j))+'\nAnswer:'
def calc(q,t,d):
 x=features(q,t,d)[0];p,a,b=pairfeatures(q,t,d)
 return x,p.astype('f'),a,b
def model(X,Y,lr):
 return G(max_iter=135,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=lr,random_state=61,early_stopping=False).fit(np.vstack(X),np.concatenate(Y))
def scores(M,x,p,a,b):
 v=M[0].predict_proba(x)[:,1];w=M[1].predict_proba(p)[:,1]
 z=(np.bincount(a,w,minlength=len(x))+np.bincount(b,w,minlength=len(x)))/w.sum()
 return [v,z,np.sqrt(v*z)]
def choose(v,t,h):
 return list(range(len(t))) if len(t)<2 or len(set(t))!=len(t) else sorted(set(np.where(v>=h)[0].tolist()+np.argsort(-v)[:2].tolist()))
def learn(rows):
 X=[];P=[];Y=[];Z=[]
 for i,s in enumerate(rows[:2500]):
    q,t,d=parts(s);x,p,a,b=calc(q,t,d);g=np.isin(t,s['supporting_facts']['title'])
    X.append(x);P.append(p);Y.append(g);Z.append(g[a]&g[b])
 print('features',flush=True)
 M=model(X,Y,.08),model(P,Z,.09)
 print('fit',flush=True);mins=[]
 for s in rows[2500:4000]:
    q,t,d=parts(s);g=np.isin(t,s['supporting_facts']['title'])
    mins.append([min(v[g]) for v in scores(M,*calc(q,t,d))])
 return M,np.sort(mins,axis=0)[6]
def run():
 rows=next(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=4000)).to_pylist()
 M,h=learn(rows);print(h,flush=True)
 pickle.dump((M,h),open('local.pkl','wb'));known={norm(s['question']) for s in rows};del rows
 with open('sets.jsonl','w') as f,open('test.csv','w') as o:
    w=csv.writer(o);w.writerow('i id method tokens hit n docs extra duplicate seconds'.split())
    for k,batch in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
        if k<55:continue
        if k>=75:break
        for l,s in enumerate(batch.to_pylist()):
            i=k*100+l;q,t,d=parts(s);start=time.perf_counter();v,z,u=scores(M,*calc(q,t,d))
            j=choose(u,t,h[2]);sec=time.perf_counter()-start;top=sorted(np.argsort(-u)[:2].tolist())
            def size(ix):return length(prompt(q,d,ix))
            budget=size(j);match=[]
            for r in np.argsort(-v).tolist():
                if size(match+[r])<=budget:match.append(r)
            sets=dict(full=list(range(len(d))),mix=j,doc=choose(v,t,h[0]),pair=choose(z,t,h[1]),top=top,matched=sorted(match))
            gold=set(s['supporting_facts']['title'])
            for m,ix in sets.items():w.writerow([i,s['id'],m,size(ix),int(gold<={t[r] for r in ix}),len(gold),len(ix),len(set(ix)-set(top)),int(norm(q) in known),sec])
            f.write(json.dumps([i,sets])+'\n');f.flush()
        print(k,flush=True);o.flush()
if __name__=='__main__':run()
