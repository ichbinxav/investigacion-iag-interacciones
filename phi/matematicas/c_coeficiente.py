"""Localizar un coeficiente binario cambiado: f(x)=<a,x> mod 2, a conocido, a' = a xor e_j (o sin cambio).
La respuesta menos lo esperado es <a xor a', x>: es decodificacion por sindrome (codigo de Hamming)."""
import itertools, math
import numpy as np
techo = lambda v: next(c for c in range(200) if 2 ** c >= v)
rng = np.random.default_rng(2)

def hamming(n):                      # columnas = 1..n en binario; sindrome 0 = nada ha cambiado
    m = techo(n + 1); return m, np.arange(1, n + 1)
def secded(n):                       # columnas distintas de peso impar: ademas DETECTA cualquier doble cambio
    m = 1 + techo(n); cols = [c for c in range(1, 2 ** m) if bin(c).count("1") % 2][:n]
    return m, np.array(cols)

# 1) correcto y optimo, exhaustivo, usando de verdad las consultas x (no solo el sindrome)
for n in range(1, 41):
    m, col = hamming(n); X = np.array([[c >> i & 1 for c in col] for i in range(m)])
    a = rng.integers(0, 2, n)
    for j in range(-1, n):
        b = a.copy()
        if j >= 0: b[j] ^= 1
        s = (X @ b + X @ a) % 2; s = int(s @ (1 << np.arange(m)))
        assert (s == 0) == (j < 0) and (j < 0 or col[j] == s)
    assert 2 ** (m - 1) < n + 1      # con una consulta menos no caben n+1 casos
print("n=1..40: con techo(log2(n+1)) consultas se distinguen los n+1 casos, INCLUIDO 'no ha cambiado nada'; con una menos no caben")
print("si se SABE que cambio exactamente uno bastan techo(log2 n); solo ahorra cuando n es potencia de 2:",
      [n for n in range(1, 200) if techo(n) < techo(n + 1)])

# 2) minimo por fuerza bruta en casos pequenos (no adaptativo)
for n in range(1, 6):
    for m in range(0, 5):
        if any(len({0, *cs}) == n + 1 for cs in itertools.product(range(2 ** m), repeat=n)): break
    print(f"  n={n}: minimo exhaustivo {m}, formula {techo(n+1)}")

# 3) si cambian dos
print("\n n | consultas | doble cambio: arreglo EQUIVOCADO sin aviso | detectado | consultas con aviso garantizado | cota para corregir dos | reaprender")
for n in (7, 8, 15, 16, 31, 32, 63, 64, 100, 127, 128, 1000):
    m, col = hamming(n); mal = tot = 0
    for i in range(n):
        s = col[i] ^ col[i + 1:]; mal += int(((s >= 1) & (s <= n)).sum()); tot += len(s)
    m2, c2 = secded(n); imp = set(c2.tolist())
    if n <= 128:
        for i in range(n):
            s = c2[i] ^ c2[i + 1:]; assert (s != 0).all() and not any(int(z) in imp for z in s)
    print(f"{n:4d} | {m:2d} | {mal/tot:6.1%} | {1-mal/tot:6.1%} | {m2:2d} | {techo(1+n+n*(n-1)//2):2d} | {n}")

# 4) tres cambios con SECDED y comprobacion al azar
for n in (64, 100):
    m2, c2 = secded(n); imp = set(c2.tolist()); mal = 0; N = 20000; pasa = np.zeros(4)
    for _ in range(N):
        i, j, k = rng.choice(n, 3, replace=False); s = int(c2[i] ^ c2[j] ^ c2[k]); mal += s in imp
    print(f"n={n}, tres cambios con SECDED ({m2} consultas): arreglo equivocado sin aviso {mal/N:.1%}; cada comprobacion al azar extra lo divide por 2")

# 5) entradas al azar en vez de libres: consultas hasta que quede un solo caso
for n in (64, 1000):
    r = []
    for _ in range(3000):
        j = rng.integers(0, n + 1); viv = np.ones(n + 1, bool); c = 0
        while viv.sum() > 1:
            x = rng.integers(0, 2, n + 1); x[n] = 0; viv &= x == x[j]; c += 1
        r.append(c)
    print(f"n={n}: entradas al azar, media {np.mean(r):.2f}, p95 {np.percentile(r,95):.0f}, frente a {techo(n+1)} eligiendo")
