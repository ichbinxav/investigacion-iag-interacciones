"""Auditoria 08. PHI-146 reconstruido (phi/reconstruido/phi140_146.py): el informe dice «ninguna falsa», pero quitando coeficientes < 0,01, un corte
que se apoya en saber que los verdaderos son >= 0,1. Sin ese corte salen 34 conexiones falsas con 60 observaciones.
Aqui: mismas redes, mismos datos; se anade una marcha atras (quitar terminos mientras mejore el MISMO criterio). Sin corte a mano.
La marcha atras sola no basta (salida_redes.txt): se anade un contraste t corregido por el numero de candidatos y de nodos (0,05/153/16), que no usa el tamano de los coeficientes."""
import os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); ruta = os.path.join(AQUI, '..', '..', 'phi', 'reconstruido', 'phi140_146.py')
src = open(ruta).read(); src = 'import numpy as np\nnp.seterr(all="ignore")\n'+src[src.index('PAR=['):src.index("print('PHI-146")]; ns = {}; exec(compile(src, 'a146', 'exec'), ns); omp, B2, VARS = ns['omp'], ns['B2'], ns['VARS']
def coste(D, Y, S):
    n = len(D); esc = np.linalg.norm(D[:, S], axis=0); w = np.linalg.lstsq(D[:, S]/esc, Y, rcond=None)[0]; r = Y-(D[:, S]/esc)@w; return n*np.log(r@r/n+1e-30)+(2*np.log(153)+np.log(n))*len(S), w/esc
def atras(D, Y, S, vueltas=20):
    S = list(S); b, w = coste(D, Y, S); n = len(D); esc = np.linalg.norm(D, axis=0)
    for _ in range(vueltas):
        op = [[z for z in S if z != q] for q in S] if len(S) > 1 else []
        r = Y-D[:, S]@w; c = np.abs((D/esc).T@r); c[S] = 0; op += [sorted(set(S+[int(j)])-{q}) for j in np.argsort(-c)[:5] for q in S]   # cambiar uno por otro
        T = [(coste(D, Y, P)[0], P) for P in op]; m = min(T, key=lambda z: z[0])
        if m[0] >= b-1e-9: break
        b, S = m; w = coste(D, Y, S)[1]
    return S, w
from scipy import stats
def contraste(D, Y, S):
    S = list(S); n = len(D)
    while len(S) > 1:
        esc = np.linalg.norm(D[:, S], axis=0); Q, R = np.linalg.qr(D[:, S]/esc); w = np.linalg.solve(R, Q.T@Y); r = Y-Q@(Q.T@Y); gl = n-len(S)
        t = np.abs(w)/(np.sqrt(r@r/gl)*np.linalg.norm(np.linalg.inv(R), axis=1)); j = int(t.argmin())
        if 2*stats.t.sf(t[j], gl) < .05/153/16: break
        S.pop(j)
    return S
base = int(sys.argv[1]) if len(sys.argv) > 1 else 0
for n in (20, 25, 30, 40, 60, 100):
    A = {k: [0, 0] for k in ('original', 'original con corte 0,01', 'marcha atras', 'marcha atras + contraste')}; hay = 0; ex = [0, 0, 0]
    for t, tipo in enumerate(('anillo', 'cuadricula', 'irregular')):
        for r in range(base, base+10):
            g = np.random.default_rng([146, t, r]); V = ns['vecinos'](tipo, g); W = ns['ley'](V, g); X = g.uniform(-1, 1, (n, 16)); D = B2(X); Y = D@W.T+1e-4*g.normal(size=(n, 16))
            for i in range(16):
                hay += len(V[i]); S, w = omp(D, Y[:, i]); S2, w2 = atras(D, Y[:, i], S); S3 = contraste(D, Y[:, i], S2); ver = set(np.flatnonzero(W[i])); ex[0] += set(S) == ver; ex[1] += set(S2) == ver; ex[2] += set(S3) == ver
                for k, Q in (('original', S), ('original con corte 0,01', [q for q, z in zip(S, w) if abs(z) > .01]), ('marcha atras', S2), ('marcha atras + contraste', S3)):
                    con = {j for q in Q for j in VARS[q]}-{i}; A[k][0] += len(con & set(V[i])); A[k][1] += len(con-set(V[i]))
    print(f'n={n:3d} de {hay}:', {k: f'{a} buenas, {b} falsas' for k, (a, b) in A.items()}, f'| formula exacta por nodo: {ex[0]} -> {ex[1]} -> {ex[2]} de 480', flush=True)
