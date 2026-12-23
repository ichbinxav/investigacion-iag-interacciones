"""Auditoria 08. phi/dinamica/08_fuera_biblioteca.py presume de avisar el 100 % de las veces cuando la ley no esta en la lista, pero el
diccionario del aviso contiene justo lo que falta en varias de sus leyes (retardo 3 = 'r', x*u = 'p*u', deriva = 'tiempo*p').
Leyes nuevas, escritas ANTES de ejecutar, que ese diccionario no nombra. Mismos n=300, sistema y criterio (p < 0,05/3).
Tambien un aviso general: 60 senos y cosenos al azar de (x, previo, retardo 3, retardo 4, u, tiempo), a dos escalas, sin saber que falta.
(p*q y x*p*q llevan coeficiente 0,05 y 0,03: con 0,15 la serie explotaba y el programa se paraba antes de dar resultado.)
Ultima columna: el tercer aviso del original (nucleo), que solo se calcula en las leyes nuevas.
Uso: fuera_no_previstas.py ruido entrada suyas|nuevas|dentro"""
import os, sys, numpy as np
from scipy import stats
AQUI = os.path.dirname(os.path.abspath(__file__)); DIN = os.path.join(AQUI, '..', '..', 'phi', 'dinamica'); sys.path.insert(0, DIN)
src = open(os.path.join(DIN, '08_fuera_biblioteca.py')).read().split('\nif __name__')[0]; ns = {'__file__': os.path.join(DIN, '08_fuera_biblioteca.py')}; exec(compile(src, 'a8', 'exec'), ns)
from din import bic_exhaustivo
S = np.sin; b0 = lambda x, p: .3*x+.2*p+.3*S(x)
NUEVAS = {
 'producto de retardos 2 y 3':   lambda x, p, q, u, t, z: b0(x, p)+.05*p*q+u,
 'seno rapido del previo':       lambda x, p, q, u, t, z: b0(x, p)+.1*S(4*p)+u,
 'umbral en el previo':          lambda x, p, q, u, t, z: b0(x, p)+(.1 if p > .5 else 0.)+u,
 'entrada saturada tanh(2u)/2':  lambda x, p, q, u, t, z: b0(x, p)+np.tanh(2*u)/2,
 'x por entrada al cuadrado':    lambda x, p, q, u, t, z: b0(x, p)+u+.15*x*u*u,
 'salto del coef. a mitad':      lambda x, p, q, u, t, z: b0(x, p)+(.15*p if t >= 150 else 0.)+u,
 'vaiven periodico en t':        lambda x, p, q, u, t, z: b0(x, p)+.08*S(2*np.pi*t/25)+u,
 'x*p*retardo3':                 lambda x, p, q, u, t, z: b0(x, p)+.03*x*p*q+u,
 'ruido que crece con |x|':      None}
def serie(nom, f, n, U, s, rng):
    if f is not None: return ns['serie'](f, n, U, s, rng)
    x = np.zeros(n+3); u = U*rng.uniform(-1, 1, n); e = s*rng.normal(size=n)
    for t in range(n): x[t+3] = b0(x[t+2], x[t+1])+u[t]+e[t]*(1+abs(x[t+2]))
    return x, u
def pF(E, Q0, r, n, k0):
    E = E-Q0@(Q0.T@E); E = E/np.linalg.norm(E, axis=0); U_, sv, _ = np.linalg.svd(E, full_matrices=False); Q = U_[:, sv > 1e-8*sv[0]]; k = Q.shape[1]
    a = np.sum((Q.T@r)**2); b = r@r-a; return stats.f.sf((a/k)/(b/(n-k0-k)), k, n-k0-k)
def general(x, u, rng):
    Z = np.stack([x[2:-1], x[1:-2], x[:-3], np.r_[0, x[:-4]], u, np.linspace(-1.7, 1.7, len(u))], 1); Z = (Z-Z.mean(0))/Z.std(0)
    W = np.vstack([.5*rng.normal(size=(30, 6)), 1.2*rng.normal(size=(30, 6))*(rng.random((30, 6)) < .4)]); W = W[np.abs(W).sum(1) > 0]
    F = Z@W.T; return np.hstack([S(F), np.cos(F)])
def nucleo(x, u, X, y, J):
    Z = np.stack([x[2:-1], x[1:-2], x[:-3], u], 1); c = 200; w = np.linalg.lstsq(X[:c, J], y[:c], rcond=None)[0]; d = (y[c:]-X[c:, J]@w)**2-(y[c:]-ns['nucleo'](Z[:c], y[:c])(Z[c:]))**2
    return stats.t.sf(d.mean()/(d.std(ddof=1)/np.sqrt(len(d))), len(d)-1) < .05/3
if __name__ == '__main__':
    s, U0, M = float(sys.argv[1]), float(sys.argv[2]), {'suyas': 100, 'nuevas': 100, 'dentro': 500}[sys.argv[3]]
    SUYAS = [('(suya) '+k, v[1]) for k, v in ns['LEYES'].items()]; TODAS = {'suyas': SUYAS, 'nuevas': list(NUEVAS.items()), 'dentro': SUYAS[:2]}[sys.argv[3]]
    print(f'ruido {s:g}, entrada {U0:g}: avisa % con memoria / su diccionario / general / su diccionario o general (0,025 cada uno); error propio en veces el ruido')
    for nom, f in TODAS:
        R = []
        for sem in range(M):
            rng = np.random.default_rng([157, sem]); x, u = serie(nom, f, 300, U0, s, rng); X, y = ns['matriz'](x, u); n = len(y); m = bic_exhaustivo(X, y)[0]; J = [j for j in range(7) if (m >> j) & 1]
            Q0 = np.linalg.qr(X[:, J])[0]; r = y-Q0@(Q0.T@y); z = r-r.mean(); ac = np.array([z[k:]@z[:-k] for k in range(1, 11)])/(z@z); p1 = stats.chi2.sf(n*(n+2)*np.sum(ac**2/(n-np.arange(1, 11))), 10)
            p2 = pF(ns['extra'](x, u), Q0, r, n, len(J)); p4 = pF(general(x, u, np.random.default_rng(8)), Q0, r, n, len(J)); R.append([p1 < .05/3, p2 < .05/3, p4 < .05/3, min(p2, p4) < .025, r.std()/s, nucleo(x, u, X, y, J) if sys.argv[3] == 'nuevas' else 0])
        R = np.array(R, float); print(f'  {nom:32s}', *[f'{100*v:5.0f}' for v in R[:, :4].mean(0)], f'  {np.median(R[:, 4]):.2f}', f'  nucleo {100*R[:, 5].mean():.0f}', flush=True)
