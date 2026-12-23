"""D: veredictos con la BFS de Q=20.000 y 200.000 medida (nuevo) frente a extrapolada (guardado). Uso: CARPETA_cz_h74 nuevo.csv"""
import csv,sys,collections,numpy as np
R=np.random.default_rng(7)
def lee(fs):
    c=collections.defaultdict(dict)
    for f in fs:
        for r in csv.DictReader(open(f)):
            if r['kind']!='kind':c[int(r['kind']),int(r['dup']),int(r['Q'])].setdefault(int(r['modo']),{})[int(r['seed'])]=float(r['us'])
    return c
V=lee([sys.argv[1]+'/r0.csv',sys.argv[1]+'/r1.csv']);N=lee([sys.argv[2]])
def fila(C,k):
    v={m:np.array([C[k][m][s] for s in sorted(C[k][m])]) for m in C[k]};b=min([0,2,3,4],key=lambda m:v[m].mean());out=[b,v[2].mean(),np.median(v[2]),v[2].max()/np.median(v[2])]
    for m in(1,5):
        i=R.integers(0,len(v[b]),(3000,len(v[b])));q=np.percentile(100*(1-v[m][i].sum(1)/v[b][i].sum(1)),[2.5,97.5]);out.append('GANA' if q[0]>0 else 'PIERDE' if q[1]<0 else 'EMPATE')
    return out
T=[collections.Counter(),collections.Counter()]
for k in sorted(V):
    a,b=fila(V,k),fila(N,k);T[0][k[2],a[4]]+=1;T[1][k[2],b[4]]+=1
    if k[2]>=20000:print(k,'guardado: mejor rival modo %d, BFS media %.0f mediana %.0f max/med %.1f, autor %s, rapido %s'%tuple(a),'| nuevo: rival %d, BFS media %.0f mediana %.0f max/med %.1f, autor %s, rapido %s'%tuple(b))
print('cociente del autor, guardado',dict(T[0]));print('cociente del autor, nuevo   ',dict(T[1]))
