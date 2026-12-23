"""Problema 07. Polinomios en x,y con hojas {x,y,1} y {+,-,*}: anadir piezas a la gramatica frente a cobrar peaje. Coste = candidatos evaluados."""
import numpy as np, sys, json
M = np.uint64; R0 = np.random.default_rng(7)
PT = R0.integers(1, 2**63, (3, 2)).astype(M) | M(1); K = R0.integers(1, 2**63, 3).astype(M) | M(1)
clave = lambda v: (v[0] * K[0]) ^ ((v[1] * K[1]) >> M(1)) + v[2] * K[2]
X, Y, U = PT[:, 0], PT[:, 1], np.ones(3, M)
def enumera(hojas, nmax):
    """por tamanos, combinando solo representantes (equivalencia observacional). hojas = [(valor, usa_pieza)].
    Devuelve por conducta: clave, usa pieza, tamano, puesto contando todo lo evaluado, valores"""
    vis = np.zeros(0, M); niv = []; t = 0; sal = []
    for n in range(nmax + 1):
        if n == 0: V = np.array([h[0] for h in hojas]).T; P = np.array([h[1] for h in hojas])
        else:
            VV, PP = [], []
            for i in range(n):
                (a, p), (b, q) = niv[i], niv[n - 1 - i]
                for op in range(3):
                    A, B = a[:, :, None], b[:, None, :]; VV.append((A + B if op == 0 else A - B if op == 1 else A * B).reshape(3, -1)); PP.append((p[:, None] | q[None, :]).ravel())
            V = np.concatenate(VV, 1); P = np.concatenate(PP)
        c = clave(V); _, ix = np.unique(c, return_index=True); ix.sort(); ix = ix[~np.isin(c[ix], vis)]
        niv.append((V[:, ix], P[ix])); vis = np.concatenate([vis, c[ix]]); sal.append((c[ix], P[ix], np.full(len(ix), n), t + 1 + ix)); t += len(c)
    return [np.concatenate(q) for q in zip(*sal)] + [t, niv]
def peaje(t_viejos, nb, eps):
    "teorema 2: cada viejo justo en su plazo t+floor(eps t); los nuevos en los huecos"
    if len(t_viejos) == t_viejos[-1]: t_viejos = np.arange(1, len(t_viejos) + 1 + int(nb / max(eps, 1e-9) if eps else 0) + 9)   # lista sin huecos: el lenguaje viejo no se acaba
    d = t_viejos + np.floor(eps * t_viejos + 1e-9).astype(int); oc = np.zeros(int(d[-1]) + 1, bool); oc[d] = True; h = np.flatnonzero(~oc)[1:]
    assert len(h) >= nb, 'faltan huecos: subir nv'
    return d, h[:nb]
def une(ca, ta, cb, tb):
    "primer momento en que sale cada conducta"
    c = np.concatenate([ca, cb]); t = np.concatenate([ta, tb]); o = np.lexsort((t, c)); c, t = c[o], t[o]; k = np.r_[True, c[1:] != c[:-1]]; return c[k], t[k]
def mira(tab, c): return tab[1][np.searchsorted(tab[0], c)]
def rivales(piezas, nv, nn):
    base = [(X, False), (Y, False), (U, False)]
    ca, _, na, ta, totA, _ = enumera(base, nv); cb, pb, nb_, tb, totB, _ = enumera(base + [(p, True) for p in piezas], nn)
    ra = np.arange(1, len(ca) + 1); rb = np.arange(1, len(cb) + 1); q = pb.astype(bool); B = cb[q]; o = np.argsort(cb)
    S = {}
    # referencia 'oe': se paga cada candidato generado. referencia 'cache': solo se pagan conductas distintas
    S['oe: sin pieza'] = une(ca, ta, B[:0], ta[:0]); S['oe: pieza en la gramatica'] = (cb[o], tb[o])
    S['cache: sin pieza'] = une(ca, ra, B[:0], ra[:0]); S['cache: pieza en la gramatica'] = (cb[o], rb[o])
    if nv > 4: d, h = peaje(ta, len(B), 0.); S['peaje 0 en huecos (ref oe)'] = une(ca, d, B, h)
    for e in (.1, .25, 1.): d, h = peaje(ra, len(B), e); S['peaje %g (ref cache)' % e] = une(ca, d[:len(ca)], B, h)
    return ca, na, ta, totA, cb, q, nb_, totB, S
def sus(c, cand): return c[np.isin(c, cand)]
if __name__ == '__main__':
    nv = 5; nn = 4; T5, T2 = 5000, 2000     # el viejo se enumera un tamano mas alla para que no se acabe; se juzga hasta tamano 4
    sq = lambda v: v * v
    juegos = {'x2+y2': [sq(X) + sq(Y)], 'x2+1': [sq(X) + U]}
    niv = enumera([(X, 0), (Y, 0), (U, 0)], 3)[5]; r = np.random.default_rng(3)
    if len(sys.argv) > 1:       # vida: cada vez mas piezas, elegidas al azar entre las conductas de tamano 2 y 3. Referencia: cache
        Z = np.concatenate([niv[2][0], niv[3][0]], 1); print('piezas | viejas tam 3 no ayudadas: gramatica mediana, peor | peaje 0.1 mediana, peor | parte ayudada: % , gramatica, peaje (razon mediana) | nuevas tam<=1: gramatica, peaje 0.1 (evaluaciones medianas)')
        for m in (1, 2, 4, 8):
            G = []
            for s in range(5):
                piez = [Z[:, j] for j in r.choice(Z.shape[1], m, False)]; ca, na, ta, _, cb, q, nb_, _, S = rivales(piez, 4, 3); g, p = S['cache: pieza en la gramatica'], S['peaje 0.1 (ref cache)']; a = S['cache: sin pieza']
                v = ca[na == 3]; ay = np.isin(v, cb[q]); u, y = v[~ay], v[ay]; x = lambda T, c: mira(T, c) / mira(a, c); w = cb[q & (nb_ <= 1)]; w = w[~np.isin(w, ca)]; md = lambda z: np.median(z) if len(z) else np.nan
                G.append([md(x(g, u)), x(g, u).max(), md(x(p, u)), x(p, u).max(), 100 * ay.mean(), md(x(g, y)), md(x(p, y)), md(mira(g, w)) if len(w) else np.nan, md(mira(p, w)) if len(w) else np.nan])
            print(m, *np.round(np.nanmean(G, 0), 2), flush=True)
        sys.exit()
    for nom, piez in juegos.items():
        ca, na, ta, totA, cb, q, nb_, totB, S = rivales(piez, nv, nn); print(f'\nPIEZA {nom}: base {totA} candidatos, {len(ca)} conductas; con pieza {totB} candidatos, {len(cb)} conductas; huecos {1 - len(ca) / totA:.3f}')
        ayuda = np.isin(ca, cb[q]); v0 = ca[(na == nn) & ~ayuda]; v1 = ca[(na >= 3) & (na <= nn) & ayuda]; nu = cb[q & (nb_ <= 2)]; nu = nu[~np.isin(nu, ca)]; nu3 = cb[q & (nb_ == 3)]; nu3 = nu3[~np.isin(nu3, ca)]
        print('familias: no ayudadas', len(v0), '| ayudadas', len(v1), '| nuevas tam<=2', len(nu), '| nuevas tam 3', len(nu3))
        print('metodo | mediana evaluaciones no ayudadas | peor razon frente a su referencia (todas las viejas) | mediana ayudadas | nuevas<=2 | nuevas 3 | % viejas resueltas con presupuesto | % nuevas')
        for k, T in S.items():
            ref = S['oe: sin pieza' if 'oe' in k else 'cache: sin pieza']; md = lambda c: int(np.median(mira(T, c))) if len(c) and np.isin(c, T[0]).all() else '-'
            vj = ca[na <= nn]; z = mira(T, vj) / mira(ref, vj); pr = T5 if 'oe' in k else T2; nn_ = np.r_[nu, nu3]; f = lambda c: round(100 * float(np.mean(mira(T, c) <= pr)), 1) if np.isin(c, T[0]).all() else 0
            print(k, '|', md(v0), '|', round(float(z.max()), 3), '|', md(v1), '|', md(nu), '|', md(nu3), '|', f(vj), '|', f(nn_))
