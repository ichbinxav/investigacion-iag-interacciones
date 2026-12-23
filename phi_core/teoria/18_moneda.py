"""uso: 18_moneda.py estados desde hasta. Mismos candidatos (automatas, enteros, programas del nucleo), tres monedas: 0,1*bits (nucleo), 1*bits, y turno (log (k+1)(k+2) + log lenguajes).
Mundo entero: maquina al azar con salida 0..2 y 5% de ruido; estados=0 es puro azar. Imprime por moneda: acierto del elegido y si acepta alguna ley."""
import sys, os, math, importlib.util, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('nuc', os.path.join(A, '..', 'nucleo.py')); N = importlib.util.module_from_spec(s); s.loader.exec_module(N)
L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x if l.nombre != 'continuo']; f = dict(entrada=[(0, 2, True)], salida=['entero']); n = int(sys.argv[1])
for sem in range(int(sys.argv[2]), int(sys.argv[3])):
    r = np.random.default_rng([181, sem, n]); T = r.integers(0, max(n, 1), (max(n, 1), 3)); O = r.integers(0, 3, (max(n, 1), 3))
    def episodio(k=12):
        q = 0; e = [(None, (0,))]; v = [None]
        for _ in range(k): u = int(r.integers(3)); c = int(O[q, u]); y = int(r.integers(3)) if n == 0 or r.random() < .05 else c; e.append(((u,), (y,))); v.append(c); q = int(T[q, u])
        return e, v
    for neps in (6, 12, 24):
        E = [episodio()[0] for _ in range(neps)]; A_ = [e for i, e in enumerate(E) if i % 3 != 2]; V = E[2::3]; b = N.Ignorante(A_, f); lb = sum(N.reproduce(b, V)); C = []
        for l in L:
            for k, m in enumerate(l.ajusta(A_, f, {}, .4)[:8]): C.append((sum(N.reproduce(m, V)) - lb, m.bits, k, m))
        P = [episodio() for _ in range(15)]; memo = {}
        def nota(m):
            if id(m) not in memo:
                ok = t = 0
                for e, v in P:
                    z = m.inicia(e[0][1])
                    for (u, o), c in zip(e[1:], v[1:]): ok += m.predice(z, u)[0] == c; t += 1; z = m.avanza(z, u, o)
                memo[id(m)] = ok / t
            return memo[id(m)]
        d = dict(n=n, sem=sem, obs=neps * 13)
        for nom, pre in (('decimo', lambda c: .1 * c[1] * math.log(2) + math.log(len(L))), ('entero', lambda c: c[1] * math.log(2) + math.log(len(L))), ('turno', lambda c: math.log((c[2] + 1) * (c[2] + 2) * len(L)))):
            g = max(C, key=lambda c: c[0] - pre(c)); si = g[0] - pre(g) > 0; d[nom] = [round(nota(g[3] if si else b), 3), int(si)]
        d['mejor'] = round(max(nota(c[3]) for c in C), 3); print(json.dumps(d), flush=True)
