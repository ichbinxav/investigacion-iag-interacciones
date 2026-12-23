import gzip,json,csv,math,itertools
import pandas as pd,numpy as np
from tokenizers import Tokenizer
from sklearn.model_selection import StratifiedKFold
p='/mnt/data/Leonardo_LXVIII/'
tok=Tokenizer.from_file(p+'q63tok').compile()
S=[json.loads(l) for l in gzip.open(p+'questions.jsonl.gz','rt')]
old=pd.read_csv('old_bridge.csv.gz');new=pd.read_csv('new_plans.csv.gz')
# Fixed finite candidate family; include multiple settings per corpus.
r_old=[-1,0,1,2,3,5,8,10,15,20,25,30,50,100]
r_new=[-1,0,1,3,5,10,20,30,50,75,100]
# Only combine useful operating regime; report all single settings.
o={(r.domain,int(r.i),int(r.rule)):frozenset(map(tuple,json.loads(r.plan))) for r in old.itertuples()}
v={(r.domain,int(r.i),r.model,int(r.anchor),int(r.rule)):frozenset(map(tuple,json.loads(r.plan))) for r in new.itertuples() if r.anchor==0}
names=[('old',k) for k in r_old]+[(m,k) for m in ['dense','hybrid'] for k in r_new]
names += [('union',a,b) for a,b in itertools.product([3,5,8,10,15,20,30],[3,5,10,20,30])]
names += [('intersection',a,b) for a,b in itertools.product([0,1,3,5,8,10],[0,1,3,5,10])]
names += [('dense_union',a,b) for a,b in itertools.product([3,5,10,20],[3,5,10,20])]
names += [('unioncheap',a,b,c) for a,b,c in itertools.product([5,10,20,30],[5,10,20,30],[30,80,150])]
def render(s,p):
 b=s['sentences'];t=s['titles'];p=sorted(p)
 return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted(set(a for a,l in p)))
def cost(s,p):return len(tok.encode('Answer the question with a short answer.\nQuestion: '+s['question']+'\nContext: '+render(s,p)+'\nAnswer:').ids)
C=np.zeros((len(S),len(names)),dtype='i');Y=np.zeros_like(C);F=np.array([cost(s,frozenset(map(tuple,s['plans']['full']))) for s in S])
# Retain policy plans for chosen cross-fitted and retrospective variants.
plans=[]
for i,s in enumerate(S):
 d,j=s['domain'],s['index'];g=set(zip(s['support']['title'],s['support']['sent_id']))
 seen={};row=[]
 def measure(x):
  if x not in seen:seen[x]=(cost(s,x),int(g<={(s['titles'][a],l) for a,l in x}))
  return seen[x]
 for k,name in enumerate(names):
  typ,*args=name
  if typ=='old':x=o[d,j,args[0]]
  elif typ in ('dense','hybrid'):x=v[d,j,typ,0,args[0]]
  else:
   a,b,*c=args;w=o[d,j,a] if typ!='dense_union' else v[d,j,'dense',0,a];h=v[d,j,'hybrid',0,b]
   if typ=='intersection':x=w&h;x=x or h
   else:
    x=w|h
    if typ=='unioncheap' and measure(x)[0]-measure(h)[0]>c[0]:x=h
  C[i,k],Y[i,k]=measure(x);row.append(x)
 plans.append(row)
 if i%500==0:print('row',i,'unique',len(seen),flush=True)
print('policies',len(names),flush=True)
# Exact Cartesian search over fixed domain-specific policy choices. No per-question oracle.
domains=np.array([s['domain'] for s in S]); targets=[.55,.58,.59,.60,.61,.62,.63,.64]
def candidates(idx):
 a=idx[domains[idx]=='wiki'];b=idx[domains[idx]=='hot'];ca=C[a].sum(0);cb=C[b].sum(0);ya=Y[a].sum(0);yb=Y[b].sum(0)
 return [(int(ca[x]+cb[y]),int(ya[x]+yb[y]),x,y) for x,y in itertools.product(range(len(names)),repeat=2)]
def best(options,budget):return max((r for r in options if r[0]<=budget),key=lambda r:(r[1],-r[0]),default=min(options,key=lambda r:r[0]))
all_=np.arange(len(S));opts=candidates(all_);res=[]
for t in targets:
 c,h,x,y=best(opts,(1-t)*F.sum());print('retrospective',t,1-c/F.sum(),h,names[x],names[y],flush=True);res.append([t,c,h,x,y])
with open('retrospective.csv','w') as f:w=csv.writer(f);w.writerow(['target','tokens','hit','wiki','hot']);w.writerows([[t,c,h,json.dumps(names[x]),json.dumps(names[y])] for t,c,h,x,y in res])
with gzip.open('ensemble_cf.csv.gz','wt') as f:
 w=csv.writer(f);w.writerow(['id','fold','target','cost','hit','full','policy','plan'])
 for k,(train,test) in enumerate(StratifiedKFold(n_splits=5,shuffle=True,random_state=6903).split(all_,domains)):
  opts=candidates(train)
  for t in targets:
   _,_,x,y=best(opts,(1-t)*F[train].sum())
   for j in test:
    z=x if domains[j]=='wiki' else y
    w.writerow([S[j]['id'],k,t,int(C[j,z]),int(Y[j,z]),int(F[j]),json.dumps(names[z]),json.dumps(sorted(plans[j][z]))])
a=pd.read_csv('ensemble_cf.csv.gz');s=a.groupby('target')[['cost','hit','full']].sum();s['saving']=1-s.cost/s.full;s.to_csv('ensemble_cf_summary.csv');print(s)
# Preserve small compact per-policy aggregate and plans for top >60 result.
np.savez_compressed('ensemble_scores.npz',cost=C,hit=Y,full=F);json.dump(names,open('ensemble_names.json','w'))
