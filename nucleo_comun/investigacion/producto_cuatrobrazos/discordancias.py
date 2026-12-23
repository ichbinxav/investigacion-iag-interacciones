# Relectura de respuestas ya generadas (0,5B): discordancia entre contextos, para calcular muestra
from comun4 import *
R=common.choose(common.load(),3205); G={r['id']:r['gold'] for r in R}; D={r['id']:r['domain'] for r in R}
print('claves',list(R[0])[:12]); M={m:lee(m) for m in ('full','E','prior','I','C','bm25_docs')}
ac=lambda m,i: common.contains(M[m][i]['answer'],G[i])
def par(a,b,dom=None):
    ids=[r['id'] for r in R if r['id'] in M[a] and r['id'] in M[b] and dom in (None,D[r['id']])]
    x=np.array([ac(a,i) for i in ids]);y=np.array([ac(b,i) for i in ids]);d=x-y
    print(f"{a:5}-{b:9} {dom or 'todas':9} n={len(ids):4} {x.mean():.3f} {y.mean():.3f} dif={d.mean():+.4f} disc={abs(d).mean():.4f} dt={d.std(ddof=1):.3f} tokens {sum(M[a][i]['input'] for i in ids)/sum(M[b][i]['input'] for i in ids):.3f}")
par('E','full')
for d in sorted(set(D.values())): par('E','full',d)
par('E','prior');par('E','I');par('E','C');par('E','bm25_docs');par('prior','full')
print('cortadas a 32: ',{m:round(np.mean([v['output']>=32 for v in M[m].values()]),3) for m in M})
