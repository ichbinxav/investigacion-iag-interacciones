import pyarrow.parquet as pq,numpy as np,pandas as pd,hashlib,csv,re,time,json
from sklearn.ensemble import HistGradientBoostingClassifier as G
from rank_bm25 import BM25Okapi
from tokenizers import Tokenizer
tok=Tokenizer.from_file('tokenizer.json').compile()
def length(x):return len(tok.encode(x).ids)
def words(x):return re.findall('[a-z0-9]+',x.lower())
def norm(x):return ' '+' '.join(words(x))+' '
p='../hp4.parquet'
def data():
 assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()=='c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6'
 return next(pq.ParquetFile(p).iter_batches(batch_size=6200)).to_pylist()
def parts(s):
 t=s['context']['title'];q=s['question'];d=[x+'\n'+''.join(y) for x,y in zip(t,s['context']['sentences'])]
 return q,t,d
def features(q,t,d):
 n=len(d);Q=norm(q);D=list(map(norm,d));T=[norm(x.split(' (')[0]) for x in t]
 raw=BM25Okapi([words(x) for x in d]).get_scores(words(q))
 base=raw/max(.01,max(raw))+1.5*np.array([x in Q for x in T])
 bonus=np.zeros(n)
 for i in np.argsort(-base)[:2]:
    for j in range(n):
        if i!=j and len(T[j])>5 and T[j] in D[i]:bonus[j]+=.65*base[i]
 link=base+bonus
 edge=np.array([[float(i!=j and len(T[j])>3 and T[j] in D[i]) for j in range(n)] for i in range(n)])
 W=[set(x.split()) for x in D];query=set(Q.split());idf={x:1/sum(x in w for w in W) if any(x in w for w in W) else 0 for x in query}
 def vals(x):
    u=set(x.split());a=u&query
    return [len(a),len(a)/max(1,len(u)),sum(idf[k] for k in a),sum(len(k)>4 for k in a),len(u)]
 feats=[]
 for i in range(n):
    v=[raw[i],base[i],link[i],bonus[i],sum(link>link[i]),sum(base>base[i]),max(base)-base[i],max(link)-link[i],float(T[i] in Q),len(t[i]),len(d[i]),len(q),int('both' in Q)]
    for x in (D[i],T[i],D[i].split(' ')[1:16]):
        v+=vals(x if isinstance(x,str) else ' '.join(x))
    for e in (edge[:,i],edge[i]):
        v.extend([sum(e),max(e*base),sum(e*base),max(e*link),max(e*(base==max(base)))])
    for j in np.argsort(-base)[:2]:
        v.extend([float(i==j),edge[i,j],edge[j,i],len(W[i]&W[j]),len(query&(W[i]-W[j])),len(set(T[i].split())&W[j])])
    feats.append(v)
 return np.array(feats),raw,link
def train():
 rows=data();L=[];gold=[];A=[];n=[];dt=[]
 for i,s in enumerate(rows):
    q,t,d=parts(s);start=time.perf_counter();x,r,l=features(q,t,d);dt.append(time.perf_counter()-start)
    L.append(x);A.append((r,l));gold.append(np.array([a in s['supporting_facts']['title'] for a in t]));n.append(len(t))
    if i==3199:
        model=G(max_iter=135,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=.08,random_state=61,early_stopping=False).fit(np.vstack(L),np.concatenate(gold))
        print('trained',flush=True)
 start=time.perf_counter();scores=np.split(model.predict_proba(np.vstack(L))[:,1],np.cumsum(n)[:-1])
 print('batch model scoring in seconds',time.perf_counter()-start,flush=True)
 mins=np.sort([min(sc[g]) for sc,g in zip(scores[3200:4200],gold[3200:4200])])
 cuts={'c99':mins[9],'c995':mins[4]};print('cuts',cuts,flush=True)
 known=set(x for a in rows[:4200] for x in a['context']['title'])
 qs={norm(a['question']) for a in rows[:4200]}
 with open('test.csv','w') as f,open('selections.jsonl','w') as g:
    w=csv.writer(f);w.writerow('i id kind method tokens full evidence selected unseen feature_ms'.split())
    for i in range(4200,6200):
        s=rows[i];q,t,d=parts(s);r,l=A[i];sc=scores[i];idx=list(range(len(d)))
        def size(js):return length(q+'\n'+'\n'.join(d[j] for j in js))
        full=size(idx);cost=[length(x+'\n')-1 for x in d];target=set(s['supporting_facts']['title'])
        unseen=int(not (known & set(t)) and norm(q) not in qs)
        sets={'full':idx}
        for name,v in [('bm25',r),('lx',l),('boost',sc)]:
            use=[];total=length(q)
            for j in np.argsort(-v):
                if total+cost[j]<=full//2:use.append(int(j));total+=cost[j]
            while use and size(use)>full//2:use.pop()
            sets[name]=sorted(use)
        for k,z in cuts.items():sets[k]=[int(j) for j in np.where(sc>=z)[0]]
        for k,use in sets.items():
            w.writerow([i,s['id'],s['type'],k,size(use),full,int(target<={t[j] for j in use}),len(use),unseen,dt[i]*1000])
        g.write(json.dumps(dict(i=i,sets=sets,scores=sc.tolist()))+'\n')
        if i%100==99:g.flush();f.flush()
 z=pd.read_csv('test.csv');print(z.groupby('method')[['tokens','full','evidence','selected','unseen']].sum())
if __name__=='__main__':train()
