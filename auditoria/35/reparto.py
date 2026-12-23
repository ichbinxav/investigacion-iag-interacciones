"""Seleccion de intercambios_05B: optimo exacto de la suma y prueba cruzada con las 24 ventanas de eleccion."""
import json, itertools, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]/'intercambios_05B'; I = [json.loads(l) for l in open(R/'resultados.jsonl')]; S = [json.loads(l) for l in open(R/'sondas_paso_bloque_b3_m15.jsonl')]
n0 = np.array(json.load(open(R/'base_paso_bloque_b3_m15.json'))['nll_base'])
D = {(s['grupo'],1): (np.array(s['nll'])-n0, s['d_bytes']) for s in S}; D.update({(s['grupo'],-1): (np.array(s['nll'])-n0, s['bytes']) for s in I if s['tipo']=='bajada'})
print('sondas', len(D), '; costes no positivos al subir', [k for k,(d,b) in D.items() if k[1]==1 and b<=0])
def voraz(w):
    v = {k: (float(d[w].mean()), b) for k,(d,b) in D.items()}
    ups = sorted((d/b,d,b,k) for (k,p),(d,b) in v.items() if p==1 and b>0 and d<0); dws = sorted((d/-b,d,b,k) for (k,p),(d,b) in v.items() if p==-1); best = (0,{})
    for q in range(1,7):
        for baja in itertools.combinations(dws[:12],q):
            lib = -sum(x[2] for x in baja); s = sum(x[1] for x in baja); ch = {x[3]:-1 for x in baja}; g = 0
            for _,d,b,k in ups:
                if k not in ch and g+b <= lib: ch[k] = 1; g += b; s += d
            if s < best[0]: best = (s,ch)
    return best[1]
U = 1024   # los costes se redondean SIEMPRE en contra: nunca se pasa de los bytes
def exacto(w, minimo_t=None):
    v = {k: (float(d[w].mean()), b, float(d[w].std(ddof=1)/np.sqrt(len(w)))) for k,(d,b) in D.items()}; gs = sorted({k for k,_ in v})
    neg = sum(-(v[g,-1][1]//-U)*-1 for g in gs if (g,-1) in v); M = int(neg)+1; F = np.full(M+1, np.inf); F[0] = 0; T = []
    base = 0   # presupuesto liberado como estado: indice = unidades libres disponibles
    ops = [[(0,0.,0)]+[(p, v[g,p][0], v[g,p][1]) for p in (1,-1) if (g,p) in v and (minimo_t is None or p==-1 or v[g,p][0] < -minimo_t*v[g,p][2])] for g in gs]
    ops = [sorted(o, key=lambda t: t[0]) for o in ops]
    # primero todas las bajadas y luego las subidas romperia la eleccion multiple: se usa un desplazamiento
    F = np.full(M+1, np.inf); F[M] = 0      # M = coste acumulado minimo posible desplazado; coste c -> indice M+c, con c en [-M,0] al final
    F = np.concatenate([F, np.full(M, np.inf)])   # permite coste intermedio positivo
    for o in ops:
        N = np.full_like(F, np.inf); A = np.zeros(len(F), 'i1')
        for p,d,b in o:
            u = -(-b//U)     # techo: caro al subir, ahorro corto al bajar
            Z = np.full_like(F, np.inf)
            if u >= 0: Z[u:] = F[:len(F)-u] + d
            else: Z[:u] = F[-u:] + d
            m = Z < N; N[m] = Z[m]; A[m] = p
        F = N; T.append(A)
    j = int(np.argmin(F[:M+1])); ch = {}
    for g,o,A in zip(gs[::-1], ops[::-1], T[::-1]):
        p = int(A[j]); u = {q: -(-b//U) for q,_,b in o}[p]; j -= u
        if p: ch[g] = p
    assert j == M; return ch
suma = lambda ch,w: float(sum(D[k,p][0][w].mean() for k,p in ch.items())); coste = lambda ch: sum(D[k,p][1] for k,p in ch.items())
w = np.arange(24); a = voraz(w); b = exacto(w); print('voraz = publicado:', a == I[-1]['sencillo'], '| suma', round(suma(a,w),4), 'bytes', coste(a), 'cambios', len(a)); print('exacto        | suma', round(suma(b,w),4), 'bytes', coste(b), 'cambios', len(b)); assert coste(b) <= 0
m = [(c['suma'], c['real']) for c in I if c['tipo']=='conjunto']; x = np.array(m); print('12 conjuntos: error medio real-suma', round((x[:,1]-x[:,0]).mean(),4), 'max abs', round(abs(x[:,1]-x[:,0]).max(),4), 'correlacion', round(np.corrcoef(x.T)[0,1],3))
ex = np.log(I[-1]['ppl']['sencillo']/I[-1]['ppl']['partida']); print('sencillo: suma en eleccion', round(suma(a,w),4), '; real en examen', round(ex,4), '; queda', round(100*ex/suma(a,w)), '%')
r = np.random.default_rng(35); out = {k: [] for k in ('voraz dentro','voraz fuera','exacto dentro','exacto fuera','exacto t>1 fuera','exacto t>2 fuera')}
for _ in range(60):
    p = r.permutation(24); A, B = p[:12], p[12:]
    for f,n in ((voraz,'voraz'),(exacto,'exacto')): c = f(A); out[n+' dentro'].append(suma(c,A)); out[n+' fuera'].append(suma(c,B))
    for t in (1,2): out[f'exacto t>{t} fuera'].append(suma(exacto(A,t),B))
print('60 mitades al azar, media de la suma (nats):', {k: round(float(np.mean(v)),4) for k,v in out.items()})
dd = np.array(out['exacto fuera'])-np.array(out['voraz fuera']); print('exacto menos voraz fuera:', round(dd.mean(),4), 'mejor en', int((dd<0).sum()), 'de 60')
bl = [], []
for A,B in ((w[:12],w[12:]),(w[12:],w[:12])):
    for f,n in ((voraz,'voraz'),(exacto,'exacto')): c = f(A); print('mitad contigua', n, 'dentro', round(suma(c,A),4), 'fuera', round(suma(c,B),4))
