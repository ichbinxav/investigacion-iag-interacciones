"""54. Eco del fallo. Uso: 54_eco.py exacto | cobertura | ecos | phi"""
import sys, math, itertools, random
from fractions import Fraction as Fr

def cp(k, n, d):
    "Clopper-Pearson por biseccion: intervalo que falla con probabilidad <= d"
    def cola(p, j):  # P(Bin(n,p) <= j)
        if p <= 0: return 1.
        if p >= 1: return 1. if j >= n else 0.
        return min(1., sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log(1-p)) for i in range(j+1)))
    def bis(g):
        a, b = 0., 1.
        for _ in range(40):
            m = (a+b)/2
            if g(m): a = m
            else: b = m
        return a
    lo = 0. if k == 0 else bis(lambda p: 1-cola(p, k-1) < d/2)
    hi = 1. if k == n else bis(lambda p: cola(p, k) > d/2)
    return lo, hi

def intervalo(n, fallos, vuelve, repite, perdidos=0, binario=False, d=.05):
    """n contextos nuevos; fallos de la ley; ecos que dan la razon a la ley; ecos que repiten el fallo; ecos no logrados.
    Devuelve (min, max) de lo que otra ley podria mejorar, con confianza 1-d.
    Acota por separado e = P(fallo) y A = P(vuelve | fallo), y toma lo peor del rectangulo."""
    if not fallos: return 0., cp(0, n, d)[1]
    k = 2 if binario else 3
    e0, e1 = cp(fallos, n, d/k); A0 = cp(vuelve, fallos, d/k)[0]; A1 = cp(vuelve+perdidos, fallos, d/k)[1]
    e = min(e1, max(e0, (1-A0*A0)/(4*A0))) if A0 > 0 else e1      # el maximo es concavo en e
    alto = min(e1, max(0., (2*e-1+math.sqrt(max(0., 1-4*e*A0)))/2))
    if binario: bajo = max(0., 2*e0-1, e0*(1-2*A1))
    else: bajo = max(0., e0*(cp(repite, fallos, d/k)[0]-A1))
    return bajo, alto

def exacto():
    # binario: todas las mezclas de 3 contextos con pesos k/6 y a en doceavos
    A = [Fr(i, 12) for i in range(13)]; n = mal = 0; toca = [0, 0]
    W = [(Fr(i, 6), Fr(j, 6), Fr(6-i-j, 6)) for i in range(7) for j in range(7-i)]
    for w in W:
        for a in itertools.combinations_with_replacement(A, 3):
            e = sum(x*(1-y) for x, y in zip(w, a)); al = sum(x*y*(1-y) for x, y in zip(w, a))
            ex = sum(x*max(Fr(0), 1-2*y) for x, y in zip(w, a))
            bajo = max(Fr(0), 2*e-1, e-2*al); q = 2*ex-(2*e-1)   # ex<=alto  <=>  q<=0 o q^2<=1-4al
            ok = bajo <= ex and (q <= 0 or q*q <= 1-4*al); mal += not ok; n += 1
            toca[0] += bajo == ex; toca[1] += q >= 0 and q*q == 1-4*al
    print('binario: mezclas', n, 'violaciones', mal, 'tocan minimo/maximo', toca)
    # alfabeto de 4: todas las leyes en octavos; mezclas de dos contextos a medias
    P = [Fr(0)]; L = [tuple(Fr(x, 8) for x in t) for t in itertools.product(range(9), repeat=4) if sum(t) == 8]
    D = {(p[0], sum(x*x for x in p[1:]), max(p[1:])) for p in L}; n = mal = malbin = 0
    for x, y in itertools.combinations_with_replacement(sorted(D), 2):
        e = (2-x[0]-y[0])/2; al = (x[0]*(1-x[0])+y[0]*(1-y[0]))/2; be = (x[1]+y[1])/2
        ex = (max(0, x[2]-x[0])+max(0, y[2]-y[0]))/2; q = 2*ex-(2*e-1); n += 1
        mal += not (be-al <= ex and (q <= 0 or q*q <= 1-4*al)); malbin += max(2*e-1, e-2*al) > ex
    print('4 simbolos: leyes', len(L), 'mezclas', n, 'violaciones', mal, '| si se usara el minimo binario fallaria en', malbin)
    # pares: q_r <= (r/2) q_2
    n = mal = 0
    for p in L:
        q = lambda r: 1-sum(x**r for x in p)
        for r in range(2, 8): n += 1; mal += q(r) > Fr(r, 2)*q(2)
    print('ecos dobles: casos', n, 'violaciones', mal)

MUNDOS = {  # nombre: (lista de (peso, prob de que salga lo que dice la ley))
 'azar puro 15%, ley correcta': [(1., .85)],
 'excepciones fijas 15%': [(.85, 1.), (.15, 0.)],
 'azar 10% + excepciones 15%': [(.85, .9), (.15, .1)],
 'azar 50% en 3 de cada 10': [(.7, 1.), (.3, .5)],
 'moneda': [(1., .5)],
 'ley mala: 25% o 75%': [(.5, .25), (.5, .75)]}

def cobertura():
    r = random.Random(54); N = 600
    print('n =', N, 'contextos; 400 repeticiones; confianza pedida 95%')
    for nom, M in MUNDOS.items():
        ex = sum(w*max(0, 1-2*a) for w, a in M); e = sum(w*(1-a) for w, a in M); al = sum(w*a*(1-a) for w, a in M)
        teo = (max(0, 2*e-1, e-2*al), (2*e-1+math.sqrt(max(0, 1-4*al)))/2)
        bien = 0; S = [0, 0, 0]; memo = {}
        for _ in range(400):
            f = v = 0
            for _ in range(N):
                a = r.choices([x[1] for x in M], [x[0] for x in M])[0]
                if r.random() >= a: f += 1; v += r.random() < a
            if (f, v) not in memo: memo[f, v] = intervalo(N, f, v, f-v, binario=True)
            b, t = memo[f, v]; bien += b-1e-9 <= ex <= t+1e-9; S = [S[0]+b/400, S[1]+t/400, S[2]+f/400]
        print(f'{nom:30s} fallo {e:.3f} mejorable {ex:.3f} | limite teorico [{teo[0]:.3f},{teo[1]:.3f}] | medido [{S[0]:.3f},{S[1]:.3f}] acierta {bien/400:.3f} ecos {S[2]:.0f}')

def ecos():
    print('ecos para pillar el azar con probabilidad 1-d: del fallo / a ciegas (uno por contexto)')
    r = random.Random(1)
    for eps in (.2, .1, .05, .01):
        for d in (.01,):
            m = math.ceil(math.log(1/d)/math.log(1/eps)-1e-9); c = math.ceil(math.log(1/d)/-math.log(1-2*eps*(1-eps)))
            T = 20000; x = sum(all(r.random() < eps for _ in range(m)) for _ in range(T))/T
            print(eps, d, 'fallo', m, 'ciegas', c, 'escape medido', x, 'teorico', round(eps**m, 6))

def phi():
    import os, hashlib
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [aqui, os.path.dirname(aqui)]
    import nucleo
    class M:
        forma = dict(entrada=[(0, 1, True)]*10, salida=['entero']); tol = 0
        def __init__(s, tipo, sem): s.t = tipo; s.r = random.Random(sem); s.sem = sem; s.reloj = 0
        def h(s, *x): return int.from_bytes(hashlib.sha256(repr((s.sem, x)).encode()).digest()[:4], 'big')/2**32
        def reset(s): return (0,)
        def step(s, u):
            y = u[0] ^ u[1]; s.reloj += 1
            if s.t == 'azar': y ^= s.r.random() < .15
            if s.t == 'excepciones': y ^= s.h(u) < .15
            if s.t == 'reloj': y ^= s.h(s.reloj) < .15
            if s.t == 'tabla': y = int(s.h(u) < .5)
            if s.t == 'moneda': y = int(s.r.random() < .5)
            return (int(y),)
    for t in sys.argv[2:]:
        w = M(t, 5); F = nucleo.Fachada(); F.reset, F.step = w.reset, w.step
        m = nucleo.PhiCore(semilla=5, seg=.4); m.nuevo(w.forma); m.explora(F, 200); ley = m.predictor(); f = v = p = 0; N = 300; q = random.Random(9)
        for _ in range(N):
            u = tuple(q.randint(0, 1) for _ in range(10)); z = ley.inicia(F.reset()); y = ley.predice(z, u); o = F.step(u)
            if o != y: f += 1; F.reset(); o2 = F.step(u); v += o2 == y; p += o2 == o
        b, a = intervalo(N, f, v, p, binario=True)
        print(t, '| estado:', m.estado, '| ley:', ley.texto()[:60].replace('\n', ' '), '| fallos', f, 'vuelve', v, 'repite', p, f'| mejorable [{b:.3f},{a:.3f}]', flush=True)

if __name__ == '__main__': {'exacto': exacto, 'cobertura': cobertura, 'ecos': ecos, 'phi': phi}[sys.argv[1]]()
