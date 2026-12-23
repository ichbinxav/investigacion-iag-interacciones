import sys, json, time, numpy as np
from collections import OrderedDict
from lotes import *
def ventanas(r, n, m, L):
    S = np.zeros((n, m), bool)
    for i, a in enumerate(r.integers(0, m-L+1, n)): S[i, a:a+L] = 1
    return S
def prefijos(r, n, prof, ram):
    nod = {}; F = []
    for _ in range(n):
        c = (); f = []
        for _ in range(int(r.integers(1, prof+1))): c += (int(r.integers(ram)),); f.append(nod.setdefault(c, len(nod)))
        F.append(f)
    k = sorted(nod); pos = {nod[c]: i for i, c in enumerate(k)}      # columnas en orden del arbol
    S = np.zeros((n, len(k)), bool)
    for i, f in enumerate(F): S[i, [pos[x] for x in f]] = 1
    return S
def azar(r, n, m, p):
    S = r.random((n, m)) < p; S[np.arange(n), r.integers(0, m, n)] = 1; return S
def temas(r, n, m, k, L):
    T = [r.choice(m, L*2, replace=False) for _ in range(k)]; S = np.zeros((n, m), bool)
    for i in range(n): S[i, r.choice(T[r.integers(k)], L, replace=False)] = 1; S[i, r.integers(0, m, 3)] = 1
    return S
def lru(S, w, orden, M):
    q = OrderedDict(); t = c = 0.
    for i in orden:
        for b in np.flatnonzero(S[i]):
            if b in q: q.move_to_end(b); continue
            c += w[b]; q[b] = 1; t += w[b]
            while t > M and len(q) > 1: x, _ = q.popitem(last=False); t -= w[x]
    return c
E1 = 1e-9
def teoremas():
    viol = dict(a=0, b=0, c1=0, c2=0, d=0, e=0); peor = {}; N = 0; r = np.random.default_rng(7); hueco = []; opt_no_contiguo = 0; cont = 0
    for it in range(25):
        for fam in ('azar', 'azar_denso', 'aristas', 'ventanas', 'prefijos'):
            n = 8
            S = {'azar': lambda: azar(r, n, 10, .25), 'azar_denso': lambda: azar(r, n, 8, .55), 'ventanas': lambda: ventanas(r, n, 14, 4), 'prefijos': lambda: prefijos(r, n, 4, 2),
                 'aristas': lambda: np.array([[k in e for k in range(6)] for e in [r.choice(6, 2, replace=False) for _ in range(n)]])}[fam]()
            w = r.integers(1, 6, S.shape[1]).astype(float) if it % 2 else np.ones(S.shape[1])
            W = coste(S, w, [[i] for i in range(n)])
            for B in (2, 3, 4):
                N += 1; o = exacto(S, w, B); h = -(-B//2); a = cota_bloque(S, w, B); b = cota_consulta(S, w, B)
                e = coste(S, w, empareja(S, w, B)); c = coste(S, w, corta(S, w, B, orden_natural(S))); p = planifica(S, w, B)[1]
                viol['a'] += a > o+E1; viol['b'] += b > o+E1; viol['c1'] += e > h*o+E1; viol['c2'] += (W-e)*(2*h-1) < W-o-E1
                if fam in ('ventanas', 'prefijos'): viol['d'] += c > (2-1/B)*a+E1; cont += 1; opt_no_contiguo += c > o+E1
                if B == 2: viol['e'] += abs(e-o) > E1
                k = f'B{B}'; q = peor.setdefault(k, dict(emparejar=1, plan=1)); q['emparejar'] = max(q['emparejar'], e/o); q['plan'] = max(q['plan'], p/o)
                hueco.append((fam, B, max(a, b)/o, b > a))
    res = dict(casos=N, violaciones={k: int(v) for k, v in viol.items()}, peor_razon=peor, contiguas=cont, contiguas_en_que_cortar_no_es_optimo=int(opt_no_contiguo),
      cota_sobre_optimo={f'{f}|B{B}': [round(float(np.mean([x[2] for x in hueco if x[:2] == (f, B)])), 3), round(float(np.min([x[2] for x in hueco if x[:2] == (f, B)])), 3)] for f in ('azar','azar_denso','aristas','ventanas','prefijos') for B in (2,3,4)},
      veces_gana_cota_consulta=int(sum(x[3] for x in hueco)))
    json.dump(res, open('teoremas.json', 'w'), indent=1); print(json.dumps(res, indent=1), flush=True)
def utilidad(sem, sal):
    F = {'ventanas': lambda r: ventanas(r, 120, 400, 40), 'prefijos': lambda r: prefijos(r, 120, 8, 3), 'temas': lambda r: temas(r, 120, 400, 12, 20), 'azar': lambda r: azar(r, 120, 400, .05)}
    out = open(sal, 'w')
    for f in F:
        for B in (4, 8):
            for s in sem:
                r = np.random.default_rng(s); S = F[f](r); w = np.ones(S.shape[1]); n = len(S)
                W = float(S.sum()); t = time.perf_counter(); l, c, lb = planifica(S, w, B); t = time.perf_counter()-t
                t2 = time.perf_counter(); v = coste(S, w, voraz(S, w, B)); t2 = time.perf_counter()-t2
                t3 = time.perf_counter(); oc = coste(S, w, corta(S, w, B, orden_natural(S))); t3 = time.perf_counter()-t3
                M = c/len(l); ll = coste(S, w, [list(range(i, min(i+B, n))) for i in range(0, n, B)])
                d = dict(familia=f, B=B, semilla=int(s), sueltas=W, distintos=float(S.any(0).sum()), cota=lb, plan=c, voraz=v, ordenar_cortar=oc, llegada=ll,
                         lru_llegada=lru(S, w, range(n), M), lru_nuestro_orden=lru(S, w, [i for x in l for i in x], M), lru_ordenado=lru(S, w, orden_natural(S), M), memoria_lru=M, ms_plan=t*1e3, ms_voraz=t2*1e3, ms_cortar=t3*1e3)
                out.write(json.dumps(d)+'\n'); out.flush()
    out.close(); R = [json.loads(x) for x in open(sal)]
    for f in F:
        for B in (4, 8):
            Q = [x for x in R if x['familia'] == f and x['B'] == B]; m = lambda k: np.mean([x[k] for x in Q])
            pr = np.array([x['plan']/min(x['voraz'], x['ordenar_cortar']) for x in Q])
            print(f, B, 'fraccion leida: plan %.3f voraz %.3f cortar %.3f llegada %.3f lruLleg %.3f lruNuestro %.3f lruOrdenado %.3f distintos %.3f cota %.3f | plan/mejor rival %.3f (min %.3f max %.3f, pierde %d) | plan/cota %.3f | ms %.0f %.0f %.0f' % (*[m(k)/m('sueltas') for k in ('plan','voraz','ordenar_cortar','llegada','lru_llegada','lru_nuestro_orden','lru_ordenado','distintos','cota')], pr.mean(), pr.min(), pr.max(), (pr > 1+1e-9).sum(), m('plan')/m('cota'), m('ms_plan'), m('ms_voraz'), m('ms_cortar')), flush=True)
def casos():
    # producto matricial frente a enteros
    r = np.random.default_rng(1); m = 0
    for _ in range(50):
        S = azar(r, 120, 400, .1); w = r.integers(1, 9, 400); X = S.astype(float)
        m = max(m, np.abs((X*w) @ X.T - (S*w).astype(int) @ S.T.astype(int)).max())
    print('error maximo de matmul', m)
    # ramas de 3, 3 y 2 consultas bajo una raiz comun, B = 4
    S = np.zeros((8, 4), bool); S[:, 0] = 1; S[:3, 1] = 1; S[3:6, 2] = 1; S[6:, 3] = 1; w = np.ones(4)
    print('ramas 3-3-2: cota', cota_bloque(S, w, 4), 'optimo', exacto(S, w, 4))
    # una consulta larga y n cortas, B = 2: lotes frente a consultas que entran y salen
    for n in (3, 5, 7):
        S = np.vstack([np.ones(n, bool), np.eye(n, dtype=bool)]); print('estrella', n, 'lotes', exacto(S, np.ones(n), 2), 'con entrada y salida', n)
    # todos los pares comparten un bloque propio: cota de ahorro ajustada
    for B in (4, 6):
        P = [(i, j) for i in range(B) for j in range(i)]; S = np.array([[k in p for p in P] for k in range(B)]); w = np.ones(len(P)); W = S.sum()
        print('pares propios', B, 'ahorro emparejar', W-coste(S, w, empareja(S, w, B)), 'optimo', W-exacto(S, w, B))
if __name__ == '__main__':
    {'c': casos, 't': teoremas, 'd': lambda: utilidad(range(3), 'desarrollo.jsonl'), 'x': lambda: utilidad(range(100, 110), 'examen.jsonl')}[sys.argv[1]]()
