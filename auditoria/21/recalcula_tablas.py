import pandas as pd,numpy as np,json
from scipy.stats import binomtest,beta
def cp(k,n): return (beta.ppf(.025,k,n-k+1),beta.ppf(.975,k+1,n-k) if k<n else 1.)
W=pd.read_csv('wiki_results.csv')[['i','method','tokens','hit']]
c=pd.read_csv('wiki_closure.csv').assign(method='cierre'); A=pd.read_csv('adaptive_results.csv')
W=pd.concat([W,c[W.columns],A[W.columns]])
H=pd.concat([pd.read_csv('hotpot_results.csv')[['i','method','tokens','hit']],pd.read_csv('hotpot_closure.csv').assign(method='cierre')[['i','method','tokens','hit']],pd.read_csv('hotpot_prior_replay.csv').assign(method=lambda d:'prev_'+d.method)])
rng=np.random.default_rng(0)
def cmp(D,x,y):
    T=D.pivot_table(index='i',columns='method',values='tokens');K=D.pivot_table(index='i',columns='method',values='hit')
    d=(T[x]-T[y]).values; a=int(((K[x]==1)&(K[y]==0)).sum());b=int(((K[x]==0)&(K[y]==1)).sum())
    B=[d[rng.integers(0,len(d),len(d))].sum()/T[y].sum() for _ in range(2000)]
    print(f'{x} vs {y}: tokens {d.sum()/T[y].sum():+.4%} IC95 [{np.quantile(B,.025):+.3%},{np.quantile(B,.975):+.3%}]; solo {x} acierta {a}, solo {y} {b}, McNemar p={binomtest(a,a+b).pvalue if a+b else 1:.3f}')
for nm,D in (('WIKI',W),('HOTPOT',H)):
    print('##',nm); g=D.groupby('method').agg(tokens=('tokens','sum'),hit=('hit','sum'),n=('hit','size'))
    f=g.tokens['full']; g['ahorro']=1-g.tokens/f
    g['ic']=[tuple(np.round(cp(k,n),4)) for k,n in zip(g.hit,g.n)]; print(g.sort_values('tokens').to_string())
    T=D.pivot_table(index='i',columns='method',values='tokens'); 
for x,y in [('chosen','lxii'),('maxrel_0','lxii'),('dp','pair'),('dp','lxii'),('cierre','pair'),('dp','greedy'),('dp','mix'),('lxii','pair')]: cmp(W,x,y)
for x,y in [('dp','pair'),('dp','greedy'),('cierre','dp'),('prev_cal','dp')]: cmp(H,x,y)
print('## GEN')
r=[json.loads(x) for x in open('generated.jsonl')]; print(len(r),[x['i'] for x in r if 'skipped' in x])
for m in ['full','lxii','pair','dp']:
    q=[x['results'][m] for x in r if 'results' in x]; print(m,len(q),sum(x['input'] for x in q),sum(x['em'] for x in q),np.mean([x['f1'] for x in q]),sum(x['cpu'] for x in q))
print('## FRASES'); s=pd.read_csv('sentence_results.csv');print(s.groupby('method').sum())
print('## expected');w=pd.read_csv('wiki_results.csv');print(w.groupby('method').expected_cost.sum())
