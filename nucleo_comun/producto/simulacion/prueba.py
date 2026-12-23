"""Mantenimiento: cuándo medir y cuántas muestras. Datos sintéticos. Ver CRITERIO_PREVIO.md"""
import json, math, itertools, numpy as np
out = {}
def guarda(k, v): out[k] = v; json.dump(out, open('resultados.json', 'w'), indent=1, default=float); print(k, json.dumps(v, default=float), flush=True)
E10 = .10; ANYO = 8760.0

# ---------- P1 ----------
def historias(n, rng, repentina=False, carga=False):
    H = []
    for _ in range(n):
        H.append(dict(base=math.log(rng.uniform(*((.45, .5) if carga else (.2, .5)))), t0=rng.uniform(.2, 2) * ANYO, r=math.log(2) / (24 * 14 * math.exp(.8 * rng.normal())),
                      amp=rng.uniform(0, .1), fase=rng.uniform(0, 6.28), rep=repentina, carga=carga, sem=int(rng.integers(1 << 31))))
    return H
W = 2 * math.pi / (24 * 30)                       # vaivén mensual, lento
def tabla(H): return {k: np.array([h[k] for h in H]) for k in H[0]}
def nivel(h, t):                                  # logaritmo de nivel/alarma; una columna por historia
    y = h['base'] + h['amp'] * np.sin(W * t + h['fase']); q = t > h['t0']
    y = y + np.where(q, np.where(h['rep'], 3.0, h['r'] * (t - h['t0'])), 0)
    return y + np.where(h['carga'] & (((t // 24).astype(np.int64) * 7919 + h['sem']) % 10 == 0) & (t % 24 >= h['sem'] % 18) & (t % 24 < h['sem'] % 18 + 6), math.log(2.5), 0)   # un día de cada diez, 6 h de carga alta
def cruce(h):
    if h['carga'].any():                          # primera hora por encima
        t = np.arange(0, 24 * 60 + 1.)[:, None] * np.ones(len(h['r'])); m = nivel(h, t) >= 0; assert m.any(0).all(); return m.argmax(0) * 1.0
    if h['rep'].any(): return h['t0']
    paso = (h['amp'] * 2 - h['base'] + .3) / h['r'] / 4000; t = h['t0'] + np.arange(4001)[:, None] * paso; k = (nivel(h, t) >= 0).argmax(0)
    a, b = t[k - 1, np.arange(len(k))], t[k, np.arange(len(k))]
    for _ in range(40): m = (a + b) / 2; s = nivel(h, m) < 0; a, b = np.where(s, m, a), np.where(s, b, m)
    return b
def prueba(H, espera, s, fijo=None):
    """Por historia: lecturas, hora de aviso y retraso."""
    h = tabla(H); c = cruce(h); n = len(c)
    if fijo and not h['carga'].any(): k = np.ceil(c / fijo); return np.c_[k + 1, k * fijo, k * fijo - c]   # lee cada D; tras cruzar no baja
    rng = np.random.default_rng(s); t = np.zeros(n); lect = np.zeros(n); vivo = np.ones(n, bool)
    while vivo.any():
        lect += vivo; x = np.exp(nivel(h, t)) * (1 + rng.uniform(-E10, E10, n)) / (1 - E10)   # cota superior del nivel verdadero
        vivo &= ~((x >= 1) & (t >= c) | (t > c + 5000)); t = np.where(vivo, t + espera(np.log(x)), t)
    return np.c_[lect, t, t - c]
CARGA = np.array([[1, 10], [12, 8], [24, 5], [96, 3]], float)   # envíos/día, años (fabricante)
X = np.c_[np.ones(4), CARGA[:, 0]] * CARGA[:, 1:]; a, b = np.linalg.lstsq(X, np.ones(4), rcond=None)[0]   # 1/vida = a + b·n, error relativo
guarda('bateria', dict(a=a, b=b, vida_ajustada=[1 / (a + b * n) for n in CARGA[:, 0]], vida_fabricante=CARGA[:, 1].tolist()))
aj = historias(60, np.random.default_rng(1)); ex = historias(300, np.random.default_rng(2))
g = max(h['r'] + h['amp'] * W for h in aj); guarda('g', dict(g=g, duplica_en_horas=math.log(2) / g, historias_examen_mas_rapidas=sum(h['r'] + h['amp'] * W > g for h in ex)))
for D in (1., 8., 24.):
  for tope in ((24., 1e9) if D == 24 else (24.,)):
    prop = lambda y: np.minimum(tope, D + np.maximum(0, -y) / g)
    dos = lambda c: (lambda y: np.where(y <= c, min(tope, D - c / g), D))
    cs = np.log(np.linspace(.2, .98, 40)); co = [prueba(aj, dos(c), 5)[:, 0].sum() for c in cs]; c = cs[int(np.argmin(co))]
    P, R, F = prueba(ex, prop, 6), prueba(ex, dos(c), 6), prueba(ex, lambda y: D, 6, D)
    dias = lambda Z: Z[:, 1].sum() / 24; tasa = lambda Z: Z[:, 0].sum() / dias(Z)
    bs = np.random.default_rng(7); I = bs.integers(0, 300, (2000, 300)); q = P[I, 0].sum(1) / R[I, 0].sum(1)
    q_ = lambda Z: a + b * tasa(Z); tarde = lambda Z: int((Z[:, 2] > D + 1e-6).sum())
    guarda(f'P1 D={D:g} tope={tope:g}', dict(nivel_rival=math.exp(c), lecturas_dia=dict(fijo=tasa(F), dos=tasa(R), prop=tasa(P)), prop_vs_dos=P[:, 0].sum() / R[:, 0].sum(),
      ic=np.quantile(q, [.025, .975]).tolist(), carga_vs_dos=q_(P) / q_(R), carga_vs_fijo=q_(P) / q_(F), dos_vs_fijo_carga=q_(R) / q_(F), vida=dict(fijo=1 / q_(F), dos=1 / q_(R), prop=1 / q_(P)),
      tarde=dict(fijo=tarde(F), dos=tarde(R), prop=tarde(P)), peor_retraso_h=dict(dos=R[:, 2].max(), prop=P[:, 2].max())))
    if tope == 24:
      for nom, k in (('repentina', dict(repentina=True)), ('carga', dict(carga=True))):
        M = historias(100, np.random.default_rng(3), **k); r = {}
        for z, f in (('fijo', lambda y: D), ('dos', dos(c)), ('prop', prop)): Z = prueba(M, f, 8, D if z == 'fijo' else None); r[z] = dict(tarde=tarde(Z), de=100, peor_h=float(Z[:, 2].max()))
        guarda(f'P1 {nom} D={D:g}', r)

# ---------- P2 ----------
N, M, tau, alfa = 25600, 256.0, 1.0, 1e-3
def kl(p, q): return (p * math.log(p / q) if p > 0 else 0) + (1 - p) * math.log((1 - p) / (1 - q))
def sana(m, n): return m < tau and n * kl(m / M, tau / M) >= math.log(1 / alfa)
rng = np.random.default_rng(11); tt = np.arange(N) / 25600
def ruido(rms): return rng.normal(0, rms, N)
def impactos(rms, frac, periodo=None, desf=0):    # golpes: energía en pocas muestras
    x = np.zeros(N); k = max(1, int(frac * N)); i = (np.arange(desf, N, periodo) if periodo else rng.integers(0, N, k)); x[i] = 1; return np.clip(x * rms * math.sqrt(N / len(i)), -16, 16)
def rafaga(rms):                                  # todo en 50 ms
    x = np.zeros(N); s = rng.integers(0, N - 1280); x[s:s + 1280] = rng.normal(0, rms * math.sqrt(20), 1280); x = np.clip(x, -16, 16); return x * max(1, 1.001 / math.sqrt(np.mean(x ** 2)))
rho = .25; n = next(k for k in range(100, N, 20) if k * kl(rho * tau / M, tau / M) >= math.log(1 / alfa) * 1.35)   # 35 % de holgura, fijada antes
paso = N // n; res = dict(n=n, fraccion=n / N, paso_regular=paso)
casos = dict(sana_05=lambda: ruido(.5), sana_07=lambda: ruido(.7), alarma_ruido=lambda: ruido(1.05), alarma_golpes=lambda: impactos(1.02, 1 / 200), alarma_golpes_periodicos=lambda: impactos(1.02, 0, paso * 40, 1), alarma_rafaga=lambda: rafaga(1.05))
for nom, f in casos.items():
    r = dict(azar=0, tramo=0, regular=0, todo=0); T = 1000 if 'alarma' in nom else 300; gasto = 0
    for _ in range(T):
        z = f() ** 2; verdad = z.mean() >= tau; r['todo'] += int(verdad)
        s = sana(z[rng.integers(0, N, n)].mean(), n); r['azar'] += s; gasto += n if s else N
        u = rng.integers(0, N - n); r['tramo'] += sana(z[u:u + n].mean(), n); r['regular'] += sana(z[::paso][:n].mean(), n)
    res[nom] = dict(casos=T, alarma_de_verdad=r['todo'], dice_sana={k: r[k] for k in ('azar', 'tramo', 'regular')}, muestras_medias_azar=gasto / T)
guarda('P2', res)

# ---------- P3 ----------
mal = tot = 0
for n_ in (4, 5, 6):                              # certificado mínimo exacto de «media < tau», valores 0..Mx
    for Mx, ta in ((3, 1), (3, 2), (2, 1)):
        for v in itertools.product(range(Mx + 1), repeat=n_):
            if sum(v) >= ta * n_: continue
            tot += 1; bruto = min(k for k in range(n_ + 1) for A in itertools.combinations(range(n_), k) if sum(v[i] for i in A) + (n_ - k) * Mx < ta * n_)
            s = sorted(v, reverse=True)           # fórmula: dejar sin leer los u mayores
            u = max(u for u in range(n_ + 1) if sum(s[u:]) + u * Mx < ta * n_); mal += bruto != n_ - u or not (n_ - bruto) * Mx < ta * n_
guarda('P3 certificado de una medida', dict(casos=tot, desacuerdos=mal))
# El calendario se comprueba en calendario.py
