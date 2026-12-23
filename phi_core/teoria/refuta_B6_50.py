"""Refuta 50: (a) conjetura v=m^-(N-2) con la construccion prefijo al azar + lista universal; (b) el escenario de 'persigue' con el nucleo real en un mundo mio."""
import sys, itertools as it, numpy as np, os
def conj(N, m, muestra=None):
    g = N-1; r = np.random.default_rng(0)
    F = (np.array(t).reshape(N-1, m) for t in it.product(range(N), repeat=(N-1)*m)) if muestra is None else (r.integers(0, N, (N-1, m)) for _ in range(muestra))
    con, sin = [], []
    for f in F:
        ok = {g}                                          # desde donde se llega a la meta
        while True:
            q = ok | {s for s in range(N-1) if any(int(x) in ok for x in f[s])}
            if q == ok: break
            ok = q
        if 0 not in ok: continue
        al = {0}; P = [0]
        while P:
            s = P.pop()
            if s == g: continue
            for x in map(int, f[s]):
                if x not in al: al.add(x); P.append(x)
        (sin if al <= ok else con).append(np.vstack([f, [g]*m]))
    U = []                                                # lista universal: toda ley sin trampas, desde todo estado alcanzable
    for f in sin:
        for s0 in range(N-1):
            al = {0}; P = [0]
            while P:
                for x in map(int, f[P.pop()]):
                    if x not in al: al.add(x); P.append(x)
            if s0 not in al: continue
            s = s0
            for u in U: s = f[s, u]
            if s != g:
                pr = {s: []}; Q = [s]
                for z in Q:
                    for u in range(m):
                        y = int(f[z, u])
                        if y not in pr: pr[y] = pr[z]+[u]; Q.append(y)
                U += pr[g]
    def exito(f):
        k = 0
        for w in it.product(range(m), repeat=N-2):
            s = 0
            for u in list(w)+U: s = f[s, u]
            k += s == g
        return k/m**(N-2)
    print(f'N={N} m={m}: leyes con trampa {len(con)}, sin {len(sin)}, lista universal {len(U)}; peor exito con trampas {min(map(exito, con)):.4f}, sin {min(map(exito, sin)):.4f}; cota m^-(N-2)={m**-(N-2):.4f}', flush=True)
def persigue():
    A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [A]
    import nucleo, planifica as P
    def quorum(M, meta, H=25, seg=.1):
        f = M.forma; o = M.E[-1][0][1]; r = np.random.default_rng(0); L = [(c[0], P.Sim(c[1], f, meta), c[1].inicia(o)) for c in M.C[:5] if c[3] is not None]; mejor = (0., [])
        for _, s, z in L:
            p = P._plan(s, z, f, H, seg/len(L), None, r)[1]
            if p: mejor = max(mejor, (sum(w for w, t, y in L if P._nota(t.ve(y, p))[0] < 0), p), key=lambda x: x[0])
        return mejor
    for sem in map(int, sys.argv[2:]):
        r = np.random.default_rng([6, sem]); n = 7; T = r.integers(0, n, (n, 3)); T[range(n-1), r.integers(0, 3, n-1)] = range(1, n)
        class W:
            forma = dict(entrada=[(0, 2, True)], salida=['entero']); tol = 0; c = 0
            def reset(s): s.s = 0; return (0,)
            def step(s, u): s.c += 1; s.s = int(T[s.s, u[0]]); return (s.s,)
        w = W(); F = nucleo.Fachada(); F.reset, F.step = w.reset, w.step; M = nucleo.PhiCore(semilla=sem, seg=.05); M.nuevo(w.forma); g = n-1; meta = lambda o: abs(o[0]-g) and 1; t = 0; reg = []
        while t < 24:
            M.explora(F, 12); t += 12; q, p = quorum(M, meta); s = w.reset()[0]
            for u in p:
                s = w.step(u)[0]
                if s == g: break
            reg.append((t, round(q, 2), 'logra' if s == g else 'falla'))
        print(sem, reg, flush=True)
if sys.argv[1] == 'conj': conj(3, 2); conj(3, 3); conj(4, 2); conj(5, 2, 1500)
else: persigue()
