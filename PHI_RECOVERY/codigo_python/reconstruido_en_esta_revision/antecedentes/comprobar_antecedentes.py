"""Tres comprobaciones pequenas atadas a la bibliografia. Codigo propio, no es el original.
uso: python -I comprobar_antecedentes.py circuitos|seno|cotas
A) circuitos: GL(n,2) por anchura, frente a la tabla publicada (arXiv 2503.01467) y frente a Gauss.
B) seno: cuantos experimentos separan b*sin(x) de a*x+c*x^3 segun como se eligen (diseno T-optimo).
C) cotas: poda por cotas sobre diferencias frente a cotas separadas y frente al minimo posible (LP)."""
import sys, json, os, itertools, time
from collections import deque
import numpy as np
np.seterr(all='ignore')   # avisos falsos de matmul en macOS; los valores se comprueban aparte

# ---------------------------------------------------------------- A
def esferas(n):
    raiz = tuple(1 << i for i in range(n))
    ops = [(i, j) for i in range(n) for j in range(n) if i != j]
    dist = {raiz: 0}; q = deque([raiz]); trans = 0
    while q:
        a = q.popleft()
        for i, j in ops:
            trans += 1
            b = list(a); b[i] ^= b[j]; b = tuple(b)
            if b not in dist: dist[b] = dist[a] + 1; q.append(b)
    return dist, trans

def gauss(a, n, modo):
    """XOR de Gauss-Jordan. modo 'suma': pivote nulo se arregla con 1 XOR; 'swap': intercambio = 3 XOR."""
    a = list(a); c = 0
    for k in range(n):
        if not a[k] >> k & 1:
            j = next(j for j in range(k + 1, n) if a[j] >> k & 1)
            if modo == 'suma': a[k] ^= a[j]; c += 1
            else: a[k], a[j] = a[j], a[k]; c += 3
        for j in range(n):
            if j != k and a[j] >> k & 1: a[j] ^= a[k]; c += 1
    assert a == [1 << i for i in range(n)]
    return c

def circuitos():
    out = {}
    for n in (3, 4):
        dist, trans = esferas(n)
        cuenta = np.bincount(list(dist.values())).tolist()
        out[n] = dict(matrices=len(dist), por_distancia=cuenta, suma_optima=sum(dist.values()),
                      maximo=max(dist.values()), formula_3_n_menos_1=3 * (n - 1), transiciones=trans,
                      publicado_f1=n * n - n, publicado_f2=(n**4 - 5 * n * n + 4 * n) // 2 if n >= 4 else None,
                      gauss_suma=sum(gauss(a, n, 'suma') for a in dist),
                      gauss_swap=sum(gauss(a, n, 'swap') for a in dist))
    out['extra'] = extra_circuitos()
    return out

def bola(n, radio):
    """matrices n x n a distancia <= radio de la identidad (cuenta directa)"""
    raiz = tuple(1 << i for i in range(n)); vistos = {raiz}; capa = [raiz]; out = [1]
    for _ in range(radio):
        sig = []
        for a in capa:
            for i in range(n):
                for j in range(n):
                    if i != j:
                        b = list(a); b[i] ^= b[j]; b = tuple(b)
                        if b not in vistos: vistos.add(b); sig.append(b)
        capa = sig; out.append(len(sig))
    return out

def extra_circuitos():
    f = [lambda n: 1, lambda n: n*n - n, lambda n: (n**4 - 5*n*n + 4*n)//2,
         lambda n: (n**6 + 3*n**5 - 9*n**4 - 63*n**3 + 179*n*n - 111*n)//6]
    b8 = bola(8, 3); gl8 = 1
    for k in range(8): gl8 *= 2**8 - 2**k
    alcance = sum(56**d for d in range(11))
    return dict(bola_8bits_radio3=b8, total=sum(b8), formula_publicada=[g(8) for g in f], total_formula=sum(g(8) for g in f),
                orden_GL8=gl8, fraccion_maxima_a_distancia_10_o_menos=alcance / gl8,
                pares_columnas_4bits=15*14, proyecciones_4bits=6, pares_columnas_5bits=31*30, diez_proyecciones_5bits=10*31*30)

# ---------------------------------------------------------------- B
FORM = dict(seno=np.sin, cubica=lambda x: x**3, racional=lambda x: x / (1 + x * x / 6))

def T_diseno(x, w, verdad, rival, b):
    """min sobre parametros del rival de la media ponderada de (b*g_verdad - rival)^2"""
    y = b * FORM[verdad](x); F = np.column_stack([x, FORM[rival](x)]); s = np.sqrt(w)
    t = np.linalg.lstsq(F * s[:, None], y * s, rcond=None)[0]
    return float(np.sum(w * (y - F @ t)**2))

def T_optimo(A, verdad, rival, b):
    """dualidad de Atkinson-Fedorov: el mejor diseno vale (error de la mejor aproximacion uniforme)^2"""
    from scipy.optimize import linprog
    x = np.linspace(0, A, 801)[1:]; y = b * FORM[verdad](x); F = np.column_stack([x, FORM[rival](x)])
    esc = np.abs(y).max(); y = y / esc
    r = linprog([0, 0, 1], A_ub=np.vstack([np.c_[F, -np.ones(len(x))], np.c_[-F, -np.ones(len(x))]]),
                b_ub=np.r_[y, -y], bounds=[(None, None), (None, None), (0, None)], method='highs')
    e = r.x[2]; peso = -r.ineqlin.marginals; m = peso[:len(x)] + peso[len(x):]
    act = m > 1e-9
    return (e * esc)**2, x[act], m[act] / m[act].sum()

def seno():
    b, sigma = .2, .01; z = (1.645 + 1.645)**2      # 5 % de error en cada sentido, prueba con sigma conocida
    N = lambda T: None if T < 1e-16 else int(np.ceil(z * sigma**2 / T))
    out = dict(b=b, sigma=sigma, tabla=[])
    gx, gw = np.polynomial.hermite_e.hermegauss(60); gw = gw / gw.sum()
    for A in (.5, 1., 2., 3.):
        u = np.linspace(-A, A, 2001); wu = np.ones_like(u) / len(u)
        for rival in ('cubica', 'racional'):
            To, xs, ws = T_optimo(A, 'seno', rival, b)
            fila = dict(limite=A, rival=rival,
                pasivo_normal_0_3=N(T_diseno(gx * .3, gw, 'seno', rival, b)),
                solo_extremos=N(T_diseno(np.array([-A, A]), np.array([.5, .5]), 'seno', rival, b)),
                azar_uniforme=N(T_diseno(u, wu, 'seno', rival, b)), t_optimo=N(To),
                puntos_optimos=[round(float(v), 3) for v in xs], pesos=[round(float(v), 3) for v in ws])
            out['tabla'].append(fila)
    # simulacion de comprobacion: acierta el modelo con menor residuo?
    rng = np.random.default_rng(154); sim = []
    for A, n in ((2., 40), (3., 12)):
        _, xs, ws = T_optimo(A, 'seno', 'cubica', b)
        for modo in ('pasivo', 'extremos', 'azar', 't_optimo'):
            ok = 0; R = 4000
            for _ in range(R):
                verdad = 'seno' if rng.random() < .5 else 'cubica'
                x = dict(pasivo=lambda: rng.normal(0, .3, n), extremos=lambda: A * rng.choice([-1, 1], n),
                         azar=lambda: rng.uniform(-A, A, n),
                         t_optimo=lambda: rng.permutation(np.resize(np.repeat(xs, np.maximum(1, np.round(ws * n).astype(int))), n)))[modo]()
                y = b * (np.sin(x) if verdad == 'seno' else x - x**3 / 6) + rng.normal(0, sigma, n)
                rs = {}
                for m in ('seno', 'cubica'):
                    F = np.column_stack([x, FORM[m](x)]); t = np.linalg.lstsq(F, y, rcond=None)[0]
                    rs[m] = np.sum((y - F @ t)**2)
                d = rs['seno'] - rs['cubica']
                ok += .5 if abs(d) < 1e-12 else (('seno' if d < 0 else 'cubica') == verdad)
            sim.append(dict(limite=A, experimentos=n, modo=modo, acierto=round(ok / R, 3)))
    out['simulacion'] = sim
    return out

# ---------------------------------------------------------------- C
def caso(seed, senal, K=256, N=400, B=10):
    rng = np.random.default_rng(seed); m = 16
    x, y = rng.integers(0, m, (2, N))
    a = np.array([(x >= p) & (y >= q) for p in range(m) for q in range(m)]).astype(np.int64)
    d = np.clip(np.round(senal * (7.5 - (x + y) / 2) / 7.5 * B + rng.normal(0, 4, N)), -B, B).astype(np.int64)
    return a, d, B                                    # C_i = suma a_ik d_k ; |d_k| <= B conocido

def separadas(a, d, B):
    vivo = np.ones(len(a), bool); S = np.zeros(len(a), int); R = a.sum(1) * B; q = act = 0
    for k in range(len(d)):
        q += 1; act += int(vivo.sum()); S += a[:, k] * d[k]; R -= a[:, k] * B
        j = np.flatnonzero(vivo)[np.argmin((S + R)[vivo])]
        muere = vivo & (S - R >= S[j] + R[j]); muere[j] = False; vivo &= ~muere
        if vivo.sum() == 1: break
    return q, act, S, vivo

def diferencias(a, d, B, adaptativo):
    K, N = a.shape; v = np.arange(K); S = np.zeros(K, int); q = act = 0; libre = np.ones(N, bool)
    H = (a[:, None, :] != a[None, :, :]).sum(2)       # discrepancias aun no observadas
    while len(v) > 1:
        u = a[v].sum(0); reparto = np.where(libre, u * (len(v) - u), 0)
        if reparto.max() == 0: break                  # empate exacto entre los que quedan
        k = int(np.argmax(reparto)) if adaptativo else int(np.flatnonzero(reparto)[0])
        libre[k] = False; q += 1; act += len(v); S += a[:, k] * d[k]
        H -= (a[:, k][:, None] != a[:, k][None, :])
        L = S[v][:, None] - S[v][None, :] - B * H[np.ix_(v, v)]   # L[i,j]>=0: i no mejora a j
        np.fill_diagonal(L, -1); muere = np.zeros(len(v), bool)
        for i in np.argsort(-S[v]):
            muere[i] = bool(np.any((L[i] >= 0) & ~muere))
        v = v[~muere]
    vivo = np.zeros(K, bool); vivo[v] = True
    return q, act, S, vivo

def minimo_lp(a, d, B):
    """cota inferior a las consultas de CUALQUIER metodo que certifique al ganador con |d|<=B (relajacion lineal)"""
    from scipy.optimize import linprog
    C = a @ d; w = int(np.argmin(C)); dif = a - a[w]; g = dif * d + np.abs(dif) * B; tot = np.abs(dif).sum(1) * B
    ok = tot > 0
    r = linprog(np.ones(len(d)), A_ub=-g[ok], b_ub=-tot[ok], bounds=(0, 1), method='highs')
    return int(np.ceil(r.fun - 1e-7))

def cotas():
    out = []
    for senal in (1., .3):
        reg = {k: [] for k in ('separadas', 'dif_fija', 'dif_adapt', 'minimo_lp')}; acts = {k: [] for k in reg}; t = {k: [] for k in ('todo', 'separadas', 'dif_adapt')}
        for s in range(12):
            a, d, B = caso(s, senal); C = a @ d
            for nom, f in (('separadas', lambda: separadas(a, d, B)), ('dif_fija', lambda: diferencias(a, d, B, False)), ('dif_adapt', lambda: diferencias(a, d, B, True))):
                q, act, S, vivo = f(); assert C[vivo].min() == C.min() and C[vivo].max() == C.min()
                reg[nom].append(q); acts[nom].append(act)
            reg['minimo_lp'].append(minimo_lp(a, d, B))
            if s < 5:
                for _ in range(3):                    # tiempos intercalados
                    for nom, f in (('todo', lambda: int(np.argmin(a @ d))), ('separadas', lambda: separadas(a, d, B)), ('dif_adapt', lambda: diferencias(a, d, B, True))):
                        z = time.perf_counter(); f(); t[nom].append((time.perf_counter() - z) * 1e3)
        out.append(dict(senal=senal, casos=12, estrategias=256, problemas=400,
                        consultas_mediana={k: float(np.median(v)) for k, v in reg.items()},
                        consultas_rango={k: [int(min(v)), int(max(v))] for k, v in reg.items()},
                        actualizaciones_mediana={k: float(np.median(v)) for k, v in acts.items() if v},
                        ms_mediana={k: round(float(np.median(v)), 3) for k, v in t.items()}))
    return out

if __name__ == '__main__':
    que = sys.argv[1]; t0 = time.perf_counter(); r = dict(circuitos=circuitos, seno=seno, cotas=cotas)[que]()
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'resultado_{que}.json')
    json.dump(r, open(f, 'w'), indent=1); print(json.dumps(r, indent=1)); print('segundos', round(time.perf_counter() - t0, 2))
