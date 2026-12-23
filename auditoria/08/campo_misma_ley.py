"""Auditoria 08. Campo de 32 nodos con vecinos NO dados (phi/dinamica/04_henon_campo.py): cada nodo se aprende por separado y hacen falta 100-200 fotos.
Aqui se prueba si todos los nodos siguen la misma ley, contada por posicion relativa: 32 veces mas filas por foto. No se da por hecho:
se compara con BIC contra «cada nodo la suya» sobre los mismos datos, y hay un control en el que 4 de los 32 nodos tienen otra ley.
Compartida: OMP hacia delante y marcha atras sobre 64 terminos (32 posiciones relativas, y sus cuadrados) + constante.
Uso: campo_misma_ley.py ruido fotos,fotos"""
import numpy as np
np.seterr(all='ignore')
def campo(u, malos): 
    v = .78*u+.15*(np.roll(u, 1)+np.roll(u, -1))-.08*u*u
    if malos is not None: v[malos] = (.78*u+.15*np.roll(u, 1)+.15*np.roll(u, -3)-.08*u*u)[malos]
    return v
def elige(D, y, tope, gan):
    n = len(y); D = D-D.mean(0); y = y-y.mean(); esc = np.linalg.norm(D, axis=0); D = D/esc; G = D.T@D; g = D.T@y; yy = y@y
    def bic(S): return n*np.log(max((yy-(g[S]@np.linalg.solve(G[np.ix_(S, S)], g[S]) if S else 0))/n, 1e-13))+len(S)*(np.log(n)+gan)
    S = []; best = (bic([]), [])
    for _ in range(min(tope, n-3)):
        c = np.abs(g-(G[:, S]@np.linalg.solve(G[np.ix_(S, S)], g[S]) if S else 0)); c[S] = 0; S = S+[int(np.argmax(c))]; b = bic(S)
        if b < best[0]: best = (b, S)
    while len(S) > 1:
        b, S = min((bic([z for z in S if z != q]), [z for z in S if z != q]) for q in S)
        if b < best[0]: best = (b, S)
    return best
VER = [0, 1, 31, 32]
def prueba(nf, s, k, malos):
    rng = np.random.default_rng([141, k]); U = rng.uniform(0, 1.5, (nf, 32)); mal = rng.choice(32, 4, replace=False) if malos else None
    V = np.array([campo(q, mal) for q in U])+s*rng.normal(size=(nf, 32)); gan = 2*np.log(64)
    F = np.stack([np.hstack([np.roll(U, -i, 1), np.roll(U, -i, 1)**2]) for i in range(32)])          # nodo, foto, termino relativo
    b, S = elige(F.reshape(-1, 64), V.T.reshape(-1), 16, gan); bien = sorted(S) == VER
    # aviso: ¿alguna posicion tiene residuo mayor que las demas? (cociente de varianzas con correccion por 32 nodos)
    from scipy import stats
    D = np.column_stack([F.reshape(-1, 64)[:, S], np.ones(32*nf)]); r = V.T.reshape(-1)-D@np.linalg.lstsq(D, V.T.reshape(-1), rcond=None)[0]; e = (r.reshape(32, nf)**2).mean(1); med = np.median(e)/(stats.chi2.ppf(.5, nf)/nf)
    raro = set(np.flatnonzero(e/(med+1e-30) > stats.chi2.isf(.05/32, nf)/nf)) if e.max() > 1e-20 else set()
    return bien, raro, set() if mal is None else set(mal.tolist())
import sys
for s in [float(sys.argv[1])]:
    for nf in [int(v) for v in sys.argv[2].split(',')]:
        A = [prueba(nf, s, k, False) for k in range(100)]; B = [prueba(nf, s, k, True) for k in range(100)]
        print(f'ruido {s:<4g} fotos {nf:3d}: estructura exacta {sum(a for a, _, _ in A)} de 100 campos; avisa de nodos raros sin haberlos {sum(bool(r) for _, r, _ in A)} de 100 | control con 4 nodos distintos: avisa en {sum(bool(r) for _, r, _ in B)} de 100, senala {sum(len(r & m) for _, r, m in B)} de 400 y {sum(len(r-m) for _, r, m in B)} inocentes', flush=True)
