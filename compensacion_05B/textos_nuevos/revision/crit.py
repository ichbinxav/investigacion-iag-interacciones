import json,numpy as np
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
T=json.load(open(A+'textos.json'));print(T[0].keys(),len(T))
from collections import Counter
print(Counter((t['parte'],t['idioma']) for t in T))
def L(b):
  c,n=b.split('/');return np.load(A+f'{c}/sellado/{n}.npy').astype(float)
P=[('1','compn4','gptq4'),('2a','compn4','gptq_of'),('2b','compn4','awq_of'),('3a','compn3','gptq_of'),('3b','compn3','awq_of'),('E1a','comps3','compn3'),('E1b','comps4','compn4'),('E2','comps3','gptq4'),('E3a','comps3','gptq_of'),('E3b','comps3','awq_of'),('F1','comps3','gptqf4'),('F2','comps4','gptqf4')]
ix={(p,l):[i for i,t in enumerate(T) if t['parte']==p and t['idioma']==l] for p in('examen','noticias') for l in('en','es','zh')}
def run(d,p,seed,N=20000):
  g=np.random.RandomState(seed);tot=0;m=0
  for l in('en','es','zh'):
    v=d[ix[p,l]];n=len(v);w=g.multinomial(n,np.ones(n)/n,size=N);tot=tot+w@v/n/3;m+=v.mean()/3
  return (m,np.percentile(tot,[2.5,97.5]),(tot>=0).mean())
f=lambda x:100*(np.exp(x)-1)
for p in('examen','noticias'):
  print(p)
  for n,a,b in P:
    d=L('wiki/'+a)-L('wiki/'+b)
    lo=[];hi=[];pv=[]
    for s in range(100,140):
      m,q,pp=run(d,p,s);lo.append(f(q[0]));hi.append(f(q[1]));pv.append(pp)
    # analytic
    se=np.sqrt(sum(d[ix[p,l]].var(ddof=1)/len(ix[p,l]) for l in('en','es','zh')))/3
    print(n,a,b,'%.3f  hi range [%.3f,%.3f] lo range [%.3f,%.3f] P(>=0)=%.4f  t-int [%.3f,%.3f] hi>0 in %d/40'%(f(m),min(hi),max(hi),min(lo),max(lo),np.mean(pv),f(m-1.973*se),f(m+1.973*se),sum(h>=0 for h in hi)), {l:round(f(d[ix[p,l]].mean()),2) for l in('en','es','zh')})
d=L('wiki/comps3')-L('wiki/awq_of')
g=np.random.default_rng(999)
hi=[]
for s in range(300):
  m,q,pp=run(d,'examen',5000+s);hi.append(q[1])
print('E3b frac seeds upper>=0',np.mean(np.array(hi)>=0),'median hi',f(np.median(hi)))
m,q,pp=run(d,'examen',1,1000000);print('E3b 1M resamples',f(m),f(q),pp)
