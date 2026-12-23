"""Refuta 54: cobertura del intervalo en mundos adversos (pocos contextos, fallos raros, varios simbolos) y coste total de ecos contra parejas a ciegas."""
import importlib.util, os, random, math, sys
s = importlib.util.spec_from_file_location('e', os.path.join(os.path.dirname(os.path.abspath(__file__)), '54_eco.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
r = random.Random(54); peor = {}
for binario in ((True, False) if len(sys.argv) < 2 else (False,)):
    L = []
    for _ in range(20):
        k = r.randint(1, 3); w = [r.random() for _ in range(k)]; w = [x/sum(w) for x in w]; M = []
        for _ in range(k):
            a = r.choice((0, .02, .3, .5, .7, .9, .98, 1, r.random()))
            if binario: q = [1-a]
            else: q = [r.random()**3 for _ in range(3)]; q = [(1-a)*x/sum(q) for x in q]
            M.append((a, q))
        X = sum(x*max(0, max(q)-a) for x, (a, q) in zip(w, M)); N = r.choice((12, 25, 50)); bien = 0; memo = {}
        for _ in range(200):
            f = v = p = 0
            for a, q in r.choices(M, w, k=N):
                y = r.choices(range(len(q)+1), [a]+q)[0]
                if y: f += 1; z = r.choices(range(len(q)+1), [a]+q)[0]; v += z == 0; p += z == y
            if (f, v, p) not in memo: memo[f, v, p] = e.intervalo(N, f, v, p, binario=binario)
            b, t = memo[f, v, p]; bien += b-1e-9 <= X <= t+1e-9
        L.append(bien/200)
    print('binario' if binario else '4 simbolos', '20 mundos: cobertura minima', round(min(L), 3), 'media', round(sum(L)/20, 3), 'por debajo de 0.95:', sum(x < .95 for x in L), flush=True)
for eps in (.2, .1, .05, .01):
    m = math.ceil(math.log(100)/-math.log(eps)-1e-9); c = math.ceil(math.log(100)/-math.log(1-2*eps*(1-eps)))
    print(f'ruido {eps}: observaciones TOTALES para escape 1%: ecos del fallo {m/eps+m:.0f}, parejas a ciegas {2*c}, una sola situacion repetida (ruido igual en todas) {next(n for n in range(2,9999) if (1-eps)**n+eps**n <= .01)}')
