"""Comprobaciones de 32.md. Ley = tupla h: h[p] = resultado del plan p. Meta = resultado que se quiere ver.
a) teoremas 1 y 3, exhaustivo  b) lema de las dos tentativas  c) cuatro formas de elegir que probar  d) mundos con ruido"""
import itertools, math, sys
import numpy as np
from functools import lru_cache
def fertiles(H, metas):
    "pares (meta, plan): la meta no esta zanjada y el plan la consigue en una ley viva y no en otra"
    R = []
    for g in metas:
        c = [sum(h[p] in g for h in H) for p in range(len(H[0]))]
        if max(c) in (0, len(H)): continue
        R += [(g, p) for p in range(len(c)) if c[p]]
    return R
def a():
    for P, O in ((3, 2), (2, 3), (4, 2)):
        T = list(itertools.product(range(O), repeat=P)); at = [frozenset([o]) for o in range(O)]; sub = [frozenset(s) for k in range(1, O + 1) for s in itertools.combinations(range(O), k)]
        n = mal1 = mal3 = malu = justo = 0
        @lru_cache(None)
        def largo(H):                                                    # peor caso: el adversario elige meta, plan y respuesta; solo se ve si/no
            F = fertiles(H, at)
            if not F: return 0
            m = 0
            for g, p in F:
                si = tuple(h for h in H if h[p] in g); no = tuple(h for h in H if h[p] not in g); m = max(m, 1 + largo(si), 1 + largo(no))
            return m
        tope = 1 << len(T); rng = np.random.default_rng(0)
        casos = range(1, tope) if tope <= 512 else [int(x) for x in rng.integers(1, tope, 1500)]
        for b in casos:
            H = tuple(t for i, t in enumerate(T) if b >> i & 1); n += 1
            if tope <= 512: L = largo(H); mal1 += L > len(H) - 1; justo += L == len(H) - 1
            aburrida = not fertiles(H, at); im = {frozenset(h) for h in H}
            inv = len(im) == 1 and all(any(all(h[p] == o for h in H) for p in range(P)) for o in next(iter(im)))
            mal3 += aburrida != inv
            if aburrida: malu += bool(fertiles(H, sub))
        print(f'planes {P} resultados {O}: {n} conjuntos de leyes; cota ' + (f'rota {mal1}, alcanzada {justo}' if tope <= 512 else 'no mirada') + f'; inversa comun falla {mal3}; uniones fallan {malu}')
def b():
    v = [i / 6 for i in range(7)]; mal = 0; peor = 9; n = 0
    for hp, hq, kp, kq in itertools.product(v, repeat=4):                # leyes h,k; p optimo en h, q en k
        if hp >= hq and kq > kp:
            n += 1; e = kq - kp; s = max(abs(hp - kp), abs(hq - kq)); mal += s < e / 2 - 1e-12; peor = min(peor, s / e)
    print(f'dos tentativas: {n} casos, fallos {mal}, separacion minima / arrepentimiento = {peor:.3f}')
def corre(M, verdad, modo, r, hasta):
    "M: leyes x planes. Devuelve pruebas hasta que no queda meta fertil (o hasta identificar la ley)"
    V = M; n = 0; O = int(M.max()) + 1
    while True:
        C = np.stack([(V == o).sum(0) for o in range(O)]); m = len(V); abierta = (C.max(1) > 0) & (C.max(1) < m)
        if (not abierta.any() if hasta == 'metas' else (C.max(0) == m).all()): return n
        Q = C / m; ent = -(Q * np.log(np.where(Q > 0, Q, 1))).sum(0)
        if modo == 'azar': p = int(r.integers(M.shape[1]))
        elif modo == 'discrepa': p = int(np.argmax(ent + 1e-9 * r.random(len(ent))))
        else:                                                            # fertil: reparto de si/no sumado solo en metas abiertas
            s = (Q * (1 - Q))[abierta].sum(0); p = int(np.argmax(s + 1e-9 * r.random(len(s))))
        n += 1; V = V[V[:, p] == verdad[p]]
def maquinas(S, L):
    T = np.array(list(itertools.product(range(S), repeat=2 * S))); W = [w for k in range(L + 1) for w in itertools.product((0, 1), repeat=k)]; c = []
    for w in W:
        z = np.zeros(len(T), int)
        for u in w: z = T[np.arange(len(T)), 2 * z + u]
        c.append(z)
    return np.stack(c, 1)
def c():
    r = np.random.default_rng(1); G = {}
    G['tablas 6 planes 3 resultados'] = np.array(list(itertools.product(range(3), repeat=6)))
    G['maquinas de 3 estados'] = maquinas(3, 2)
    G['maquinas de 4 estados'] = maquinas(4, 3)
    # 8 interruptores inutiles (dan 0 o 1, y 0 y 1 ya se saben hacer) y una cerradura de 6 llaves que da 2
    I = np.array(list(itertools.product((0, 1), repeat=8))); K = np.eye(6, dtype=int) * 2
    G['interruptores inutiles + cerradura'] = np.array([[0, 1, *i, *k] for i in I for k in K])
    for nom, M in G.items():
        M = M.astype(np.int8); idx = r.choice(len(M), min(len(M), 150), replace=False); f = []
        for modo, h in (('fertil', 'metas'), ('discrepa', 'metas'), ('azar', 'metas'), ('discrepa', 'ley')):
            x = [corre(M, M[i], modo, r, h) for i in idx]; f.append(f'{modo}/{h} {np.mean(x):.2f}+-{np.std(x) / math.sqrt(len(x)):.2f}')
        print(nom, f'({len(M)} leyes, {M.shape[1]} planes):', '; '.join(f), flush=True)
def d():
    "ruido: q[ley, plan, meta]. Plan 0 = tele con ruido: exito 1/2 en la meta 0 en todas las leyes."
    r = np.random.default_rng(2); eps, dl = .4, .1; nl, npl = 6, 6
    for ng in (3, 30, 300):
        mal = 0; g = []; tele = 0; rep = 40; vacias = 0
        for _ in range(rep):
            q = r.random((nl, npl, ng)); q[:, 0, :] = 0; q[:, 0, 0] = .5; q[:, 1:, 0] = 0
            y = int(r.integers(nl)); viva = list(range(nl)); N = math.ceil(8 / eps ** 2 * math.log(4 * nl / dl)); t = 0
            while True:
                A = q[viva]; reg = (A.max(1, keepdims=True) - A).max(0); F = np.flatnonzero(reg.min(0) > eps)
                if not len(F): break
                m = int(F[np.argmax(reg.min(0)[F])]); h = viva[0]; p = int(np.argmax(q[h, :, m])); k = max(viva, key=lambda k: q[k, :, m].max() - q[k, p, m]); p2 = int(np.argmax(q[k, :, m]))
                e = {x: r.binomial(N, q[y, x, m]) / N for x in (p, p2)}; t += 2 * N; tele += m == 0
                viva = [v for v in viva if v not in (h, k) or all(abs(e[x] - q[v, x, m]) < eps / 4 for x in e)]
                if not viva: vacias += 1; break
            if not viva: mal += 1
            else:
                A = q[viva]; pl = (A.max(1, keepdims=True) - A).max(0).argmin(0); mal += bool((q[y].max(0) - q[y][pl, np.arange(ng)] > eps + 1e-9).any())
            g.append(t)
        print(f'ruido, {ng} metas: intentos medios {np.mean(g):.0f}, maximo {max(g)}, cota {2 * (nl - 1) * N}; vidas mal acabadas {mal}/{rep} (permitido {dl}); veces que elige la tele {tele}')
def e():
    "version debil (plan sin arrepentimiento) y uniones; bucle que comprueba, con la ley verdadera fuera de la lista; pieza del enchufe"
    T = list(itertools.product(range(3), repeat=3)); at = [{0}, {1}, {2}]; sub = at + [{0, 1}, {0, 2}, {1, 2}]; k = n = 0; ej = None
    for m in (2, 3):
        for H in itertools.combinations(T, m):
            q = lambda g: any(all(h[p] in g or not (set(h) & g) for h in H) for p in range(3)); n += 1
            if all(map(q, at)) and not all(map(q, sub)): k += 1; ej = ej or H
    print(f'version debil: zanja los atomos y no una union en {k} de {n}; ejemplo {ej}')
    B = list(itertools.product(range(2), repeat=3)); n = mal = fuera = falsas = 0
    for b in range(1, 256):
        H0 = [t for i, t in enumerate(B) if b >> i & 1]
        for y in B:
            H = H0; cert = {}; fallos = 0; n += 1; fuera += y not in H0
            while True:
                F = [(g, p) for g in (0, 1) if g not in cert for p in range(3) if any(h[p] == g for h in H)]
                if not F: break
                g, p = F[0]
                if y[p] == g: cert[g] = p
                else: fallos += 1
                H = [h for h in H if h[p] == y[p]]
            mal += fallos > len(H0) or any(y[p] != g for g, p in cert.items()); imp = any(g in y and g not in cert for g in (0, 1)); falsas += imp; mal += imp and y in H0
    print(f'bucle que comprueba: {n} vidas ({fuera} con la verdad fuera), promesas o cota rotas {mal}, imposibles falsos {falsas} (todos con la verdad fuera)')
    import importlib.util, os
    sp = importlib.util.spec_from_file_location('enchufe', os.path.join(os.path.dirname(os.path.abspath(__file__)), '32_enchufe.py')); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
    class L:
        def __init__(s, f): s.f = f
        def predice(s, z, u): return (s.f(u[0]),)
    class S:
        op = {'elige': True}; forma = {'salida': ['entero']}; esc = [1.]; zs = [0, 0]; r = np.random.default_rng(0)
        def _u(s): return (int(s.r.integers(0, 6)),)
    # 0 da 0, 1 da 1; 2 y 3 interruptores en los que las leyes discrepan; 4 o 5 es la llave que da 2
    for nom, f, g in (('con cerradura', (0, 1, 0, 1, 2, 0), (0, 1, 1, 0, 0, 2)), ('solo interruptores', (0, 1, 0, 1, 0, 0), (0, 1, 1, 0, 0, 0))):
        s = S(); s.C = [(.5, L(f.__getitem__)), (.5, L(g.__getitem__))]; c = np.zeros(6, int); ab = 0
        for _ in range(2000): u = E.prueba_metas(s); c[u[0]] += 1; ab += getattr(s, 'aburrida', False)
        print(f'enchufe, {nom}: veces que elige cada entrada {c.tolist()}; aburrida al final {s.aburrida}')
for x in sys.argv[1] if len(sys.argv) > 1 else 'abcde': globals()[x]()
