"""contexto.py R0|R1|R2  -> curvas_<R>.npz. Solo desarrollo."""
import sys, os, re, time, math, collections, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); NC = os.path.dirname(os.path.dirname(AQ)); sys.dont_write_bytecode = True; sys.path.insert(0, NC); os.chdir(NC)
import banco as B, nucleo as N
from sklearn.ensemble import HistGradientBoostingClassifier as HC
pal = lambda s: re.findall(r'\w+', s.lower()); limpia = lambda t: re.sub(r'\(.*?\)', '', t).strip()
COMP = {'both', 'or', 'same', 'older', 'younger', 'first', 'earlier', 'later'}; VACIAS = set('the of a an in is was which who what where when did do does are were and to for on by from that has with whose how at as his her it its'.split())
raiz = lambda w: w[:5]
def df_de(ad, X):
    c = collections.Counter(w for i in X for d, t in zip(ad.R[i]['d'], ad.R[i]['t']) for w in set(pal(t + ' ' + d))); n = sum(len(ad.R[i]['d']) for i in X)
    return lambda w: math.log(1 + (n - c[w] + .5) / (c[w] + .5))
def pre(ad, i, idf):
    """P[k,j,:]: lo que el TEXTO de k dice del título j. Solo se usa la fila k si k ya está leído (salvo en R2)."""
    r = ad.R[i]; n = len(r['t']); T = [pal(limpia(t)) for t in r['t']]; q = pal(r['q']); qs = set(q); D = [pal(t + ' ' + d) for t, d in zip(r['t'], r['d'])]; W = [set(d) for d in D]
    w = lambda S: sum(map(idf, S)); cub = lambda j, S: w([x for x in set(T[j]) if x in S]) / (w(set(T[j])) or 1); tq = w(qs) or 1; sq = ' ' + ' '.join(q) + ' '; fr = [' ' + ' '.join(t) + ' ' for t in T]
    enq = np.array([cub(j, qs) for j in range(n)]); exq = np.array([float(bool(T[j]) and fr[j] in sq) for j in range(n)]); titq = np.array([w([x for x in set(T[j]) if x in qs]) / tq for j in range(n)])
    par = np.array([float(any(raiz(x) in {raiz(y) for y in qs - VACIAS} for m in re.findall(r'\((.*?)\)', r['t'][j]) for x in pal(m))) for j in range(n)])
    tits = {x for j in range(n) if exq[j] for x in T[j]}; rel = {raiz(x) for x in qs - VACIAS - tits}
    P = np.zeros((n, n, 4))                       # cobertura, título exacto, posición, palabras de la pregunta cerca
    for k in range(n):
        s = ' ' + ' '.join(D[k]) + ' '
        for j in range(n):
            if j == k: continue
            P[k, j, 0] = cub(j, W[k]); p = s.find(fr[j]) if T[j] else -1
            if p >= 0:
                a = s[:p].count(' '); P[k, j, 1] = 1; P[k, j, 2] = 1 - a / (len(D[k]) + 1); v = {raiz(x) for x in D[k][max(0, a - 8):a] + D[k][a + len(T[j]):a + len(T[j]) + 5]}; P[k, j, 3] = len(v & rel) / (len(rel) or 1)
    cq = np.array([w([x for x in qs if x in W[k]]) / tq for k in range(n)]); cs = np.array([[x in W[k] for x in q] for k in range(n)]); iw = np.array([idf(x) for x in q])
    _, b, tok, h, *_ = ad.pre(i); b = np.array(b); e = ad.inicio(i)
    while ad.acciones(e): e = ad.aplica(e, 'enlace')
    pr = np.zeros(n); pr[r['prior']] = 1
    return dict(n=n, enq=enq, exq=exq, titq=titq, par=par, P=P, cs=cs, iw=iw, tok=np.array(tok, float), y=np.array([j in h for j in range(n)], float), b=b / (b.max() + 1e-9), rb=np.argsort(np.argsort(-b)), enl=list(e[1]), pr=pr, comp=float(bool(qs & COMP)), nq=len(q), nx=exq.sum(), bo=float('both' in qs), ncap=len(re.findall(r'\b[A-Z]\w+', r['q'])))
def fila(c, R, reg):
    """rasgos por documento libre en el estado R (tupla de leídos)"""
    L = [j for j in range(c['n']) if j not in R]; n = len(L); m = c['P'][list(R)] if R else np.zeros((1, c['n'], 4)); ult = m[-1][L]; mx = m.max(0)[L]; vis = c['cs'][list(R)].any(0) if R else np.zeros(c['nq'], bool)
    en = np.maximum(c['enq'][L], mx[:, 0]); des = np.maximum(c['exq'][L], mx[:, 1]); qv = (c['iw'] * vis).sum() / c['iw'].sum()
    X = [c['enq'][L], c['exq'][L], c['titq'][L], c['par'][L], *mx.T, ult[:, 0], ult[:, 1], m[:, :, 1].sum(0)[L], c['tok'][L], en - np.sort(en)[-2 if n > 1 else -1], np.argsort(np.argsort(-en)), *(np.full(n, v) for v in (len(R), c['comp'], c['bo'], c['nx'], c['ncap'], c['nq'], qv, des.sum(), sum(c['exq'][k] for k in R)))]
    if reg != 'R0': X += [c['b'][L], c['rb'][L], np.full(n, c['b'][L].max()), np.full(n, sum(c['b'][k] for k in R))]
    if reg == 'R2': A = c['P'].max(0)[L]; Z = c['P'][L].max(1); X += [c['pr'][L], np.full(n, c['pr'].sum()), np.full(n, c['pr'][L].sum()), *A.T, *Z.T]
    return L, np.column_stack(X)
def resumen(c, R, L, X, p):
    o = np.argsort(-p); s = np.r_[p[o], 0, 0, 0]; f = X[o[0]]
    return np.r_[s[:3], p.sum(), 1 - np.prod(1 - p), c['tok'][L][o[0]], c['tok'][L].sum(), f]
mod = lambda: HC(max_iter=100, learning_rate=.08, max_leaf_nodes=8, min_samples_leaf=20, l2_regularization=5, early_stopping=False, random_state=0)
def estados(c, rng):                               # orden enlace y orden al azar guiado: cubre estados buenos y malos
    e = c['enl']; a = sorted(range(c['n']), key=lambda j: -(c['enq'][j] + 1.5 * c['y'][j] * (rng.random() < .7) + rng.random() * .7)); return {tuple(e[:k]) for k in range(min(7, c['n']))} | {tuple(a[:k]) for k in range(1, min(6, c['n']))}
def docs(C, I, reg, rng):
    X, y = [], []
    for i in I:
        for R in estados(C[i], rng): L, x = fila(C[i], R, reg); X.append(x); y.append(C[i]['y'][L])
    return mod().fit(np.vstack(X), np.concatenate(y))
def recorre(C, I, m, reg, orden):
    """trayectorias completas en lote: orden, resumen del estado y si falta evidencia"""
    R = {i: () for i in I}; S = {i: [] for i in I}
    for t in range(10):
        A = [i for i in I if len(R[i]) < C[i]['n']]
        if not A: break
        F = [fila(C[i], R[i], reg) for i in A]; p = m.predict_proba(np.vstack([x for _, x in F]))[:, 1]; k = 0
        for i, (L, x) in zip(A, F):
            q = p[k:k + len(L)]; k += len(L); S[i].append(resumen(C[i], R[i], L, x, q)); j = L[int(np.argmax(q / (C[i]['tok'][L] + 20)))] if orden == 'aprendido' else next(j for j in C[i]['enl'] if j not in R[i]); R[i] += (j,)
    return R, S
falta = lambda c, R: np.array([float(c['y'][[j for j in range(c['n']) if j not in R[:t]]].sum() > 0) for t in range(len(R))])
if __name__ == '__main__':
    reg, g = sys.argv[1], int(sys.argv[2]); c0 = time.process_time(); ad = B.app('documentos'); D, _ = B.reparto('documentos', ad); D = np.random.default_rng(4242).permutation(D).tolist(); K = 4
    T = D[g::K]; t_ = set(T); E = [i for i in D if i not in t_]; idf = df_de(ad, E); C = {i: pre(ad, i, idf) for i in D}; rng = np.random.default_rng(g); m = docs(C, E, reg, rng); h = [E[::2], E[1::2]]; mi = [docs(C, h[1], reg, rng), docs(C, h[0], reg, rng)]; sal = {}
    for orden in ('enlace', 'aprendido'):
        X, y = [], []
        for a, mm in zip(h, mi):
            R, S = recorre(C, a, mm, reg, orden)
            for i in a: X += S[i]; y.append(falta(C[i], R[i]))
        q = mod().fit(np.array(X), np.concatenate(y)); R, S = recorre(C, T, m, reg, orden); G, F, Q = np.zeros((3, len(T), 11))
        for r, i in enumerate(T):
            n = len(R[i]); g_ = np.r_[0, np.cumsum(C[i]['tok'][list(R[i])])]; G[r] = np.r_[g_, [g_[-1]] * (10 - n)]; F[r, :n] = falta(C[i], R[i]); Q[r, :n] = q.predict_proba(np.array(S[i]))[:, 1]
        sal |= {f'{orden}_G': G, f'{orden}_F': F, f'{orden}_Q': Q}
    np.savez_compressed(f'{AQ}/curvas_{reg}_{g}.npz', D=np.array(T), evid=np.array([C[i]['tok'] @ C[i]['y'] for i in T]), **sal); print(reg, g, 'cpu', round(time.process_time() - c0, 1), flush=True)
