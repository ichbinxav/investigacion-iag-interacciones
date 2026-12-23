"""Cociente compacto/rival con remuestreo pareado por familia (10.000)."""
import sys,json,collections
import numpy as np
fs=sys.argv[1:];R=[json.loads(l) for f in fs for l in open(f)]
D=collections.defaultdict(dict)
for r in R:D[r['met']][(r['fam'],r['sem'],r['i'])]=r
C=D['compacto'];K=sorted(C);F=['una','dos','ancha','perfil','tarde'];g=np.random.default_rng(20261223)
idx={f:np.array([j for j,k in enumerate(K) if k[0]==f]) for f in F}
B=np.concatenate([idx[f][g.integers(0,len(idx[f]),(10000,len(idx[f])))] for f in F if len(idx[f])],1)
sal={}
print('automatas',len(K))
for met,d in D.items():
    if met=='compacto':continue
    assert sorted(d)==K,(met,len(d))
    f={}
    for m in('consultas','entrada','salida'):
        a=np.array([C[k][m] for k in K],float);b=np.array([d[k][m] for k in K],float);t=a[B].sum(1)/b[B].sum(1)
        f[m]=[round(a.sum()/b.sum(),4)]+[round(x,4) for x in np.percentile(t,[2.5,97.5])]
    a=np.array([C[k]['consultas'] for k in K]);b=np.array([d[k]['consultas'] for k in K])
    f['gana_empata_pierde']=[int((a<b).sum()),int((a==b).sum()),int((a>b).sum())]
    f['familia']={x:round(a[idx[x]].sum()/b[idx[x]].sum(),3) for x in F if len(idx[x])}
    f['tamano']={m:round(sum(a[j] for j,k in enumerate(K) if C[k]['m']==m)/sum(b[j] for j,k in enumerate(K) if C[k]['m']==m),3) for m in sorted({C[k]['m'] for k in K})}
    f['semilla']={s:round(sum(a[j] for j,k in enumerate(K) if k[1]==s)/sum(b[j] for j,k in enumerate(K) if k[1]==s),3) for s in sorted({k[1] for k in K})}
    sal[met]=f;print(met,json.dumps(f))
print(json.dumps(sal),file=open('resultados/analisis_%s.json'%('final' if 'final' in fs[0] else 'otro'),'w'))
