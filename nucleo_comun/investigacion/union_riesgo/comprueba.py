"""Comprobaciones exactas (sin sorteos) de INFORME.md. Cada bloque se guarda según sale."""
import itertools, math
from fractions import Fraction as Fr
sal = open('salida.txt', 'w')
def di(*a):
    t = ' '.join(map(str, a)); print(t, flush=True); sal.write(t + '\n'); sal.flush()
def pmf(n, p): return [math.comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)]
def cdf(k, n, p):
    if k >= n: return 1.0
    if p <= 0: return 1.0
    if p >= 1: return 0.0
    return math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)+j*math.log(p)+(n-j)*math.log1p(-p)) for j in range(k+1))
memo = {}
def u(k, n, d):
    if k >= n: return 1.0
    if (k, n, d) not in memo:
        lo, hi = k/n, 1.0
        for _ in range(60):
            p = (lo+hi)/2
            if cdf(k, n, p) > d: lo = p
            else: hi = p
        memo[k, n, d] = hi
    return memo[k, n, d]

# T1: cadena de m=2,3 pasos con respuestas binarias o ternarias; desacuerdo final dentro de la unión, y cota por debajo
mal = tot = 0
for m, q in ((2, 2), (2, 3), (3, 2), (3, 3)):
    for r in itertools.product(range(q), repeat=m+1):
        D = [r[i] != r[i+1] for i in range(m)]; tot += 1; mal += (r[0] != r[m]) > sum(D)
        mal += any((r[0] != r[m]) < D[i] - sum(D[j] for j in range(m) if j != i) for i in range(m))
di('T1 caso a caso:', tot, 'cadenas,', mal, 'violaciones')

# T3: u(suma) <= suma de u, mismos casos
mal = tot = 0; peor = 9
for d in (.01, .05, .2, .5):
    for n in (1, 2, 5, 20, 60):
        for m in (2, 3):
            for ks in itertools.combinations_with_replacement(range(min(n, 8)+1), m):
                a = u(min(sum(ks), n), n, d); b = sum(u(k, n, d/m) for k in ks); tot += 1; mal += a > min(b, 1)+1e-9; peor = min(peor, min(b, 1)/a)
di('T3 medir junto <= sumar cotas:', tot, 'casos,', mal, 'violaciones; cociente mínimo', round(peor, 4))

# T4: cobertura exacta de la cota agrupada con muestras independientes
def agr(t, m, n, d): return m*max(u(t, m*n, d), min(1, (t+1)/(m*n)))
tot = 0; peor = (0,); sin = (0,)
for d in (.05, .2):
    for m, ns, g in ((2, (2, 5, 12, 25), 25), (3, (3, 8), 10)):
        for n in ns:
            U = [agr(t, m, n, d) for t in range(m*n+1)]; V = [m*u(t, m*n, d) for t in range(m*n+1)]; P = {i: pmf(n, i/g) for i in range(g+1)}
            for e in itertools.combinations_with_replacement(range(g+1), m):
                f = [1.0]
                for i in e:
                    h = [0.0]*(len(f)+n)
                    for a, x in enumerate(f):
                        for b, y in enumerate(P[i]): h[a+b] += x*y
                    f = h
                s = sum(e)/g; tot += 1
                x = sum(p for t, p in enumerate(f) if U[t] < s-1e-9)/d; peor = max(peor, (x, d, m, n, e))
                x = sum(p for t, p in enumerate(f) if V[t] < s-1e-9)/d; sin = max(sin, (x, d, m, n, e))
di('T4 cota agrupada:', tot, 'configuraciones; peor (prob. de fallo / delta):', peor, '| sin el tope (t+1)/(mn):', sin)

# Tabla: riesgo certificado con 0 y con 3 fallos por paso
di('tabla n m fallos_por_paso | suma con delta/m | agrupada (muestras indep. de n) | directa sin solape | directa con solape total')
for n in (1000, 3000):
    for m in (2, 3, 5):
        for k in (0, 3):
            di(n, m, k, *(f'{100*x:.3f}%' for x in (m*u(k, n, .05/m), agr(m*k, m, n, .05), u(m*k, n, .05), u(k, n, .05))))
# T5: independencia frente a suma
for e, m in ((.01, 3), (.001, 3), (.01, 10), (.1, 3)): di('T5 independencia', e, m, 'suma', e*m, 'producto', round(1-(1-e)**m, 6), 'mejora relativa', round(1-(1-(1-e)**m)/(e*m), 4))
# T2 ejemplo revisión: fracciones exactas
for e0, e1, v0, v1 in ((Fr(1, 100), Fr(3, 100), Fr(0), Fr(1, 2)), (Fr(0), Fr(10, 100), Fr(0), Fr(1))):
    a, b, c, z = e1*v0, e0*v1, e1*v1, e0*v0; di('T2 revisión: base', z, 'solo comprimir', a, 'solo menos revisión', b, 'ambas', c, 'suma de aumentos', a+b-2*z, 'aumento real', c-z, 'sinergia', (e1-e0)*(v1-v0))
# WeightLab: descomposición ya publicada en la auditoría
a, b, c = map(math.log, (6.28, 420.4, 528)); di('WeightLab nats: cabeza', round(a, 3), 'cuerpo', round(b, 3), 'suma', round(a+b, 3), 'medido junto', round(c, 3), 'interacción', round(c-a-b, 3))
