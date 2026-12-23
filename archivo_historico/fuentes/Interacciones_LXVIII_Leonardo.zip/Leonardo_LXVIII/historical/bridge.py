exec(open('sentence.py').read().split('out=[]')[0])
from collections import Counter
import math
keys='born birth death died country nationality director directed film release released spouse married award occupation producer band genre author father mother brother sister grandmother grandfather city date year where when earlier later older younger first same both place located'.split()
def features(s,ids):
 q=words(s['question']); t=s['context']['title'];b=s['context']['sentences'];titles=[words(x) for x in t];X=[];idx=[]
 bag=[words(' '.join(ss)) for ss in b]; c=Counter(w for j in ids for w in bag[j])
 for j in ids:
  u=titles[j];v=q-u
  for l,x in enumerate(b[j]):
   a=words(x);h=[len(a&titles[k])/max(1,len(titles[k])) for k in ids if k!=j]
   X.append([l,len(b[j]),len(a),len(x),len(q&u),len(q&a),len(v&a),len(u&a),len(q&a)/max(1,len(a)),len(v&a)/max(1,len(v)),max(h+[0]),sum(h),sum(z==1 for z in h),len([z for z in a if z.isdigit()]),sum(c[z]>1 for z in a if len(z)>4),sum(w[0].isupper() for w in x.split()),len(ids),len(q),*[int(k in q)*2+int(k in a) for k in keys]])
   idx.append((j,l))
 return X,idx
out=[]
for domain,path,start,n in [('wiki','/tmp/wiki.parquet',7500,2000),('hot','/mnt/data/hp4.parquet',6200,1205)]:
 if domain=='wiki':plans={i:x['lxii'] for i,x in map(json.loads,open('../LXIV/wiki_plans.jsonl'))}
 else:plans={int(x.i):ast.literal_eval(x.ids) for _,x in pd.read_csv('../LXII/hotpot.csv').query("method=='cal'").iterrows()}
 p=pq.read_table(path);S=p.slice(0,3000).to_pylist()+p.slice(start,n).to_pylist()
 X=[];I=[];Y=[]
 for i,s in enumerate(S):
  t=s['context']['title'];g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']))
  ids=[j for j,z in enumerate(t) if z in s['supporting_facts']['title']] if i<3000 else sorted(plans[start+i-3000])
  x,ix=features(s,ids);X.append(x);I.append(ix);Y.append([(t[j],l) in g for j,l in ix])
 clf=G(max_iter=150,max_leaf_nodes=15,min_samples_leaf=20,learning_rate=.08,early_stopping=False,random_state=67)
 clf.fit(np.vstack(X[:2000]),np.concatenate(Y[:2000]))
 P=np.split(clf.predict_proba(np.vstack(X[2000:]))[:,1],np.cumsum(list(map(len,X[2000:])))[:-1])
 cuts=sorted(min(v[y],default=1.) for v,y in zip(P[:1000],Y[2000:3000]))
 for k,s in enumerate(S[3000:]):
  i=k+start;t=s['context']['title'];b=s['context']['sentences'];j=sorted(plans[i]);ix=I[3000+k];v=P[1000+k];g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']))
  for r in [-1,0,1,2,3,5,8,10,15,20,25,30,50,100]:
   cut=0 if r<0 else cuts[r];choice=set((a,l) for (a,l),score in zip(ix,v) if not l or score>=cut)
   if len(t)!=len(set(t)):j=list(range(len(t)));choice=set(ix)
   ds=[t[a]+'\n'+''.join(x for l,x in enumerate(b[a]) if (a,l) in choice) for a in j]
   out.append([domain,i,r,cut,count(s['question'],ds),int(g<={(t[a],l) for a,l in choice}),json.dumps(sorted(choice))])
 print(domain,flush=True)
d=pd.DataFrame(out,columns='domain i rule cut tokens hit plan'.split());d.to_csv('bridge.csv.gz',index=False)
print(d.groupby('rule')[['tokens','hit']].sum())
