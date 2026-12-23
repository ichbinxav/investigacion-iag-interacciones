import json,numpy as np,collections
c='../velocidad_salida/'; g=np.random.default_rng(99)
for a in('tiempos','tiempos_v2','tiempos_metal'):
    D=[json.loads(l) for l in open(c+a+'.jsonl')]
    print(a,len(D),'carga',min(d['carga'] for d in D),max(d['carga'] for d in D),'series',sorted({(d['disp'],d['serie']) for d in D}))
    T=collections.defaultdict(dict)
    for d in D: T[d['disp'],d['modo'],d['n'],d['fmt']][d['serie'],d['ronda']]=(d['ms'],d['pos'],d['carga'])
    for (dp,m,n,f) in sorted(T):
        if f!='mix':continue
        for o in('q5','q6'):
            A,B=T[dp,m,n,'mix'],T[dp,m,n,o]; k=sorted(A); assert set(A)==set(B)
            r=np.log([A[x][0]/B[x][0] for x in k]); s=np.array([x[0] for x in k]); S=sorted(set(s)); M=[np.median(r[s==q]) for q in S]
            bs=[np.median(np.concatenate([g.choice(r[s==q],(s==q).sum()) for q in g.choice(S,len(S))])) for _ in range(2000)]
            t=np.mean(M)+np.array([-1,1])*2.365*np.std(M,ddof=1)/len(S)**.5
            first=[A[x][0]/B[x][0] for x in k if A[x][1]==0]
            print(dp,m,n,'mix/'+o,'med %.3f'%np.exp(np.median(r)),'boot',np.exp(np.percentile(bs,[2.5,97.5])).round(3),'t-series',np.exp(t).round(3),'min/min %.3f'%(min(A[x][0] for x in k)/min(B[x][0] for x in k)),'cuartil bajo %.3f'%(np.percentile([A[x][0] for x in k],10)/np.percentile([B[x][0] for x in k],10)),'med ms %.1f %.1f'%(np.median([A[x][0] for x in k]),np.median([B[x][0] for x in k])),'series',np.exp(M).round(2))
