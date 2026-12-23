"""6: riesgo exacto de la defensa de lecturas al azar (sin reemplazo) y reparto real de fallos guardado por cz_h90_h100."""
from math import comb
import gzip,json,sys
for N in (121,127):
    print('N',N,{D:{k:round(100*comb(N-D,k)/comb(N,k),1) for k in (16,32,64)} for D in (1,3,6,12,18,24,60)})
    for k in (16,32):print('  con',k,'lecturas, minimo de entradas distintas para dejar pasar <=5 %:',next(D for D in range(1,N) if comb(N-D,k)<=.05*comb(N,k)),'de',N)
R=[r for f in sys.argv[1:] for r in json.load(gzip.open(f))]
v=[(r['m']['cold']['dif'],r['N'],r['m']['cold']['resto']) for r in R if not r['m']['cold']['ok'] and not r['m']['cold']['abst']]
for a,b in ((0,.05),(.05,.10),(.10,.2),(.2,1.01)):
    z=[(d,N,q) for d,N,q in v if a<=d/N<b]
    if z:print('entradas distintas entre %.0f y %.0f %%: %d de %d falsos; se cuelan con 16 lecturas (esperado) %.1f %%'%(100*a,100*b,len(z),len(v),100*sum(comb(q-d,16)/comb(q,16) for d,N,q in z)/len(z)))
