"""Refutacion del 08: comprobaciones propias de T1 (constante), T2, T3, L4, T5, y cuanto pesa de verdad la memoria que se ahorra."""
import math, itertools as it, random, numpy as np
r = random.Random(3); lg = lambda M, n: math.log2(math.comb(M + n - 1, n))
peor = 0; mal = 0
for L in (10, 18, 30, 40):
    for n in (1, 2, 5, 20, 64, 300):
        for f in np.linspace(.02, 1, 50):
            B = f * n * L; m = max(m for m in range(L + 1) if lg(2 ** m, n) <= B); a = min(2 ** L, n * 2 ** (L - m)); t = 2 ** (B / n); peor = max(peor, a / max(n, 2 ** L / t))
            if t >= math.e * (1 + 1 / n) and m < L: mal += a > 2 * math.e * 2 ** L / (t - math.e) * (1 + 1e-9)
print('T1: formula superior incumplida', mal, '| peor cociente entre lo que deja la cicatriz y la cota inferior', round(peor, 2))
mal = 0
for _ in range(1500):                                    # T2: voraz en linea contra optimo exhaustivo, con B que baja
    k = r.randint(2, 4); Ls = [r.randint(1, 5) for _ in range(k)]; q = [r.random() + .01 for _ in range(k)]; B = r.randint(3, 10); b = []
    for i in range(k):
        b.append(Ls[i]); B = max(0, B - r.randint(0, 1))
        while sum(b) > B: j = min((j for j in range(i + 1) if b[j]), key=lambda j: q[j] * 2 ** (Ls[j] - b[j])); b[j] -= 1
        op = min(sum(q[j] * 2 ** (Ls[j] - x[j]) for j in range(i + 1)) for x in it.product(*[range(Ls[j] + 1) for j in range(i + 1)]) if sum(x) <= B); mal += sum(q[j] * 2 ** (Ls[j] - b[j]) for j in range(i + 1)) > op + 1e-9
print('T2 fallos', mal)
h = lambda x: -(x * math.log2(x) + (1 - x) * math.log2(1 - x)); a, b = 1e-9, .5
for _ in range(200): c = (a + b) / 2; a, b = (c, b) if h(c) > 12 * c else (a, c)
print('T5, L=12: un uso de cada', round(1 / a, 1))
print('memoria en juego en el experimento: 64 piezas x 18 bits =', 64 * 18 // 8, 'bytes; un millon de piezas de 40 bits =', 40 * 10 ** 6 // 8 // 10 ** 6, 'MB')
