"""61: la ley de la duda. P(habra otro salto | datos) entre d y 2d, con d = 1 - peso de la ley vigente.
Uso: 61_duda.py exacto | mundos semilla0 cuantos ruido honrado(1/0) | cuando semilla0 cuantos ruido honrado | aprende semilla0 cuantos ruido"""
import sys, os, math, importlib.util
import numpy as np
s = importlib.util.spec_from_file_location('s61', os.path.join(os.path.dirname(os.path.abspath(__file__)), '61_saltos.py')); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
def exacto():
    "monedas: K leyes Bernoulli, prior cualquiera, pasado cualquiera. P(salto) exacta por programacion dinamica (hasta H pasos)"
    r = np.random.default_rng(6161); H = 400; peor = [9, 0]; mal = 0; tot = 0
    for _ in range(150):
        K = int(r.integers(2, 5)); q = np.sort(r.uniform(.05, .95, K))
        if np.diff(q).min() < .12: continue
        w = r.dirichlet(np.ones(K)); n = int(r.integers(0, 12)); a = int(r.integers(0, n + 1)); lw = np.log(w) + a * np.log(q) + (n - a) * np.log(1 - q); c = int(lw.argmax()); p = np.exp(lw - lw.max()); p /= p.sum(); d = 1 - p[c]
        # c sigue vigente mientras ones i en paso h cumpla lw_k <= lw_c para todo k
        vivo = np.zeros((K, H + 2)); vivo[:, 0] = 1; i = np.arange(H + 2)
        for h in range(1, H + 1):
            z = vivo * (1 - q)[:, None]; z[:, 1:] += vivo[:, :-1] * q[:, None]
            X = lw[:, None] + i * np.log(q)[:, None] + np.maximum(h - i, 0) * np.log(1 - q)[:, None]; z[:, (X > X[c] + 1e-12).any(0) | (i > h)] = 0; vivo = z
            if h % 50 == 0 and (p * vivo.sum(1))[np.arange(K) != c].sum() < 1e-9: break
        P = 1 - (p * vivo.sum(1)).sum(); resto = (p * vivo.sum(1))[np.arange(K) != c].sum(); tot += 1; mal += not (d - 1e-9 <= P + resto and P <= 2 * d + 1e-9); peor = [min(peor[0], P / d), max(peor[1], P / d)]
    print('exacto: casos', tot, 'fuera de [d,2d]', mal, '| P/d minimo y maximo', np.round(peor, 3))
def prepara(q):
    L = M.lenguaje(); b = L * 3 * math.log(2); k = math.log((1 - q) / q); f = np.arange(65536)
    return L, b, np.array([[k * ((f >> x & 1) != y) for y in (0, 1)] for x in range(16)])
def corre(s0, W, q, honrado, cuando):
    L, b, C = prepara(q); pi = np.exp(-b); print('Kraft de una formula por funcion', round(pi.sum(), 3)); pi /= pi.sum(); H = 60 if cuando else 400; R = []; med = np.flatnonzero((L >= 5) & (L <= 9))
    for w in range(W):
        r = np.random.default_rng([616, s0 + w]); g = int(r.choice(65536, p=pi)) if honrado else int(r.choice(med)); S = b.copy(); c = int(S.argmin()); J = []; reg = []
        for n in range(1, H + 1):
            x = int(r.integers(16)); S += C[x][(g >> x & 1) ^ int(r.random() < q)]; j = int(S.argmin())
            if S[j] < S[c] - 1e-9: c = j; J.append(n)
            if n in ((10, 25) if cuando else (10, 25, 50, 100)):
                p = np.exp(S[c] - S); d = 1 - 1 / p.sum(); F = 9 * 3 * math.log(2) + 1e-9; vis = b <= F
                U = max(0., 1 - np.exp(-b[vis]).sum()) * math.exp(S[c]); Z = p[vis].sum(); dF = 1 - 1 / (Z + U); sim = ps = 0.   # cota con frontera de 9 fichas
                if cuando:
                    top = np.argpartition(S, 800)[:800]; T = []; pt = p[top] / p[top].sum(); ic = np.flatnonzero(top == c)[0]
                    for _ in range(60):
                        gg = int(top[r.choice(800, p=pt)]); xs = r.integers(0, 16, n); ys = (gg >> xs & 1) ^ (r.random(n) < q); D = (C[xs, ys][:, top]).cumsum(0) + S[top]; hay = (D < D[:, [ic]] - 1e-9).any(1); T.append(n + 1 + hay.argmax() if hay.any() else 1e9)
                    ps = np.mean(np.array(T) < 1e9); tt = [t for t in T if t < 1e9]; sim = np.median(tt) if tt else 1.4 * n
                reg.append((n, d, dF, ps, sim, c == g))
        for t in reg: f = [x for x in J if x > t[0]]; R.append(t + (f[0] if f else 1e9, w))
    R = np.array(R, float)
    for n in np.unique(R[:, 0]):
        Z = R[R[:, 0] == n]; Y = Z[:, 6] < 1e9
        if cuando:
            V = Z[:, 6] <= 2 * n; br = (V.sum() - V) / (len(V) - 1); B = lambda p: np.mean((p - V) ** 2); T = Z[V]; e = [np.median(np.abs(np.log(p / T[:, 6]))) for p in (T[:, 4], np.array([np.median(np.delete(T[:, 6], i)) for i in range(len(T))]))]
            print(f'n={n:.0f} ventana (n,2n]: frec {V.mean():.2f} | Brier simulada {B(Z[:,3]):.3f}, duda sola {B(Z[:,1]):.3f}, frecuencia base {B(br):.3f} | cuando ({V.sum()} saltos): error |ln| simulada {e[0]:.3f}, mediana de otros mundos {e[1]:.3f}')
        else:
            br = (Y.sum() - Y) / (len(Y) - 1); print(f'n={n:.0f}: hubo salto {Y.mean():.2f}, ley vigente cierta {Z[:,5].mean():.2f} | Brier duda {np.mean((Z[:,1]-Y)**2):.3f}, frecuencia base {np.mean((br-Y)**2):.3f} | cota con frontera (mediana) {np.median(Z[:,2]):.2f}')
    if not cuando:
        print(' duda        casos  duda media  P(salto) medida  2*duda')
        for a, z in ((0, .01), (.01, .05), (.05, .2), (.2, .5), (.5, .8), (.8, 1.01)):
            q_ = (R[:, 1] >= a) & (R[:, 1] < z)
            if q_.any(): print(f' [{a},{z})  {q_.sum():5d}  {R[q_,1].mean():.3f}  {(R[q_,6]<1e9).mean():.3f}  {min(1,2*R[q_,1].mean()):.3f}')
def aprende(s0, W, q):
    "mundos mas dificiles de lo que el lenguaje espera (5 a 9 fichas). La memoria solo guarda cuantas fichas tenia la ley final de cada mundo anterior"
    L, b, C = prepara(q); tam = np.bincount(L, minlength=18); base = np.array([np.exp(-b[L == t]).sum() for t in range(18)]); base /= base.sum(); med = np.flatnonzero((L >= 5) & (L <= 9)); res = {}
    for modo in ('fijo', 'plano', 'aprende'):
        cu = np.zeros(18); R = []
        for w in range(W):
            r = np.random.default_rng([6166, s0 + w]); g = int(r.choice(med)); pr = np.ones(18) / 17 if modo == 'plano' else (cu + base) / (cu.sum() + 1); S = -np.log(pr[L] / tam[L]); c = int(S.argmin()); reg = []; ult = 0
            for n in range(1, 301):
                x = int(r.integers(16)); S += C[x][(g >> x & 1) ^ int(r.random() < q)]; j = int(S.argmin())
                if S[j] < S[c] - 1e-9: c = j; ult = n
                if n in (25, 50, 100): reg.append((w, n, 1 - 1 / np.exp(S[c] - S).sum(), c == g))
            R += [t + (ult > t[1],) for t in reg]
            if modo == 'aprende': cu[L[c]] += 1
        R = np.array(R, float); R = R[R[:, 0] >= W // 3]; d, ok, Y = R[:, 2], R[:, 3], R[:, 4]
        print(f'{modo}: (mundos {W//3} a {W}) duda media {d.mean():.3f}, P(salto) {Y.mean():.3f}, Brier {np.mean((d-Y)**2):.3f}; salto si la ley era cierta {Y[ok==1].mean():.3f} contra tope medio {np.mean(np.minimum(1,d/(1-d))[ok==1]):.3f}; ley cierta', {int(n): round(float(ok[R[:, 1] == n].mean()), 2) for n in (25, 50, 100)})
        for a, z in ((0, .05), (.05, .2), (.2, .5), (.5, .8), (.8, 1.01)):
            k = (d >= a) & (d < z)
            if k.any(): print(f'   duda [{a},{z}) casos {k.sum()} media {d[k].mean():.3f} salto {Y[k].mean():.3f}')
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'exacto': exacto()
    elif a[1] == 'aprende': aprende(int(a[2]), int(a[3]), float(a[4]))
    else: corre(int(a[2]), int(a[3]), float(a[4]), int(a[5]), a[1] == 'cuando')
