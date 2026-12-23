"""Comprueba el bucle del nucleo con un lenguaje de juguete: aprende, no se fia del azar, avisa del cambio."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, nucleo
class M:
    def __init__(s, a, c, p, e): s.a, s.c, s.p, s.e = a, c, p, e; s.bits = 8.
    def inicia(s, o): return o[0]
    def predice(s, z, u): return ((s.a * z + s.c * u[0]) % s.p,)
    def logp(s, z, u, o): return math.log(1 - s.e) if o == s.predice(z, u) else math.log(s.e / (s.p - 1))
    def avanza(s, z, u, o): return o[0]
    def texto(s): return f'x = {s.a}x + {s.c}u mod {s.p}'
class L:
    nombre = 'juguete'
    def aplica(s, f): return f['salida'] == ['entero']
    def ajusta(s, H, f, mem, seg):
        R = []
        for a in range(5):
            for c in range(5):
                P = [((a * x[1][0] + c * y[0][0]) % 5) == y[1][0] for e in H for x, y in zip(e, e[1:])]; R.append((sum(P), a, c, (len(P) - sum(P) + 1) / (len(P) + 2)))
        return [M(a, c, 5, e) for _, a, c, e in sorted(R, reverse=True)[:8]]
class U:
    tol = 0; forma = dict(entrada=[(0, 4, True)], salida=['entero'])
    def __init__(s, tipo, k): s.t, s.r, s.n = tipo, np.random.default_rng([k, 9]), 0; s.a, s.c = map(int, s.r.integers(1, 5, 2))
    def limpio(s, u): a, c = (s.a % 4 + 1, s.c) if s.t == 'cambia' and s.n > 170 else (s.a, s.c); return ((a * s.x + c * u[0]) % 5,)
    def reset(s): s.n += 1; s.x = int(s.r.integers(5)); return (s.x,)
    def step(s, u): v = s.limpio(u)[0]; s.n += 1; s.x = int(s.r.integers(5)) if s.t == 'azar' or s.r.random() < .05 else v; return (s.x,)
for t in ('normal', 'cambia', 'azar'):
    R = [nucleo.examina(U(t, k), nucleo.PhiCore([L()], semilla=k)) for k in range(40)]
    print(t, "acierto", round(np.mean([r["acierto"] for r in R]), 3), "fiables", sum(r["estado"] == "fiable" for r in R), "falsas alarmas", sum(a < 171 or t != "cambia" for r in R for a in r["avisos"]), "cambios vistos", sum(any(a > 170 for a in r["avisos"]) for r in R), "retraso", np.median([min([a - 171 for a in r["avisos"] if a > 170] or [999]) for r in R]), "errores", [r["errores"] for r in R if r["errores"]][:2])
