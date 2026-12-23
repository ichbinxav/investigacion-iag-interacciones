import json,pathlib,numpy as np
A=pathlib.Path(__file__).resolve().parent; T=json.load(open(A/'textos.json')); I=np.array([x['idioma'] for x in T]); P=np.array([x['parte'] for x in T]); LG=('en','es','zh'); g=np.random.default_rng(7)
B=['wiki/orig','wiki/gptq_of','wiki/awq_of','wiki/codec4','wiki/compn4','wiki/gptq4','wiki/compn3','tres/compn4','tres/gptq4','tres/compn3']; L={b:np.load(A/(b.replace('/','/sellado/')+'.npy')) for b in B}; pc=lambda x:100*np.expm1(x)
X={(p,l):np.flatnonzero((P==p)&(I==l)) for p in('examen','noticias') for l in LG}; R={k:v[g.integers(0,len(v),(20000,len(v)))] for k,v in X.items()}; OUT={}
def c(a,b,p):
    d=L[a]-L[b]; bo=np.stack([d[R[p,l]].mean(1) for l in LG]); m=[d[X[p,l]].mean() for l in LG]; q=lambda v:[float(pc(z)) for z in np.percentile(v,[2.5,97.5])]; return dict(cambio=[float(pc(np.mean(m))),*q(bo.mean(0))],idioma={l:[float(pc(m[j])),*q(bo[j])] for j,l in enumerate(LG)},mejora=int((d[P==p]<0).sum()),n=int((P==p).sum()))
f=lambda v:'%+.2f [%+.2f, %+.2f]'%tuple(v); V=lambda v:'cumple' if v[2]<0 else 'no cumple' if v[1]>0 else 'no demostrado'
for p in('examen','noticias'):
    print('\n##',p)
    for b in B: r=c(b,'wiki/orig',p); OUT[p,b,'orig']=r; print('%-13s PPL %.3f'%(b,np.exp(np.mean([L[b][X[p,l]].mean() for l in LG]))),'frente al original',f(r['cambio']),{l:f(v) for l,v in r['idioma'].items()})
    for a,b in(('wiki/compn4','wiki/gptq4'),('wiki/compn4','wiki/gptq_of'),('wiki/compn4','wiki/awq_of'),('wiki/compn3','wiki/gptq_of'),('wiki/compn3','wiki/awq_of'),('wiki/compn4','wiki/codec4'),('tres/compn4','tres/gptq4'),('tres/compn4','wiki/gptq_of'),('tres/compn4','wiki/awq_of'),('tres/compn3','wiki/gptq_of'),('tres/compn3','wiki/awq_of'),('tres/compn4','wiki/compn4'),('tres/compn3','wiki/compn3'),('tres/gptq4','wiki/gptq4')): r=c(a,b,p); OUT[p,a,b]=r; print('  %-13s / %-13s'%(a,b),f(r['cambio']),V(r['cambio']),'| mejora %d/%d'%(r['mejora'],r['n']),{l:f(v) for l,v in r['idioma'].items()})
j=lambda *z:'no cumple' if 'no cumple' in z else 'no demostrado' if 'no demostrado' in z else 'cumple'; q=lambda a,b:V(OUT['examen',a,b]['cambio'])
D={'1 metodo':q('wiki/compn4','wiki/gptq4'),'2 rival oficial a 4 bits':j(q('wiki/compn4','wiki/gptq_of'),q('wiki/compn4','wiki/awq_of')),'3 tres bits contra cuatro':j(q('wiki/compn3','wiki/gptq_of'),q('wiki/compn3','wiki/awq_of'))}; print('\nVEREDICTO',D); json.dump(dict(veredicto=D,**{' | '.join(k):v for k,v in OUT.items()}),open(A/'analisis.json','w'),indent=1)
