"""Apartado 3, 'Dinamica, incertidumbre y geometria'."""
import itertools, math
import numpy as np
rng = np.random.default_rng(7)

# --- 1. Myhill-Nerode y equivalencia sin oraculo ---
def distingue(A, B):                  # palabra mas corta que separa dos automatas (delta, salida)
    vis = {(0, 0)}; fr = [(0, 0)]; L = 0
    while fr:
        if any(A[1][a] != B[1][b] for a, b in fr): return L
        fr = [z for z in {(A[0][a][s], B[0][b][s]) for a, b in fr for s in (0, 1)} if z not in vis]; vis |= set(fr); L += 1
    return None
def az(n): return [[int(v) for v in r] for r in rng.integers(0, n, (n, 2))], [int(v) for v in rng.integers(0, 2, n)]
mx = {}
for n in (2, 3, 4):
    mx[n] = max((L for L in (distingue(az(n), az(n)) for _ in range(40000)) if L is not None))
print("dos automatas de n estados que difieren se separan con una palabra de longitud <= 2n-2: maximo visto", mx, "cota", {n: 2 * n - 2 for n in mx})
for L in (3, 6, 10):                  # contador que solo se delata en longitud L
    A = ([[min(i + 1, L)] * 2 for i in range(L + 1)], [0] * (L + 1)); B = (A[0], [0] * L + [1]); assert distingue(A, B) == L
print("sin cota de estados: para cada L hay dos automatas iguales en todas las palabras de longitud < L y distintos en L (comprobado L=3,6,10)")

# --- 2. BIC con error cero ---
def bic_elige(X, y, forma, sigma=None):
    N = len(y); mejor = None
    for k in range(1, X.shape[1] + 1):
        for ids in itertools.combinations(range(X.shape[1]), k):
            w = np.linalg.lstsq(X[:, ids], y, rcond=None)[0]; mse = float(np.mean((X[:, ids] @ w - y) ** 2))
            if forma == "crudo": s = (N * math.log(mse) if mse > 0 else -math.inf) + k * math.log(N)
            elif forma == "suelo": s = N * math.log(max(mse, (1e-12 * np.std(y)) ** 2)) + k * math.log(N)
            elif forma == "sigma": s = N * mse / sigma ** 2 + k * math.log(N)
            if mejor is None or s < mejor[0]: mejor = (s, ids, mse)
    return mejor
def datos(ruido, N=200):
    x, z = rng.uniform(-1, 1, (2, N)); X = np.column_stack([x, z, x * z, x ** 2, z ** 2, x ** 3]); return X, 0.7 * x - 0.3 * x * z + ruido * rng.normal(size=N)
T = 300
for ruido in (0.0, 1e-3):
    formas = ("crudo", "suelo") + (("sigma",) if ruido else ()); r = {f: [0, 0, 0] for f in formas}
    for _ in range(T):                # los MISMOS datos para las tres formas
        X, y = datos(ruido)
        for f in formas:
            ids = bic_elige(X, y, f, ruido)[1]; r[f][0] += ids == (0, 2); r[f][1] += set(ids) > {0, 2}; r[f][2] += not set(ids) >= {0, 2}
    for f in formas: print(f"BIC '{f}', ruido {ruido:g}: acierta {r[f][0]}/{T}, terminos de mas {r[f][1]}, faltan {r[f][2]}")
x = np.array([1., 2., 3., 4.]); print("BIC con error exactamente cero: N*log(0) =", len(x) * np.log(np.mean((x - x) ** 2)), "para todo modelo que contenga al verdadero: empate a -infinito, k deja de contar")

# --- 3. OMP: falla con terminos parecidos ---
def omp(X, y, k):
    R = y.copy(); S = []; Xn = X / np.linalg.norm(X, axis=0)
    for _ in range(k):
        c = abs(Xn.T @ R); c[S] = -1; S.append(int(np.argmax(c))); w = np.linalg.lstsq(X[:, S], y, rcond=None)[0]; R = y - X[:, S] @ w
    return tuple(sorted(S))
def exh(X, y, k): return min(itertools.combinations(range(X.shape[1]), k), key=lambda i: np.linalg.norm(y - X[:, i] @ np.linalg.lstsq(X[:, i], y, rcond=None)[0]))
a, b = np.eye(4)[0], np.eye(4)[1]; Xc = np.column_stack([a, b, (a + b) / math.sqrt(2) + .01 * np.eye(4)[2]])
print("OMP, contraejemplo exacto y=a+b con un tercer termino casi igual a a+b: elige", omp(Xc, a + b, 2), "; la busqueda exhaustiva", exh(Xc, a + b, 2))
for amp in (0.3, 1.0, 3.0):
    o = e = 0
    for _ in range(300):
        x, z = rng.uniform(-amp, amp, (2, 120)); X = np.column_stack([x, z, np.sin(x), x ** 3, x ** 2, z ** 2, x * z, z ** 3, np.sin(z)]); S = tuple(sorted(rng.choice(9, 2, replace=False).tolist()))
        y = X[:, S] @ rng.choice([-1, 1], 2) + 0; o += omp(X, y, 2) == S; e += exh(X, y, 2) == S
    print(f"  biblioteca de 9 terminos con x, sen x, x^3; amplitud {amp}: OMP acierta {o}/300, exhaustiva {e}/300 (sin ruido, k=2 dado)")

# --- 4. Dependencia funcional y derivada ---
print("derivada cero y sin embargo depende:")
xs = np.concatenate([np.linspace(-2, -1, 50), np.linspace(1, 2, 50)]); f = (xs > 0).astype(float)
der = [(f[i + 1] - f[i]) for i in range(99) if xs[i + 1] - xs[i] < .5]; print("  dominio en dos trozos, f=0 si x<0, 1 si x>0: derivada maxima", max(map(abs, der)), "valores", sorted(set(f.tolist())))
def g(x, y): return x * x if x > 0 and y > 0 else 0.0     # dominio: plano menos el corte {x>=0, y=0}
P = [(x, y) for x in np.linspace(-1, 1, 21) for y in np.linspace(-1, 1, 20)]
print("  dominio CONEXO con un corte (plano sin {x>=0,y=0}), g=x^2 si x>0,y>0 y 0 si no: |dg/dy| max", max(abs(g(x, y + 1e-6) - g(x, y - 1e-6)) for x, y in P), " pero g(0.5,0.5)=", g(.5, .5), " g(0.5,-0.5)=", g(.5, -.5))
print("  modulo 5, x^5 tiene derivada formal 5x^4 = 0 y es la funcion", [x ** 5 % 5 for x in range(5)])
x1 = rng.uniform(-1, 1, 500); x2 = x1 ** 2; X = np.column_stack([x1, x2, x1 ** 2]); print("  datos sobre una curva x2=x1^2: rango de [x1,x2,x1^2] =", np.linalg.matrix_rank(X), "-> f=x2 y f=x1^2 no se distinguen sin intervenir")

# --- 5. Variable oculta z' = c x (+ d z) y retardo ---
def simula(a, b, c, d, z0, n=1500, amp=.3):
    u = rng.normal(0, amp, n); x = np.zeros(n + 1); z = np.zeros(n + 1); z[0] = z0; x[0] = .1
    for t in range(n): x[t + 1] = a * x[t] + z[t] + b * math.sin(x[t]) + u[t]; z[t + 1] = c * x[t] + d * z[t]
    return x, z, u
x, z, u = simula(.4, .2, .15, 0, 0.5); t = np.arange(1500); r = x[t[1:] + 1] - (.4 * x[t[1:]] + .15 * x[t[1:] - 1] + .2 * np.sin(x[t[1:]]) + u[t[1:]])
print(f"z'=cx: residuo del modelo con un retardo, t>=1: {abs(r).max():.1e}; en t=0 hace falta z0 (error {abs(x[1]-(.4*x[0]+.2*math.sin(x[0])+u[0])):.2f})")
A = simula(.4, .2, .15, 0, 0); print("escala no identificable: con x'=..+g z, z'=c x solo se ve el producto g*c (g=1,c=.15 y g=3,c=.05 dan la misma x)")
for d in (0.0, 0.3, 0.6, 0.9):
    x, z, u = simula(.4, .2, .15 * (1 - d), d, 0); T0 = np.arange(12, 1500); y = x[T0 + 1] - u[T0]; fila = []
    for L in (1, 2, 4, 8):
        X = np.column_stack([x[T0], np.sin(x[T0])] + [x[T0 - i] for i in range(1, L + 1)]); w = np.linalg.lstsq(X, y, rcond=None)[0]; fila.append(f"{L} ret. {np.sqrt(np.mean((X @ w - y) ** 2)):.1e}")
    X = np.column_stack([x[T0], np.sin(x[T0]), x[T0 - 1], np.sin(x[T0 - 1]), u[T0 - 1]]); w = np.linalg.lstsq(X, y, rcond=None)[0]
    print(f"  z'=cx+{d}z: RMSE con " + ", ".join(fila) + f" | un retardo de x, sen x y u: {np.sqrt(np.mean((X @ w - y) ** 2)):.1e}")

# --- 6. Seno frente a cubica ---
print("seno frente a x - x^3/6, y frente a la mejor a*x+b*x^3 ajustada; datos necesarios para separarlos con ruido s (3 sigmas):")
for A in (.1, .3, 1., 2., 3.):
    x = np.linspace(-A, A, 2001); X = np.column_stack([x, x ** 3]); e = np.sin(x) - X @ np.linalg.lstsq(X, np.sin(x), rcond=None)[0]; r = np.sqrt(np.mean(e ** 2))
    print(f"  |x|<={A}: |sen - Taylor| max {abs(np.sin(x)-x+x**3/6).max():.1e} (cota A^5/120 = {A**5/120:.1e}); mejor cubica RMSE {r:.1e}; N con s=1e-3: {math.ceil(9e-6/r**2):,}; eligiendo solo el punto de mayor desacuerdo: {math.ceil(9e-6/abs(e).max()**2):,}")

# --- 7. Henon y campo ---
x, y = .1, .1; h = [x]; 
for _ in range(3000): x, y = 1 - 1.4 * x * x + y, .3 * x; h.append(x)
h = np.array(h); print(f"Henon: x(t+1)=1-1.4x^2+0.3x(t-1) coincide con el mapa de dos variables, error {abs(h[2:]-(1-1.4*h[1:-1]**2+.3*h[:-2])).max():.1e}, |x|<={abs(h).max():.2f}")
def campo(u): return .78 * u + .15 * np.roll(u, 1) + .15 * np.roll(u, -1) - .08 * u * u
for nom, lo, hi in (("[0,1]", 0, 1), ("[-0.5,0.5]", -.5, .5), ("[-1,1]", -1, 1), ("[-2,2]", -2, 2)):
    esc = uno = 0
    for _ in range(300):
        u = rng.uniform(lo, hi, 32)
        for _ in range(600):
            u = campo(u)
            if abs(u).max() > 1e3: esc += 1; break
        else: uno += abs(u - 1).max() < 1e-3
    print(f"campo de 32 nodos, inicio al azar en {nom}: acaba en u=1 {uno}/300, se escapa a -infinito {esc}/300")
