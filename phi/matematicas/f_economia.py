"""Economia del conocimiento: proteccion, intercalacion, sumas sufijo, y las cifras de PHI-65-91 que usan esas formulas."""
import math, time
import numpy as np
rng = np.random.default_rng(6)

# --- 1. Presupuesto B y despues la referencia ---
def protegido(e, c, B, paso=1, fallo_ver=0):
    """e = coste del experimento si acierta (inf si no); trabaja en pasos indivisibles."""
    g = 0
    while g < B:
        g += paso
        if g >= e: return g + fallo_ver
    return g + fallo_ver + c
viol = [0, 0, 0]
for _ in range(50000):
    c = int(rng.integers(1, 200)); B = int(rng.integers(1, 60)); e = math.inf if rng.random() < .5 else int(rng.integers(1, 120))
    viol[0] += protegido(e, c, B) > c + B; viol[1] += protegido(e, c, B, paso=7) > c + B; viol[2] += protegido(e, c, B, fallo_ver=3) > c + B
print(f"C <= C_base+B: violaciones con pasos unitarios {viol[0]}; con pasos indivisibles de 7 {viol[1]}; si verificar cuesta 3 y no se cuenta en B {viol[2]} (de 50000)")

# --- 2. Intercalacion r:1 (r pasos de la referencia, 1 del experimento) ---
def intercala(e, c, r):
    base = exp = 0
    while True:
        for _ in range(r):
            base += 1
            if base >= c: return base + exp
        exp += 1
        if exp >= e: return base + exp
peor = {}; peor2 = {}
for r in (1, 2, 4, 8):
    for c in range(1, 120):
        for e in list(range(1, 120)) + [math.inf]:
            t = intercala(e, c, r); assert t <= c + (c - 1) // r and t <= (r + 1) * e
            peor[r] = max(peor.get(r, 0), t / c)
print("intercalacion r:1, exacto: coste <= C_base + piso((C_base-1)/r) y tambien <= (r+1)*C_exp. Peor cociente visto:", {r: round(v, 3) for r, v in peor.items()})

# --- 3. Que dicen las cifras de PHI con esa formula ---
print("\nPHI-71-73 y 74-76: ¿gano alguna vez la rama experimental?")
for nom, base, prot, prob in (("PHI-71-73 (4:1)", 71945, 89749, 300), ("PHI-74-76 (si 4:1)", 78408, 97977, 90)):
    hueco = base / 4 - (prot - base)
    print(f"  {nom}: sobrecoste {prot-base} = {(prot-base)/base:.2%} de la base; tope teorico 25 % = {base/4:.1f}; hueco {hueco:.1f} en {prob} problemas = {hueco/prob:.3f} por problema")
    print(f"     solo por redondeo (la rama experimental no gana nunca) se espera 0.375 a 0.625 por problema; aunque todo el hueco fuesen victorias, ahorrarian <= {hueco/1.25:.0f} pasos ({hueco/1.25/base:.2%})")
    h2 = base / 4 + .75 * prob - (prot - base); print(f"     si empezase el experimento, tope {base/4+.75*prob:.0f}: las victorias ahorrarian <= {h2/1.25:.0f} pasos ({h2/1.25/base:.2%})")
z = [sum(c / 4 - (c - 1) // 4 for c in rng.integers(60, 420, 300)) for _ in range(2000)]
print(f"  simulacion con 300 costes al azar y sin ninguna victoria: hueco medio {np.mean(z):.1f}, 95% [{np.percentile(z,2.5):.1f},{np.percentile(z,97.5):.1f}] (PHI: 182.2)")

print("\nRentabilidad N(S-A) > D+V")
print("  PHI-65-67: 11 problemas, ahorro 1119-556 = 563 (51.2 por problema), aprendizaje 856-556 = 300 -> rentable desde el problema", math.ceil(300 / (563 / 11)))
print("  PHI-41-42: expansiones 2790 -> 5580: S-A < 0, no hay N que lo amortice en busqueda")
a = 369695 - 322093; print(f"  PHI-79-81: ahorro {a} por 16000 peticiones ({a/369695:.1%}); aprendizaje 1528267 -> hacen falta {1528267/a*16000:,.0f} peticiones ({1528267/a:.1f} evaluaciones como esa)")
print(f"  PHI-82-84: 4167467 -> 3217644 = -{(4167467-3217644)/4167467:.2%}; aun asi, con el ahorro de PHI-79-81 harian falta {3217644/a:.0f} evaluaciones iguales")
print(f"  PHI-85-87: 256*4000 = {256*4000}; 1024000/2008 = {1024000/2008:.0f} veces menos consultas, pero 265 -> 397 ms = +{(397-265)/265:.0%} de tiempo")
print(f"  PHI-88-91: 1015333 actualizaciones; si son 256*4000 el ahorro es {1-1015333/1024000:.2%}; si son 256*8000, {1-1015333/2048000:.2%} (el documento no lo aclara)")
print(f"  PHI-92-94: 256*400 = {256*400}; 53553/249 = {53553/249:.1f} y 28993/221 = {28993/221:.1f} estrategias vivas por consulta; consultas 221 frente a 249 fijas = -{1-221/249:.1%}")

# --- 4. Sumas sufijo: exactitud y tiempo contra rivales ---
print("\nSumas sufijo C(a,b) = C_base + suma_{x>=a,y>=b} n_xy*D(x,y)")
def sufijo(x, y, w, m, base): 
    g = np.bincount(x * m + y, weights=w, minlength=m * m).reshape(m, m)
    return base + g[::-1, ::-1].cumsum(0).cumsum(1)[::-1, ::-1]
def ingenuo_py(x, y, w, m, base):
    X, Y, W = x.tolist(), y.tolist(), w.tolist()
    return np.array([[base + sum(ww for xx, yy, ww in zip(X, Y, W) if xx >= a and yy >= b) for b in range(m)] for a in range(m)])
def vectorizado(x, y, w, m, base): return np.array([[base + w[(x >= a) & (y >= b)].sum() for b in range(m)] for a in range(m)])
def matricial(x, y, w, m, base):       # dos productos de matrices, sin sumas acumuladas
    r = np.arange(m)[:, None]; return base + ((x >= r) * w) @ (y >= r).T
def sufijo_py(x, y, w, m, base):
    S = [[0] * (m + 1) for _ in range(m + 1)]
    for xx, yy, ww in zip(x.tolist(), y.tolist(), w.tolist()): S[xx][yy] += ww
    for i in range(m - 1, -1, -1):
        for j in range(m - 1, -1, -1): S[i][j] += S[i + 1][j] + S[i][j + 1] - S[i + 1][j + 1]
    return base + np.array(S)[:m, :m]
F = {"ingenuo Python O(NK)": ingenuo_py, "vectorizado O(NK)": vectorizado, "producto de matrices O(NK)": matricial, "sufijo Python": sufijo_py, "sufijo numpy": sufijo}
for N in (4000, 64000):
    m = 16; x, y = rng.integers(0, m, (2, N)); w = rng.integers(-50, 50, N); T = {k: [] for k in F}; ref = vectorizado(x, y, w, m, 1000)
    for rep in range(9):
        for k in rng.permutation(list(F)):
            if "ingenuo" in k and (rep > 1 or N > 4000): continue
            t = time.perf_counter(); s = F[k](x, y, w, m, 1000); T[k].append(time.perf_counter() - t); assert (s == ref).all()
    print(f"  N={N}, K=256:", "; ".join(f"{k} {np.median(v)*1e3:.3f} ms" for k, v in T.items() if v))

# --- 5. Con una cache con estado la suma por celdas ya no vale ---
def cache(seq, admite, cap):
    c = []; coste = 0
    for it in seq:
        if it in c: c.remove(it); c.append(it)
        else:
            coste += 1
            if it in admite:
                if len(c) == cap: c.pop(0)
                c.append(it)
    return coste
seq = [0, 1, 2] * 8; base = cache(seq, set(), 2); solo = {i: base - cache(seq, {i}, 2) for i in range(3)}
print(f"  cache de 2 huecos, secuencia 012 repetida: sin guardar {base} fallos; guardar solo i ahorra {solo}; la formula aditiva predice {base-sum(solo.values())} fallos al guardar los tres, la realidad son {cache(seq, {0,1,2}, 2)}")
