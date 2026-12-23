"""Semillas nuevas (100-109), mundo con dia comun: errores segun longitud, con 60 o 300 palabras de comprobacion por tabla."""
import importlib.util, random, statistics as st, os
sp = importlib.util.spec_from_file_location('ap', os.path.join(os.path.dirname(os.path.abspath(__file__)), '30_aprende.py')); ap = importlib.util.module_from_spec(sp); sp.loader.exec_module(ap)
base = ap.tabla
for azar in (60, 300):
    ap.tabla = lambda M, A, r, tope, azar=azar: base(M, A, r, tope, azar)
    F = []
    for i in range(100, 110):
        r = random.Random(i); M = ap.Mundo(r, (5, 6, 7), 'dia'); r = random.Random(i + 10**6)
        try: p, B, n = ap.relojes(M, r, 400000)
        except ap.Tope: F.append(None); continue
        c = M.n; e = []
        for L in (15, 60, 240):
            W = [tuple(r.randrange(6) for _ in range(L)) for _ in range(150)]; e.append(round(sum(p(w) == M(w) for w in W) / 150, 3))
        F.append((c, len(B), n, *e))
    ok = [f for f in F if f]
    print('pruebas', azar, 'acaban', len(ok), 'pasos mediana', st.median(f[0] for f in ok), 'acierto medio a 15/60/240:', [round(st.mean(f[j] for f in ok), 3) for j in (3, 4, 5)], 'perfectos', sum(f[3:] == (1, 1, 1) for f in ok)); print(F, flush=True)
