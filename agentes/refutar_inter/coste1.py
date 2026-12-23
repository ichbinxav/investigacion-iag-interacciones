import json,gzip,re,string,hashlib,numpy as np
from math import comb
W='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
C=W+'outputs/Benchmarks/Mac_Qwen/Interacciones/';Q='politicas_contexto/resultados/'
B={}
for l in gzip.open(W+'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz','rt'):
    s=json.loads(l);B[s['id']]=s
def rd(m):
    b={}
    for d in(C,'../'+Q):
        try:x={r['id']:r for r in map(json.loads,filter(str.strip,open(d+m+'.jsonl')))}
        except FileNotFoundError:continue
        if len(x)>len(b):b=x
    return b
P={m:rd(m) for m in('full','E','bm25_docs','prior','I','C')};print({m:len(v) for m,v in P.items()})
def N(a):
    a=''.join(c for c in a.lower() if c not in string.punctuation);return ' '.join(w for w in a.split() if w not in('a','an','the'))
def f1(a,g):
    from collections import Counter
    x,y=N(a).split(),N(g).split();k=sum((Counter(x)&Counter(y)).values());return 0 if not k else 2*k/(len(x)+len(y))
cpu={'full':0,'bm25_docs':.0005,'prior':.026}
def V(m,ids):
    d=P[m];return dict(c=np.array([d[i]['input']*2e-6+d[i]['output']*8e-6+cpu.get(m,.0424)/3600 for i in ids]),k=np.array([N(B[i]['gold']) in N(d[i]['answer']) for i in ids],float),e=np.array([N(B[i]['gold'])==N(d[i]['answer']) for i in ids],float),f=np.array([f1(d[i]['answer'],B[i]['gold']) for i in ids]),i=np.array([d[i]['input'] for i in ids]))
g=np.random.default_rng(777)
def cmp(a,b,ids):
    x,y=V(a,ids),V(b,ids);n=len(ids);I=g.integers(0,n,(4000,n));p=lambda v:np.percentile(v,[2.5,97.5]).round(3)
    out=dict(n=n,coste=round(x['c'].sum()/y['c'].sum()-1,4),ic=p(np.concatenate([x['c'][J].sum(1)/y['c'][J].sum(1)-1 for J in np.array_split(I,20)])))
    for k in'kef':
        d=x[k]-y[k];out[k]=(round(x[k].sum(),1),round(y[k].sum(),1),'dif pp',round(100*d.mean(),2),p(100*d[I].mean(1)) if n<1000 else '')
        if k!='f':
            w,l=int((d>0).sum()),int((d<0).sum());out[k]+=(w,l,'p',round(min(1,2*sum(comb(w+l,j) for j in range(min(w,l)+1))/2**(w+l)),4))
    print(a,'vs',b,out)
ids=list(P['E']);cmp('E','full',ids)
i3=[i for i in P['bm25_docs'] if i in P['E'] and i in P['I']];print(len(i3))
for b in('full','bm25_docs','prior','I','C'):cmp('E',b,i3)
cmp('bm25_docs','full',i3);cmp('bm25_docs','prior',i3)
F,E=V('full',ids),V('E',ids);L=F['i'].mean();o=lambda m:np.mean([P[m][i]['output'] for i in ids])
print('N*',1.15*L*2e-6/(E['c'].mean()-o('full')*8e-6-.1*L*2e-6),'f*',(F['c'].sum()-E['c'].sum())/(F['i'].sum()*1.8e-6))
for t in(512,1024,2048,4096):print('prompts completos con menos de',t,(F['i']<t).mean().round(3))
print('max',F['i'].max())
print('por dominio',{d:(round(np.mean([N(B[i]['gold']) in('yes','no') for i in ids if B[i]['domain']==d]),3),sum(B[i]['domain']==d for i in ids)) for d in('wiki','hot')})
