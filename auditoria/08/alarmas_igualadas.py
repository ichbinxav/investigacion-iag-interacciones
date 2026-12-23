"""Auditoria 08. phi/dinamica/07_alarmas.py «igualados» no igualaba: umbral |z| salia al 2,4-2,8 % de falsas alarmas y CUSUM al 5-6,4 %.
Aqui el umbral es el percentil 95 del maximo del estadistico en 400 pasos (semillas de ajuste aparte), sin biseccion ni rejilla.
Se anade un rival robusto: CUSUM sobre z recortado a +-2 (y centrado y escalado con la muestra de aprendizaje: mediana y MAD).
Mismo sistema y misma generacion que el original. Uso: alarmas_igualadas.py tipo ruido"""
import os, sys, json, numpy as np, numba as nb
AQUI = os.path.dirname(os.path.abspath(__file__)); DIN = os.path.join(AQUI, '..', '..', 'phi', 'dinamica'); sys.path.insert(0, DIN)
src = open(os.path.join(DIN, '07_alarmas.py')).read().split('\nout = {}')[0]; ns = {'__file__': os.path.join(DIN, '07_alarmas.py')}; exec(compile(src, 'a7', 'exec'), ns)
@nb.njit
def zetas(e, u, n, T0, T1, c0, c1):
    N = n+T0+T1; x = 0.; p = 0.; X = np.empty((n, 4)); Y = np.empty(n); w = np.zeros(4); s = 1.; z = np.empty(N)
    for t in range(N):
        c = c0 if t < n+T0 else c1; f = np.array([x, p, np.sin(x), u[t]]); y = .4*x+c*p+.3*np.sin(x)+u[t]+e[t]
        if t < n: X[t] = f; Y[t] = y
        if t == n-1:
            Q, R = np.linalg.qr(X); w = np.linalg.solve(R, Q.T @ Y); r = Y-X @ w; s = np.sqrt((r @ r)/(n-4)); z[:n] = r/s
        if t >= n: z[t] = (y-w @ f)/s
        p = x; x = y
    return z
@nb.njit
def cusum(z, k):
    a = b = 0.; o = np.empty(len(z))
    for t in range(len(z)): a = max(0., a+z[t]-k); b = max(0., b-z[t]-k); o[t] = max(a, b)
    return o
def robusto(z, n):
    m = np.median(z[:n]); d = 1.4826*np.median(np.abs(z[:n]-m)); v = np.clip((z-m)/d, -2, 2); return v/v[:n].std()
EST = {'umbral |z|': lambda z, n: np.abs(z), 'CUSUM k=0,5': lambda z, n: cusum(z, .5), 'CUSUM k=0,25': lambda z, n: cusum(z, .25),
       'robusto k=0,5': lambda z, n: cusum(robusto(z, n), .5), 'robusto k=0,25': lambda z, n: cusum(robusto(z, n), .25)}
n, T0, T1 = 300, 400, 200
def corre(tipo, s, M, base, c1):
    A = {k: [] for k in EST}
    for m in range(M):
        r = np.random.default_rng([139, base+m]); N = n+T0+T1; z = zetas(ns['ruido'](r, tipo, s, N), r.uniform(-1, 1, N), n, T0, T1, .15, c1)
        for k, f in EST.items():
            q = f(z, n); v = q[n:n+T0].max() if 'umbral' in k else f(np.r_[z[:n], z[n:n+T0]], n)[n:].max()
            # el detector arranca de cero al empezar a vigilar y otra vez en el cambio, como el original
            if 'umbral' in k: d = q[n+T0:]
            else:
                y = robusto(z, n) if 'robusto' in k else z; kk = .25 if '0,25' in k else .5; v = cusum(y[n:n+T0], kk).max(); d = cusum(y[n+T0:], kk)
            A[k].append((v, d))
    return A
if __name__ == '__main__':
    tipo, s = sys.argv[1], float(sys.argv[2]); AJ = corre(tipo, s, 1500, 50000, .15); EX = corre(tipo, s, 1500, 900000, .35)
    print(f'{tipo}, ruido {s:g} (ajuste 1500, examen 1500 pruebas aparte)')
    for k in EST:
        h = np.quantile([v for v, _ in AJ[k]], .95); fa = 100*np.mean([v > h for v, _ in EX[k]]); r = np.array([(np.flatnonzero(d > h)[0]+1 if (d > h).any() else 201) for _, d in EX[k]])
        print(f'  {k:15s} umbral {h:6.2f}  falsas {fa:.1f} %  retraso mediano {np.median(r):.0f}, p95 {np.percentile(r,95):.0f}, medio {r.mean():.1f}, no avisa {100*np.mean(r>200):.1f} %')
