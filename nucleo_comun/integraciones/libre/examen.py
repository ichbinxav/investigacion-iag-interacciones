"""Uso: python examen.py explora SEMILLA... | python examen.py examen SEMILLA... (una línea JSON por reparto) | python examen.py resume"""
import sys, os, json, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, '..', '..')]; sys.dont_write_bytecode = True
import nucleo as N, ad_digitos as A
from sklearn.datasets import load_digits
RIESGO = .05; X, y = load_digits(return_X_y=True); perm = np.random.default_rng(12345).permutation(len(X)); FONDO, RESERVA = perm[:1200], perm[1200:]

def camino(ad, casos, orden):
    """Recorre cada caso hasta el final con orden fijo (lista) o guiado ('par' o 'todos'): coste, fallo, confianza, estabilidad y -ganancia en cada paso."""
    out = np.zeros((5, len(casos), A.Z + 1))
    for i, c in enumerate(casos):
        m = 0; g = 0
        for t in range(A.Z + 1):
            r, x, o = ad.mira(m); out[:, i, t] = g, r[c] != ad.ref[c], x[c][1], x[c][0], -x[c][4]
            if t < A.Z: z = orden[t] if isinstance(orden, list) else int(o[orden][c]); m |= 1 << z; g += A.COSTE[z]
    return out

def para(cam, v, u):
    """Coste y fallo parando en el primer paso con señal v >= u, o al final."""
    k = v >= u; k[:, -1] = True; t = k.argmax(1); i = np.arange(len(t)); return cam[0][i, t], cam[1][i, t]

def ajusta(cam, v):
    mejor = np.inf, cam[0][:, -1].mean()
    for u in np.unique(np.quantile(v, np.linspace(0, 1, 60)))[::-1]:
        g, f = para(cam, v, u)
        if N.cota(int(f.sum()), len(f), .05) > RIESGO: break
        if g.mean() < mejor[1]: mejor = u, g.mean()
    return mejor[0]

def reparto(sem, modo):
    t0 = time.time(); base = np.arange(len(X)) if modo == 'examen' else FONDO; p = np.random.default_rng(sem).permutation(base)
    a, b = (500, 1400) if modo == 'examen' else (400, 950); mod, pol, ex = p[:a], p[a:b], p[b:]
    mo = A.Modelo(X[mod], y[mod]); ref = lambda i: mo.puntua(X[i], A.TODO).argmax(1) // mo.k
    ad = A.Digitos(mo, X, A.orden_fijo(mo, X[mod], ref(mod))); t1 = time.time()
    det = []; po = N.aprende(ad, pol.tolist(), RIESGO, semilla=sem, detalle=det); t2 = time.time()
    G, F, _ = N.mide(ad, po, [N.Nodo(ad, ad.inicio(int(c)), 0, 0.) for c in ex]); res = dict(nucleo=(G, F))
    of = A.orden_fijo(mo, X[pol], ref(pol)); pasos = np.tile(np.arange(A.Z + 1.), (len(X), 1))
    Fp, Fe, Gp, Ge = camino(ad, pol, of), camino(ad, ex, of), camino(ad, pol, 'par'), camino(ad, ex, 'par'); Tp, Te = camino(ad, pol, 'todos'), camino(ad, ex, 'todos')
    for n, cp, ce, sp, se in (('R1_fijo_confianza', Fp, Fe, Fp[2], Fe[2]), ('R2_guiado_confianza', Gp, Ge, Gp[2], Ge[2]), ('R3_fijo_longitud', Fp, Fe, pasos[:len(pol)], pasos[:len(ex)]), ('R4_guiado_estabilidad', Gp, Ge, Gp[3], Ge[3]),
                               ('R5_todos_confianza', Tp, Te, Tp[2], Te[2]), ('R6_todos_estabilidad', Tp, Te, Tp[3], Te[3]),
                               ('R7_par_ganancia', Gp, Ge, Gp[4], Ge[4]), ('R8_todos_ganancia', Tp, Te, Tp[4], Te[4])):
        res[n] = para(ce, se, ajusta(cp, sp))
    rs = np.isin(ex, RESERVA); d = dict(semilla=sem, politica={k: po.d.get(k) for k in ('tipo', 'rasgo', 'signo', 'umbral', 'accion')}, acierto_referencia=float((ad.ref[ex] == y[ex]).mean()),
        n_examen=len(ex), n_reserva=int(rs.sum()), coste={k: float(g.mean()) for k, (g, f) in res.items()}, fallos={k: float(f.mean()) for k, (g, f) in res.items()},
        coste_reserva={k: float(g[rs].mean()) for k, (g, f) in res.items()} if rs.any() else None, segundos=[round(t1 - t0, 1), round(t2 - t1, 1), round(time.time() - t2, 1)])
    fam = {}
    for z in det:
        if z[-1] <= RIESGO: k = z[0] if z[0] == 'tabla' else f'regla r{z[1]} s{z[2]}'; fam[k] = min(fam.get(k, 99), round(z[5], 2))
    d['familias'] = fam; return d

if __name__ == '__main__' and sys.argv[1] in ('explora', 'examen'):
    for s in map(int, sys.argv[2:]):
        d = reparto(s, sys.argv[1]); print(json.dumps(d), flush=True)
        with open(os.path.join(AQUI, sys.argv[1] + '.jsonl'), 'a') as h: h.write(json.dumps(d) + '\n')

if __name__ == '__main__' and sys.argv[1] == 'resume':
    from scipy.stats import t as T
    L = {d['semilla']: d for d in map(json.loads, open(os.path.join(AQUI, 'examen.jsonl')))}; L = [L[s] for s in range(20)]; J = len(L); noms = list(L[0]['coste'])
    C = {k: np.array([d['coste'][k] for d in L]) for k in noms}; F = {k: np.array([d['fallos'][k] for d in L]) for k in noms}; Rv = {k: np.array([d['coste_reserva'][k] for d in L]) for k in noms}
    def contra(rivales, C):
        r = min(rivales, key=lambda k: C[k].mean()); d = C['nucleo'] - C[r]; m = d.mean(); e = T.ppf(.975, J - 1) * np.sqrt(d.var(ddof=1) * (1 / J + 397 / 1400)); s = T.ppf(.975, J - 1) * d.std(ddof=1) / J ** .5
        pc = m / C[r].mean() * 100; return dict(rival=r, coste_rival=C[r].mean(), diferencia=m, diferencia_pct=pc, ic95_corregido=[m - e, m + e], ic95_ingenuo=[m - s, m + s], repartos_en_que_el_nucleo_es_mas_barato=int((d < 0).sum()), veredicto='gana' if m + e < 0 else 'empata' if pc <= 3 else 'pierde')
    R = dict(repartos=J, coste_referencia=64, riesgo=RIESGO, acierto_real_referencia=np.mean([d['acierto_referencia'] for d in L]),
        coste={k: dict(media=C[k].mean(), desv=C[k].std(ddof=1), minimo=C[k].min(), maximo=C[k].max()) for k in noms},
        fallos={k: dict(media=F[k].mean(), maximo=F[k].max(), repartos_sobre_5pc=int((F[k] > RIESGO).sum())) for k in noms},
        principal_R1_R4=contra(noms[1:5], C), control_R1_R8=contra(noms[1:], C), solo_reserva=dict(coste={k: Rv[k].mean() for k in noms}, principal_R1_R4=contra(noms[1:5], Rv), control_R1_R8=contra(noms[1:], Rv)),
        politicas_elegidas=[d['politica'] for d in L], familias=[d['familias'] for d in L])
    json.dump(R, open(os.path.join(AQUI, 'RESULTADO.json'), 'w'), indent=1, ensure_ascii=False, default=float); print(json.dumps({k: v for k, v in R.items() if k != 'familias'}, indent=1, ensure_ascii=False, default=float))
