"""Mundos donde la salida es una funcion de TODO lo tecleado. uso: 39_experimento.py mundo config semillas [primera] [n]"""
import sys, os, importlib.util, hashlib, time
A = os.path.dirname(os.path.abspath(__file__))
def mod(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = mod('nucleo', os.path.join(A, '..', 'nucleo.py')); K = mod('ench', os.path.join(A, '39_enchufe.py'))
P = ((1, 2, 3, 4, 0), (1, 0, 2, 3, 4))
def espejo(w): return sum(w[i] * w[-1 - i] for i in range(len(w) // 2)) % 2
def espejo3(w): return sum(w[i] * w[-1 - i] + w[i] for i in range(len(w) // 2)) % 3
def cola5(w):
    y = 0
    for a in reversed(w): y = P[a][y]
    return y
def cabo5(w): return cola5(w[::-1])
def cruz(w):
    C = [0] * (len(w) + 1); B = None                      # C: longitud l, B: longitud l-1
    if not w: return 0
    C = list(w)
    for l in range(2, len(w) + 1): C = [(C[i] + 2 * C[i + 1] + w[i] * w[i + l - 1]) % 3 for i in range(len(w) - l + 1)]
    return C[0]
def nada(w): return hashlib.md5(bytes(w)).digest()[0] % 2
M = dict(espejo=(espejo, 1), espejo3=(espejo3, 2), cola5=(cola5, 1), cabo5=(cabo5, 1), cruz=(cruz, 1), nada=(nada, 1))
class Mundo:
    tol = 0
    def __init__(s, f, k): s.f = f; s.forma = dict(entrada=[(0, k, True)], salida=['entero']); s.w = ()
    def reset(s): s.w = (); return (s.f(()),)
    def limpio(s, u): return (s.f(s.w + (u[0],)),)
    def step(s, u): o = s.limpio(u); s.w += (u[0],); return o
if __name__ == '__main__':
    z0, n = (list(map(int, sys.argv[4:])) + [0, 300][len(sys.argv) - 4:])[:2]
    for nm in sys.argv[1].split(','):
        for c in sys.argv[2].split(','):
            for sem in range(z0, z0 + int(sys.argv[3])):
                viejos = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x] if c in ('hoy', 'todo', 'hoyeco') else []
                L = viejos + (K.LENGUAJES if c in ('todo', 'solo', 'solorep', 'soloeco') else []); C = N.PhiCore if c in ('hoy', 'solo') else K.con_eco(N.PhiCore, 1 if c == 'solorep' else 2)
                q = C(L, semilla=sem, seg=.4); t = time.time(); r = N.examina(Mundo(*M[nm]), q, n=n, semilla=sem + 1)
                print(f"{nm:8s} {c:8s} s{sem} acierto {r['acierto']:.3f} {q.estado:10s} {q.predictor().texto()[:75]!r} {time.time() - t:.1f}s", flush=True)
