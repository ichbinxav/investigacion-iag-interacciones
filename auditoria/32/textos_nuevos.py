import numpy as np,json,sys;import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/codec'];import weights as w,os
for k in('GPTQ','AWQ'):
 s=w.ST(getattr(w,k));g={}
 for n in s.keys():a,b=s.h[n]['data_offsets'];t='embed' if 'embed' in n else 'lm_head' if 'lm_head' in n else 'norma/sesgo' if 'norm' in n or n.endswith('bias') else 'internas';g[t]=g.get(t,0)+b-a
 print(k,g)
R=sys.argv[1]+'/compensacion_05B/textos_nuevos/';X=json.load(open(R+'textos.json'));I=np.array([x['idioma'] for x in X]);P=np.array([x['parte'] for x in X]);L=lambda b:np.load(R+b.replace('/','/sellado/')+'.npy')
f=lambda z:100*np.expm1(z)
for a,b in(('wiki/compn4','wiki/gptq4'),('wiki/compn3','wiki/gptq_of'),('wiki/comps3','wiki/awq_of'),('wiki/comps3','wiki/gptqf4'),('wiki/comps4','wiki/gptqf4'),('tres/comps4','tres/gptqf4'),('tres/comps4','tres/compn4'),('wiki/compn4','wiki/codec4')):
 for p in('examen','noticias'):
  d=L(a)-L(b);G=[d[(P==p)&(I==l)] for l in('en','es','zh')];m=np.mean([g.mean() for g in G]);se=np.sqrt(sum(g.var(ddof=1)/len(g) for g in G))/3;print(a,b,p,'%.2f t-normal [%.2f %.2f]'%(f(m),f(m-1.96*se),f(m+1.96*se)))
