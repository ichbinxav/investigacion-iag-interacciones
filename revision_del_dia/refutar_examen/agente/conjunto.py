"""AGENTE CONJUNTO. Cinco piezas, cada una con su interruptor:
 memoria   leyes y explicaciones aceptadas en mundos anteriores de la vida suben su previo (la memoria propone, los datos aceptan)
 comprueba reparte la confianza entre explicacion y reserva segun aciertos en episodios apartados
 inventa   si el catalogo no basta, propone funciones, puertas, pasado y variables ocultas (hipotesis.py)
 elige     explora donde sus explicaciones discrepan
 reserva   tablas y bosque, con y sin pasado, para lo que no sabe explicar
El planificador, el catalogo y la contabilidad son los mismos que usan los rivales (piezas/base.py)."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rivales')]
import warnings; warnings.filterwarnings('ignore', message='.*encountered in matmul')      # avisos falsos de Accelerate; se comprueba que todo es finito
from hipotesis import *
from clasicos import tablas, rasgos, bosque as _bosque
COL = [0, 1, 2, 3, 4, 5, 7]                                   # columnas del registro de los rivales: la previa esta en otra posicion
def bosque(F, *a, **k): return _bosque(F[:, COL], *a, rico=True, **k)
def rasgos(*a, _r=rasgos): return _r(*a, rico=True)
RHO = .03
class Objetivo:
    "todo lo que se cree de una pareja (accion, variable)"
    def __init__(s): s.bien = False; s.C = s.X = None; s.hips = []; s.r = -99.; s.pi = 0.; s.peso = None; s.res = {}; s.nf = 0
class Conjunto:
    def __init__(self, semilla=0, memoria=True, comprueba=True, inventa=True, elige=True, reserva=True, umbral=3., largo=14, usa=True, **o):
        self.r = np.random.default_rng([3, semilla]); self.sem = semilla
        self.op = dict(memoria=memoria, comprueba=comprueba, inventa=inventa, elige=elige, reserva=reserva); self.umbral, self.largo, self.usa = umbral, largo, usa
        self.mcat = np.zeros(NL); self.maj = {f: np.zeros(len(p)) for f, p in PREVIO.items()}; self.mctx = {}
    # ---------- memoria
    def nuevo_mundo(self, info):
        self.D = Hist(); self.O = {}; self.we = np.ones(len(EPS)) / len(EPS); self.plan = None; self.gas = 0.; self.visto = 0; self.visto_uso = 0                      # gas: coste estimado en segundos, contado por operaciones (repetible)
        n = self.mcat.sum(); al = 8.; self.lp = np.log((self.mcat + al / NL) / (n + al)); n = sum(x.sum() for x in self.maj.values()); self.pr = {}
        for f, p in PREVIO.items(): self.pr[f] = np.logaddexp(p + math.log(.6), np.log(.4 * self.maj[f] / n + 1e-300)) if n else p
    def fin_mundo(self):
        if not self.op['memoria']: return
        for t, o in self.O.items():
            if o.C is None or o.C.n < 8: continue
            if o.r < -1:
                w = np.exp(o.C.L - o.C.ev[:, None]); w = (self.we[:, None] * w).sum(0); l = int(w.argmax())
                if w[l] > .7: self.mcat[l] += 1
            elif o.r > 2 and o.X is not None:
                T = {f: np.exp(p - o.X.tot) for f, p in o.X.pt.items()}; f = max(T, key=lambda q: T[q].max()); q = int(T[f].argmax())
                if T[f][q] > .3 and f not in ('tabla', 'tctx', 'tcx', 'arbol', 'comp'): self.maj[f][q] += 1
                h = o.hips[0] if o.hips else None
                if h is not None and h.fam in ('puerta', 'oculta') and h.w > .5:                    # las leyes de dentro tambien pueden repetirse
                    for l in self._leyes(o, h): self.mcat[l] += .5
    def _leyes(self, o, h):
        e = int(self.we.argmax())
        if h.fam == 'puerta': return [int((o.X.lp + k[:, h.item] * D4[e]).argmax()) for k in (o.X.K1, o.X.K0)]
        i, j = o.X._par(o.X.par[h.item, e]); return [int(o.X.cor[i]), int(o.X.cor[j])]
    # ---------- creer
    def ajusta(self, final=True, folds=True):
        T = self.D.todo(); O = {}
        for a in range(A):
            F = T[T[:, 3] == a]
            for i in tocadas(F):
                o = O[a, i] = self.O.get((a, i)) or Objetivo()
                if not final and self._vale(o, F, i): continue                                         # lo nuevo cuadra con lo que ya se cree: no se recalcula
                o.F = F; o.sucio = len(F) != o.nf; o.nf = len(F)
                if o.sucio or o.C is None: o.C = Catalogo(F, i, self.lp); o.X = o.X if not o.sucio else None
        self.O = O; R, we = sospecha({t: o.C for t, o in O.items()}, RHO)
        if self.op['inventa'] and O:                                                                   # todas las parejas al final; en marcha, solo las que no estan claras
            va = [t for t in O if len(O[t].F) >= 6 and (final or R[t] > -3)]; V = {}; n_ = lambda: {t: o.C for t, o in O.items()}
            for t in va:
                o = O[t]
                if o.X is None: V[t[0]] = V.get(t[0]) or ctxval(o.F); o.X = Ajenas(o.F, t[1], self.lp, self.op['reserva'], V[t[0]]); self.gas += .04
            con = [t for t in O if O[t].X is not None]; self.gas += .03 * len(con); ex = {t: O[t].X.puntua(we, self.pr) for t in con}; R, we = sospecha(n_(), RHO, ex)
            for t in sorted(con, key=lambda q: -R[q]):                                                 # a fondo solo si sigue la sospecha y nada barato lo explica
                o = O[t]
                if R[t] > (-2 if final else 0) and not o.X.fondo and self.gas < (5 if final else 2.5 if self.visto_uso == 0 else 8):
                    o.X.puntua(we, self.pr)
                    if not o.X.bien(we): o.X.profundiza(TOPA if final else 4); self.gas += .12
                ex[t] = o.X.puntua(we, self.pr)
            R, we = sospecha(n_(), RHO, ex); sos = [t for t in con if R[t] > -4]
            for t in sos: O[t].X.puntua(we, self.pr)
            if len(sos) > 1:                                                                           # la misma causa puede estar en varias acciones del mundo
                M_ = {t: {f: np.exp(p - O[t].X.tot) for f, p in O[t].X.pt.items()} for t in sos}; pi = {t: 1 / (1 + math.exp(min(50, max(-50, -R[t])))) for t in sos}
                for t in sos:
                    n = sum(pi[u] for u in sos if u != t) + 1e-9; k = .5 * min(1, n)
                    pr = {f: p if f in ('arbol', 'comp') else np.logaddexp(p + math.log(1 - k), np.log(k * sum(pi[u] * M_[u][f] for u in sos if u != t and f in M_[u]) / n + 1e-300)) for f, p in self.pr.items()}; ex[t] = O[t].X.puntua(we, pr)
                R, we = sospecha(n_(), RHO, ex)
            for t in O: O[t].hips = O[t].X.mejores(we) if t in sos and R[t] > -4 else []; O[t].bien = bool(O[t].hips) and O[t].X.bien(we)
        self.we = we; self.eps = float(we @ EPS)
        for t, o in O.items():
            o.r = R[t]; o.pi = 1 / (1 + math.exp(min(50, max(-50, -o.r)))); o.Pc = o.C.dist(we); o.we = we
            # lo inventado pesa frente al catalogo segun su evidencia; el desajuste 'libre' no predice nada por si mismo
            if o.hips: x = lse(o.X.pt_ev(we)) + math.log(RHO / 2) if hasattr(o.X, 'pt_ev') else o.X.tot + math.log(RHO / 2); c = lse(o.C.ev + np.log(np.maximum(we, 1e-9))) + math.log(1 - RHO); o.wh = 1 / (1 + math.exp(min(50, max(-50, c - x))))
            else: o.wh = 0.
        if folds: self._reserva()
        self._alinea(); self.plan = None; self.visto = len(self.D.f); self._episodio()
    def _vale(self, o, F, i):
        if o.C is None or o.r < 3 or not o.hips or o.wh < .9 or o.hips[0].w < .8 or not o.bien or len(F) > 1.8 * o.nf: return False
        y = S[F[:, 4], i]; f = (predic(o.hips[0], F, y, self.eps).argmax(1) != y)[o.nf:]; e = len(f) * self.eps * .8; return f.sum() <= e + 2 * math.sqrt(e) + .5
    def pest(self, o, F, y, si=None):
        "prediccion de la parte explicada (catalogo + inventado) en las filas F"
        P = (1 - o.wh) * o.Pc[F[:, 2]]
        for h in o.hips: P = P + o.wh * h.w * predic(h, F, y, self.eps)
        return P
    def _reserva(self):
        "aciertos en episodios apartados -> peso de cada metodo. Solo donde hay sospecha"
        for (a, i), o in self.O.items():
            if o.r >= -2 and self.gas > (7.5 if self.visto_uso == 0 else 8.5): o.peso, o.res = o.peso if o.peso is not None and o.res else np.array([1., 0, 0, 0]), o.res; continue
            if o.r < -2 or not self.op['reserva'] or o.C.n < 12: o.peso, o.res = np.array([1., 0, 0, 0]), {}; continue
            F, y = o.F, o.C.y; ep = np.unique(F[:, 0]); g = self.r.permutation(len(ep)) % 3; fila = g[np.searchsorted(ep, F[:, 0])]; L = np.full((len(F), 4), 1 / K)
            comp = self.op['comprueba']; self.gas += .45 if comp else .1
            if comp:
                for k in range(3):
                    tr, te = F[fila != k], F[fila == k]
                    if len(te) == 0 or len(tr) < 6: continue
                    q = Objetivo(); q.C = Catalogo(tr, i, self.lp); q.Pc = q.C.dist(self.we); q.wh = 0.; q.hips = []
                    if self.op['inventa']:
                        X = Ajenas(tr, i, self.lp, self.op['reserva']); X.puntua(self.we, self.pr)
                        if any(h.fam in ('arbol', 'comp', 'oculta3') and h.w > .1 for h in o.hips): X.profundiza(); X.puntua(self.we, self.pr); self.gas += .12
                        q.hips = X.mejores(self.we); w = np.log(np.maximum(self.we, 1e-9)); q.wh = 1 / (1 + math.exp(min(50, max(-50, lse(q.C.ev + w) + math.log(1 - RHO) - X.tot - math.log(RHO / 2)))))
                    yy = y[fila == k]; m = np.arange(len(te)); e = self.eps; ru = lambda P: (1 - e) * P[m, yy] + e / K + 1e-4
                    L[fila == k, 0] = ru(self.pest(q, te, yy)); L[fila == k, 1] = ru(tablas(tr, i)[0][te[:, 2]]); L[fila == k, 2] = ru(bosque(tr, i, self.sem, arboles=15)(rasgos(te[:, 2]))); L[fila == k, 3] = ru(bosque(tr, i, self.sem, True, 15)(rasgos(te[:, 2], te[:, 5], te[:, 7], te[:, 1])))
                w = np.array([.7, .1, .1, .1]); pre = np.array([6. if o.X is not None and o.hips and o.X.bien(self.we) else 3., .3, .3, .3])
                for _ in range(40): z = L * w; z /= z.sum(1, keepdims=True); w = z.sum(0) + pre; w /= w.sum()
            else: w = np.array([1., 0, 0, 0]) if o.hips else np.array([.25, .25, .25, .25])
            w = np.where(w < .04, 0, w); o.peso = w / w.sum(); o.res = {}
            if o.peso[1]: o.res[1] = tablas(F, i)[0]
            if o.peso[2]: o.res[2] = bosque(F, i, self.sem)(rasgos(np.arange(NS)))
            if o.peso[3]: o.res[3] = bosque(F, i, self.sem, True); o.res[4] = o.res.get(2) if o.peso[2] else bosque(F, i, self.sem)(rasgos(np.arange(NS)))
    # ---------- ocultas: una creencia por contexto oculto, compartida entre objetivos
    def _alinea(self):
        G = {}
        for t, o in self.O.items():
            for h in o.hips:
                if h.oculta and h.w * o.wh > .02: G.setdefault(h.ctx, []).append((h.w * o.wh * o.C.n, t, h))
        self.oc = {}
        for k, L in G.items():
            L.sort(key=lambda x: -x[0]); n = nctx(k); T = self.D.todo(); z = vctx(k, T); _, ep = np.unique(T[:, 0], return_inverse=True); B = np.zeros((ep.max() + 1, n)); ya = set(); lis = []
            for _, t, h in L:
                f = np.flatnonzero(T[:, 3] == t[0]); y = S[T[f, 4], t[1]]; W = np.stack([np.log((1 - self.eps) * h.P[(z[f] + q) % n, T[f, 2], y] + self.eps / K + 1e-6) for q in range(n)], 1); E = np.zeros_like(B); np.add.at(E, ep[f], W)
                g = [lse(B + np.roll(E, q, 1), 1).sum() for q in range(n)]; q = int(np.argmax(g))                      # giro relativo que mejor casa con lo ya creido
                h.P = np.roll(h.P, q, 0)
                if t not in ya: B = B + np.roll(E, q, 1); ya.add(t); lis.append((t, h))
            self.oc[k] = lis
    def _episodio(self):
        "rehace la creencia sobre lo oculto con lo visto en el episodio actual"
        self.b = {k: np.zeros(nctx(k)) for k in self.oc}
        for f in self.D.f[::-1]:
            if f[0] != self.D.ep: break
            self._ve(f[None])
    def _ve(self, F):
        for k, lis in self.oc.items():
            n = nctx(k); z = None
            for (a, i), h in lis:
                if F[0, 3] != a: continue
                z = int(vctx(k, F)[0]) if z is None else z; Q = h.P[(z + np.arange(n)) % n, F[0, 2], S[F[0, 4], i]]; self.b[k] += np.log((1 - self.eps) * Q + self.eps / K + 1e-6)
    def _bel(self, k, F):
        "creencia actual sobre el valor del contexto k"
        n = nctx(k); b = np.zeros(n); z = int(vctx(k, F)[0])
        if k in self.oc: w = np.exp(self.b[k] - self.b[k].max()); b[(z + np.arange(n)) % n] = w / w.sum()
        elif k is not None and k[0] in ('oculta', 'oculta3', 'desfase'): b[:] = 1 / n
        else: b[z] = 1.
        return b
    def ahora(self, si, a, i, F=None, reserva=True):
        o = self.O[a, i]; F = self.D.cruda(si) if F is None else F; p = (1 - o.wh) * o.Pc[si]
        for h in o.hips:
            if h.w * o.wh > .005: p = p + o.wh * h.w * (self._bel(h.ctx, F) @ h.P[:, si])
        if reserva and o.res:
            w = o.peso; p = w[0] * p + sum(w[q] * o.res[q][si] for q in (1, 2) if q in o.res) + (w[3] * (.5 * o.res[3](rasgos(F[:, 2], F[:, 5], F[:, 7], F[:, 1]))[0] + .5 * o.res[4][si]) if 3 in o.res else 0)
        return p / p.sum()
    # ---------- explorar
    def explora(self, env):
        s = None; n = 0; prox = 60; self.medio = 0.
        while env.quedan() > 0:
            if s is None or self.D.t >= self.largo or (self.op['elige'] and n > 60 and self.D.t >= 5 and self.g < .4 * self.medio): s = env.reset(); self.D.corta(); self._episodio() if self.O else None; continue
            a = self._elige(idx(s), n) if self.op['elige'] else self._parejo(); s2 = env.step(a); self._mete(s, a, s2); s = s2; n += 1
            if self.op['elige'] and n >= prox and self.gas < 3: self.ajusta(final=False, folds=False); prox += 24 if n < 180 else 36
        self.ajusta(); self.visto_uso = 1
    def _parejo(self): return int(self.r.choice(np.flatnonzero(self.D.n <= self.D.n.min())))
    def _elige(self, si, n):
        "ganancia = desacuerdo entre explicaciones en este estado, mas una parte por lo poco vista que este la accion"
        self.g = 9.
        if not self.O or self.D.n.min() < 8 or self.r.random() < .2: return self._parejo()
        F = self.D.cruda(si); G = np.zeros(A)
        for (a, i), o in self.O.items():
            p = self.ahora(si, a, i, F, False); h = float(-(p * np.log(p + 1e-12)).sum()); mal = o.pi * (1 - o.wh if o.wh > .5 else 1.)        # nada lo explica: tambien interesa
            G[a] += h + .6 * mal
        self.g = float(G.max()); self.medio = .95 * self.medio + .05 * self.g if self.medio else self.g; G = (G + .12) / np.sqrt(4 + self.D.n); return int(G.argmax())
    def _mete(self, s, a, s2):
        self.D.mete(idx(s), a, idx(s2))
        if self.O and getattr(self, 'oc', None): self._ve(self.D.f[-1][None])
    def informe(self):
        d = {}
        for a in range(A):
            L = [(o.r, t) for t, o in self.O.items() if t[0] == a]; r, t = max(L) if L else (-99., None)
            if t is None: d[a] = dict(estado='no_se', detalle=''); continue
            o = self.O[t]; d[a] = dict(estado='ajena' if r > self.umbral else 'catalogo', detalle=f'{r:.1f} ' + (f'v{t[1]} {o.hips[0].w:.2f} {o.hips[0].nom} peso {np.round(o.peso, 2).tolist() if o.peso is not None else ""}' if r > self.umbral and o.hips else 'v%d nada lo explica' % t[1] if r > self.umbral else ''))
        return d
    # ---------- usar
    def nuevo_episodio(self, s): self.D.corta(); self._episodio()
    def predice(self, s, a): si = idx(s); F = self.D.cruda(si); return [int(self.ahora(si, a, i, F).argmax()) if (a, i) in self.O else int(s[i]) for i in range(M)]
    def observa(self, s, a, s2):
        self._mete(s, a, s2); n = len(self.D.f) - self.visto
        if self.usa and n >= 30 and self.gas < 8: self.nre = getattr(self, 'nre', 0) + 1; self.ajusta(final=False, folds=self.nre % 3 == 0)
    def _planea(self):
        "elige uno o dos contextos para todo el mundo y promedia el resto"
        m = {}
        for t, o in self.O.items():
            for h in o.hips:
                if h.ctx is not None: m[h.ctx] = m.get(h.ctx, 0) + h.w * o.wh * (o.peso[0] if o.peso is not None else 1)
        mk = K ** max([min(3, sum(t[0] == a for t in self.O)) for a in range(A)]); ks = []; tot = 1
        for k in sorted(m, key=lambda q: -m[q]):
            if m[k] > .15 and tot * nctx(k) * mk <= 1000 and len(ks) < 2: ks.append(k); tot *= nctx(k)
        self.ks = ks; ns = [nctx(k) for k in ks]; I = [np.arange(tot) // int(np.prod(ns[:q])) % ns[q] for q in range(len(ks))]; P = {a: {} for a in range(A)}
        for (a, i), o in self.O.items():
            Q = np.zeros((tot, NS, K), np.float32) + ((1 - o.wh) * o.Pc)[None].astype(np.float32)
            for h in o.hips:
                w = h.w * o.wh
                if w < .005: continue
                Q += w * (h.P if h.ctx is None else h.P[I[ks.index(h.ctx)]] if h.ctx in ks else h.P.mean(0)[None])
            if o.res:
                w = o.peso; Q *= w[0]
                for q in (1, 2): Q += w[q] * o.res[q][None].astype(np.float32) if q in o.res else 0
                if 3 in o.res: Q += w[3] * o.res[4][None].astype(np.float32)
            P[a][i] = Q / Q.sum(-1, keepdims=True)
        CN = np.zeros((A, tot, NS), np.int64)
        for a in range(A):
            f = 1
            for q, k in enumerate(ks): CN[a] += f * sctx(k, a)[I[q]]; f *= ns[q]
        self.plan = Plan(P, self.eps, tot, CN)
    def actua(self, s, obj, quedan):
        if self.plan is None: self._planea()
        F = self.D.cruda(idx(s)); b = np.ones(1)
        for k in self.ks: b = np.outer(self._bel(k, F), b).ravel()
        q = self.plan.q(s, obj, quedan, b); m = np.flatnonzero(q >= q.max() - 1e-9); return int(self.r.choice(m))
