"""CATAS (idea 47). Pieza opcional de PHI CORE: un lenguaje con memoria de COMO falla cada pieza.

Pieza = una tabla recordada de otros universos (casilla -> salida). Casilla = la entrada ('f', mundo sin memoria)
o (salida anterior, entrada) ('m'). De cada pieza se guarda, ademas de donde vale, EN QUE CASILLAS FALLO en cada
universo que se le parecia (el fallo entero que se llego a ver, y que casillas se miraron).
En un universo nuevo que casa con una pieza propone:
  - la pieza con los parches que ya se ven aqui; en sus catas aun sin mirar reparte la probabilidad (sana / rota)
    segun las veces que fallo ahi: eso es lo que hace honrado su logp;
  - una ley rival por cada cata pendiente (hasta 3), que dice lo contrario en esa casilla. El nucleo elige probar
    donde las leyes discrepan, asi que las catas se miran pronto sin tocar nucleo.py;
  - si una cata sale rota, arrastra las casillas que solian romperse con ella (fallo entero recordado).
Catas = grupo minimo (hasta 4) de casillas que toca todos los fallos guardados, contando solo casillas que han
fallado 2 veces o mas (correccion por ruido; el refutador vio que casi todo el merito es guardar el fallo entero).
Limites: solo entradas y salidas enteras; la autopsia es parcial (solo lo observado en la parte de ajuste) y se
hace al empezar el universo siguiente, con observaciones y no con leyes; con la memoria vacia no propone nada.
Todo esta en este archivo. Catas(usa=False) es el control: misma memoria de tablas, sin memoria de fallos."""
import math
from collections import Counter

def _t(x): return tuple(int(v) for v in x)
def _tabla(E, kind):
    W = {}
    for e in E:
        z = _t(e[0][1])
        for u, o in e[1:]:
            o = _t(o); c = _t(u) if kind == 'f' else (z, _t(u)); W.setdefault(c, Counter())[o] += 1; z = o
    return W
def _mayor(c): return max(c.items(), key=lambda kv: (kv[1], repr(kv[0])))[0]
def _contra(W):
    "observaciones en casillas repetidas, y que parte de ellas contradice a la mayoria de su casilla"
    rep = sum(sum(c.values()) for c in W.values() if sum(c.values()) >= 2); mal = sum(sum(c.values()) - max(c.values()) for c in W.values() if sum(c.values()) >= 2)
    return rep, mal / max(1, rep)
def _valor(p, c): return _mayor(p['V'][c])
def _fallos(p, c): n = sum(p['V'][c].values()); return n - max(p['V'][c].values()), n
def _q(p, c): f, n = _fallos(p, c); return (f + .5) / (n + 1.)
def _alt(p, c):
    v = _valor(p, c); r = [(n, repr(k), k) for k, n in p['V'][c].items() if k != v]
    return max(r)[2] if r else None
def _busca(f, t):
    "grupo de t casillas como mucho que toca todos los fallos de f; None si no lo hay"
    if not f: return []
    if t == 0: return None
    for x in sorted(min(f, key=len), key=lambda q: (-sum(q in g for g in f), repr(q))):
        r = _busca([g for g in f if x not in g], t - 1)
        if r is not None: return [x] + r
    return None
def _catas(p, tope=4):
    R = {c for c in p['V'] if _fallos(p, c)[0] >= 2 and _q(p, c) >= .2}; f = [g & R for g, _ in p['F'] if g & R]; r = None
    for t in range(1, tope + 1):
        r = _busca(f, t)
        if r is not None: break
    if r is None: r = sorted(R, key=lambda c: (-sum(c in g for g in f), repr(c)))[:tope]
    return sorted(r, key=lambda c: (-_q(p, c), repr(c)))
def _cofallo(p, x):
    "casillas que se rompieron casi siempre que se rompio x (entre las veces que se miraron)"
    con = [(f, ob) for f, ob in p['F'] if x in f]; r = {}
    for y in set().union(*[f for f, _ in con]) if con else ():
        if y == x: continue
        nf = sum(y in f for f, _ in con); nob = sum(y in ob for _, ob in con); a = _alt(p, y)
        if nf >= 2 and nf >= .7 * nob and a is not None: r[y] = a
    return r
def _casa(p, W):
    "aciertos y desacuerdos de la pieza con lo observado (por mayoria en cada casilla)"
    a = d = 0
    for c, k in W.items():
        if c in p['V']:
            if _mayor(k) == _valor(p, c): a += 1
            else: d += 1
    return a, d
def _vale(a, d): return a >= 6 and d <= max(4, .25 * (a + d))

class Ley:
    def __init__(s, kind, tab, mix, eps, marg, bits, txt):
        s.kind, s.tab, s.mix, s.eps, s.bits, s.txt = kind, tab, mix, eps, float(bits), txt; n = sum(marg.values()); k = len(marg)
        s.sim = set(marg); s.md = [(o, (v + .5) / (n + .5 * (k + 1))) for o, v in sorted(marg.items(), key=lambda kv: (-kv[1], repr(kv[0])))]
    def inicia(s, o): return _t(o)
    def avanza(s, z, u, o): return _t(o)
    def _d(s, z, u):
        c = _t(u) if s.kind == 'f' else (z, _t(u))
        if c in s.mix: q, a = s.mix[c]; return [(s.tab[c], 1. - q), (a, q)]
        if c in s.tab: return [(s.tab[c], 1.)]
        return s.md
    def predice(s, z, u): return max(s._d(z, u), key=lambda x: x[1])[0]
    def logp(s, z, u, o):
        o = _t(o); ps = sum(q for v, q in s._d(z, u) if v == o)
        ru = .9 / len(s.sim) if o in s.sim else .1 * math.prod(2. ** -abs(v) / 3. for v in o)   # ruido: reparto normalizado sobre todas las tuplas enteras
        return max(-30., math.log((1. - s.eps) * ps + s.eps * ru + 1e-300))
    def texto(s): return s.txt

class Catas:
    nombre = 'catas'
    def __init__(s, usa=True, max_piezas=12): s.usa, s.maxp = usa, max_piezas
    def aplica(s, forma): return len(forma['entrada']) > 0 and all(e for _, _, e in forma['entrada']) and len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida'])
    # ---------- memoria: autopsia del universo anterior
    def _guarda(s, mem, E, firma):
        P = mem.setdefault('piezas', []); m = None
        for p in P:
            if p['firma'] != firma: continue
            W = _tabla(E, p['kind']); a, d = _casa(p, W)
            if _vale(a, d) and (m is None or a - 3 * d > m[0]): m = (a - 3 * d, p, W)
        if m is not None:
            _, p, W = m; f = frozenset(c for c, k in W.items() if c in p['V'] and _mayor(k) != _valor(p, c))
            for c, k in W.items(): p['V'].setdefault(c, Counter())[_mayor(k)] += 1
            if f: p['F'].append((f, frozenset(W))); p['F'] = p['F'][-40:]
            p['usos'] += 1; p['catas'] = _catas(p) if s.usa else []; return
        for kind in 'fm':
            W = _tabla(E, kind); rep, cr = _contra(W)
            if rep >= 6 and cr <= .2 and len(W) >= 8:
                P.append(dict(firma=firma, kind=kind, V={c: Counter({_mayor(k): 1}) for c, k in W.items()}, F=[], usos=1, catas=[]))
                if len(P) > s.maxp: P.remove(min(P[:-1], key=lambda p: p['usos']))
                return
    # ---------- proponer
    def ajusta(s, historia, forma, memoria, segundos):
        E = [e for e in historia if len(e) > 1]
        if not E: return []
        firma = repr((forma['entrada'], forma['salida'])); h = [(None if u is None else _t(u), _t(o)) for u, o in E[0][:12]]; act = memoria.get('actual')
        if act is not None and act['h'] != h[:len(act['h'])]:   # ha empezado otro universo: el anterior pasa a la memoria
            try: s._guarda(memoria, act['E'], act['firma'])
            except Exception: pass
        memoria['actual'] = dict(h=h, E=[list(e) for e in E], firma=firma); m = None; P = memoria.get('piezas', [])
        for i, p in enumerate(P):
            if p['firma'] != firma: continue
            W = _tabla(E, p['kind']); a, d = _casa(p, W)
            if _vale(a, d) and (m is None or a - 3 * d > m[0]): m = (a - 3 * d, p, W, i)
        if m is None: return []
        _, p, W, i = m; T = {c: _valor(p, c) for c in p['V']}; M = {c: _mayor(k) for c, k in W.items()}; rep, cr = _contra(W); debil = {c for c in W if c in p['V'] and _fallos(p, c)[0] >= 1}
        par = {c: v for c, v in M.items() if c not in T or (v != T[c] and (W[c][v] >= 2 or c in debil or cr <= .02))}
        tab = dict(T); catas = p['catas'] if s.usa else []; arr = 0
        for x in catas:
            if x in par and x in T and par[x] != T[x]:
                for y, a in _cofallo(p, x).items():
                    if y not in W: tab[y] = a; arr += 1
        tab.update(par); n = sum(sum(k.values()) for k in W.values()); mal = sum(sum(k.values()) - k[tab[c]] for c, k in W.items()); eps = min(.25, max(.005, (mal + 1.) / (n + 4.)))
        marg = Counter(_t(o) for e in E for _, o in e); nco = sum(1 for c, v in par.items() if c in T and v != T[c])
        pend = [x for x in catas if x not in W and x in T and _alt(p, x) is not None]; mix = {x: (min(.95, max(.02, _q(p, x))), _alt(p, x)) for x in pend}
        bits = 6. + math.log2(len(P) + 1) + 8. * nco; quien = 'una entrada' if p['kind'] == 'f' else 'salida anterior y entrada'
        txt = f"pieza {i} de la memoria (casilla = {quien}; {len(T)} casillas, vista en {p['usos']} mundos) con {nco} parches de este mundo" + (f", {arr} arrastrados por una cata rota" if arr else '') + (f"; catas sin mirar: {pend}" if pend else ('; catas miradas' if catas else ''))
        R = [Ley(p['kind'], tab, mix, eps, marg, bits, txt)]
        for x in pend[:3]:
            q, a = mix[x]; t2 = dict(tab); m2 = {c: v for c, v in mix.items() if c != x}
            if q < .5:
                t2[x] = a
                for y, b in _cofallo(p, x).items():
                    if y not in W: t2[y] = b; m2.pop(y, None)
                R.append(Ley(p['kind'], t2, m2, eps, marg, bits - math.log2(q), txt + f' | supone ROTA la cata {x}'))
            else: R.append(Ley(p['kind'], t2, m2, eps, marg, bits - math.log2(1. - q), txt + f' | supone SANA la cata {x}'))
        return R

LENGUAJES = [Catas()]

# ---------- mundos propios (escritos antes de mirar resultados). Uso: catas.py familia semilla brazo [n] [mundos] [seg]
# Una VIDA = la misma maquina pasa por `mundos` universos seguidos, cada uno con n observaciones.
# Universo: 2 mandos de 0 a 7, sin memoria, salida (u0+u1)%8; la mitad de los universos estan ROTOS: en unas casillas sale +3.
#   debil : roto = 1 de 2 puntos debiles (fijos en la vida) + 2 casillas al azar           (la hipotesis de la idea 47)
#   bloque: roto = 1 de 2 variantes; cada una, su punto debil + 7 casillas fijas            (el fallo entero se repite)
#   suelto: roto = 3 casillas al azar, nada en comun                                       (control: no deberia ayudar)
# Brazos: base (la maquina sin esta pieza), tablas (esta pieza sin memoria de fallos), catas.
# Se mide en las 64 casillas: acierto, acierto en las rotas, acierto en el punto debil, si dijo 'fiable', si miro el punto debil.
if __name__ == '__main__':
    import sys, os, json, time
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import numpy as np, nucleo
    fam, sem, brazo = sys.argv[1], int(sys.argv[2]), sys.argv[3]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 60; mundos = int(sys.argv[5]) if len(sys.argv) > 5 else 20; seg = float(sys.argv[6]) if len(sys.argv) > 6 else 1.5
    X = [(a, b) for a in range(8) for b in range(8)]
    class Mundo:
        forma = dict(entrada=[(0, 7, True)] * 2, salida=['entero']); tol = 0
        def __init__(s, F): s.F = F
        def limpio(s, u): return ((u[0] + u[1] + (3 if tuple(u) in s.F else 0)) % 8,)
        def reset(s): return (0,)
        def step(s, u): return s.limpio(u)
    g = np.random.default_rng([4747, 'debil bloque suelto'.split().index(fam), sem]); deb = [X[i] for i in g.choice(64, 2, replace=False)]; blo = [[X[i] for i in g.choice(64, 7, replace=False)] for _ in range(2)]
    L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x] + ([Catas(usa=brazo == 'catas')] if brazo != 'base' else []); maq = nucleo.PhiCore(L, semilla=sem, seg=seg); out = []
    for w in range(mundos):
        F, d = set(), None
        if g.random() < .5:
            i = int(g.integers(2)); azar = {X[j] for j in g.choice(64, 3, replace=False)}
            if fam == 'debil': d = deb[i]; F = {d} | set(list(azar)[:2])
            elif fam == 'bloque': d = deb[i]; F = {d} | set(blo[i])
            else: F = azar
        else: g.integers(2); g.choice(64, 3, replace=False)   # mismos dados gastados en los mundos sanos
        mu = Mundo(F); t = time.process_time(); maq.nuevo(mu.forma); maq.explora(nucleo._grifo(mu, n), n); maq.acaba(); t = time.process_time() - t; m = maq.predictor(); z = m.inicia((0,))
        ok = {u: m.predice(z, u) == mu.limpio(u) for u in X}; vis = {tuple(u) for e in maq.E for u, _ in e[1:]}
        out.append(dict(w=w, roto=bool(F), ac=sum(ok.values()) / 64, ac_rotas=(sum(ok[u] for u in F) / len(F)) if F else None, debil=(bool(ok[d]) if d else None), debil_mirado=((d in vis) if d else None), rotas_miradas=len(F & vis), fiable=maq.estado == 'fiable', leng=getattr(maq.C[0][3], 'nombre', None), seg=round(t, 2), err=len(maq.registro)))
    print(json.dumps(dict(fam=fam, sem=sem, brazo=brazo, n=n, seg=seg, mundos=out, errores=maq.registro[-3:]), default=str))
