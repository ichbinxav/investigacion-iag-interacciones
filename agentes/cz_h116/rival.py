"""Rival: misma induccion que compact.optimize; cambia solo que preguntas certifican.
Metodo H (separacion por parejas) + arbol de acceso elegido para repetir etiquetas."""
from random import Random
from copy import deepcopy
from engine import Stop
from compact import PrefixSession, refine, suite, maximal, excursions, output
from inquire import access
from itertools import product
from propio import *

def arboles(p, cuantos, R):
    ed = []
    for q in range(len(p)):
        for a, r in enumerate(p[q]):
            g = 0
            for c in r:
                if c == 'x': g += 1
                else: ed.append((q, a, g, ord(c)-65))
    ya = {}
    rep, tr = arbol_bfs(p); ya[tuple(sorted(rep.items()))] = (rep, tr)
    for i in range(cuantos):
        rep, tr = {0: ()}, set()
        while len(rep) < len(p):
            op = [e for e in ed if e[0] in rep and e[3] not in rep]
            usadas = set(rep.values())
            nueva = [rep[e[0]]+(e[1],) not in usadas for e in op]
            if i % 3 == 0: c = min((n, len(rep[e[0]]), R.random(), e) for n, e in zip(nueva, op))[-1]
            elif i % 3 == 1: c = min((len(rep[e[0]]), n, R.random(), e) for n, e in zip(nueva, op))[-1]
            else: c = R.choice(op)
            q, a, g, d = c; rep[d] = rep[q]+(a,); tr.add((q, a, g))
        ya.setdefault(tuple(sorted(rep.items())), (rep, tr))
    return list(ya.values())

def plan_hsi(mq, rep, niv, ids):
    W = set(); k = len(niv)-1
    for q in range(mq.m):
        W.update(rep[q]+tuple(t) for t in ids[q])
        W.update(rep[q]+(a, 0) for a in range(mq.n) if not mq.ch[q][a])
    for i, F in enumerate(niv):
        for u, q in F:
            W.update(u+tuple(t) for t in ids[q])
            if i < k: W.update(u+(a, 0) for a in range(mq.n) if not mq.ch[q][a])
    return W

def plan_h(mq, rep, tree, k, banco, preg):
    "voraz: cada nodo se separa con la palabra mas barata dado lo ya preguntado o planeado"
    T = prefijos(preg); T.add(()); fijos = set(T); con_hijo = {w[:-1] for w in T if w}
    P = set()
    def coste(w):
        if w in T: return 0
        i = len(w)
        while w[:i] not in T: i -= 1
        v = w[:i]
        return 0 if v not in fijos and v not in con_hijo else 1
    def mete(w):
        P.add(w); i = len(w)
        while w[:i] not in T:
            T.add(w[:i]); con_hijo.add(w[:i-1]); i -= 1
    R = [(rep[q], q) for q in range(mq.m)]
    anc = {x: frozenset() for x in frente0(mq.p, rep, tree)}; capas = [anc]
    for _ in range(k):
        s = {}
        for (u, q), A in anc.items():
            for a in range(mq.n):
                for d in mq.ch[q][a]:
                    z = (u+(a,), d); s[z] = s.get(z, frozenset()) | A | {(u, q)}
        anc = s; capas.append(anc)
    clase = {v: [mq.out(q, v) for q in range(mq.m)] for v in banco}
    dif = {v: [[c[q] != c[r] for r in range(mq.m)] for q in range(mq.m)] for v, c in clase.items()}
    def separa(x, Y):
        u, q = x; Y = [y for y in Y if y[1] != q]
        libres = [v for v in banco if u+v in T]
        Y = [y for y in Y if not any(dif[v][q][y[1]] and y[0]+v in T for v in libres)]
        while Y:
            mejor = None
            for v in banco:
                S = [y for y in Y if dif[v][q][y[1]]]
                if not S: continue
                c = coste(u+v)+sum(coste(y[0]+v) for y in S)
                s = (c/len(S), len(v), -len(S), v)
                if mejor is None or s < mejor[0]: mejor = (s, v, S)
            if mejor is None: raise Stop('sin separador')
            _, v, S = mejor; mete(u+v)
            for y in S: mete(y[0]+v)
            Y = [y for y in Y if y not in S]
    for i in range(mq.m): separa(R[i], R[:i])
    for i in range(k, -1, -1):
        for x in sorted(capas[i]): separa(x, R+sorted(capas[i][x]))
    # formas y simbolo final
    nodos = [(x, True) for x in R]+[(x, i < k) for i in range(k+1) for x in capas[i]]
    for (u, q), interior in nodos:
        if u not in con_hijo: mete(u+(0,))
        if interior:
            for a in range(mq.n):
                if u+(a,) not in con_hijo: mete(u+(a, 0))
    return P

def planea(p, k, extra, preg, R, cuantos=24):
    mq = M(p); T = prefijos(preg); ids = suite(p, extra)
    def nuevas(W): return maximal([w for w in W if w not in T])
    cand = []
    for rep, tr in arboles(p, cuantos, R):
        W = plan_hsi(mq, rep, niveles(mq, rep, tr, k), ids); N = nuevas(W)
        cand.append((len(N), sum(map(len, N)), len(cand), N, rep, tr))
    cand.sort(key=lambda c: c[:3])
    uni = max(map(len, ids)) <= 1
    if not uni:
        banco = [w for l in (1, 2, 3) for w in product(range(mq.n), repeat=l)]
        banco = sorted(set(banco) | {tuple(t) for i in ids for t in i})
        # una palabra por particion y longitud basta para acotar el tiempo
        vis = {}
        for v in sorted(banco, key=len):
            o = [mq.out(q, v) for q in range(mq.m)]
            if len(set(o)) > 1: vis.setdefault((tuple(o.index(z) for z in o), v[0]), v)
        banco = sorted(set(vis.values()) | {tuple(t) for i in ids for t in i})
        for _, _, _, _, rep, tr in cand[:3]:
            N = nuevas(plan_h(mq, rep, tr, k, banco, preg))
            cand.append((len(N), sum(map(len, N)), len(cand), N, rep, tr))
    b = min(cand, key=lambda c: c[:3])
    return b[3], b[4], b[5]

def rival(g, n, query, bound=7, walk=True, semilla=0):
    s = PrefixSession(n, query, 60000, True); act = deepcopy(g); R = Random(semilla)
    p = rep = tr = None; estado = 'ready'
    try:
        for _ in range(26):
            p = s.synth(act); m = len(p)
            if m > bound: raise Stop('techo')
            reps, edges = access(p)
            fallo = next((w for w, y in s.direct.items() if output(p, w) != y), None)
            if fallo is None and walk and m == 1 and bound > 2 and all(sum(x != 'x' for x in r) == 1 for r in p[0]):
                for w in excursions(n, bound):
                    if s.ask(w) != output(p, w): fallo = w; break
            if fallo is None:
                N, rep, tr = planea(p, bound-m, [tuple(w) for w in act['probes']], s.direct, R)
                for w in N:
                    if s.ask(w) != output(p, w): fallo = w; break
            if fallo is None: break
            x = refine(s, p, reps, fallo)
            if list(x) in act['probes']: raise Stop('sin progreso')
            act['probes'].append(list(x))
        else: raise Stop('revisiones')
    except Stop as e: estado = str(e)
    return dict(model=p, status=estado, queries=len(s.direct), inputs=sum(map(len, s.direct)),
                outputs=sum(map(len, s.direct.values()))), s.direct, rep, tr
