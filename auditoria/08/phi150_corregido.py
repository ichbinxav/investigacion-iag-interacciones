"""PHI-150/153 corregido (auditoria 08). Misma receta y mismas semillas que phi/reconstruido/phi150_153.py, y ademas:
 1) dos criterios: BIC (el original) y BIC extendido, que cobra por elegir entre C(12,k) modelos: + 2 log C(12,k). Fijado antes de mirar.
 2) rivales que faltaban en PHI-153: extremos al azar (+-2) y una lista fija de sitios, igual para todos los universos.
 3) resultados por universo (para diferencias pareadas) y de donde salen las falsas alarmas.
Uso: RUIDO=1e-5 phi150_corregido.py INICIO CUANTOS | RUIDO=1e-5 phi150_corregido.py junta DESDE HASTA"""
import numpy as np, sys, json, glob, os
from itertools import combinations
from math import comb, log
np.seterr(all='ignore')
AQUI = os.path.dirname(os.path.abspath(__file__)); RUIDO = float(os.environ.get('RUIDO', '1e-5')); ENT = .2; PASOS = 300; VERDAD = (0, 1, 6)
def ops(x, p, q): return np.stack([x, p, q, x*x, x**3, x*p, np.sin(x), np.cos(x), np.sin(p), p*p, p**3, np.ones_like(x)], -1)
GR = [np.array(list(combinations(range(12), k))) for k in range(1, 5)]
def paso(w, x, p, u, r): return w[0]*x+w[1]*p+w[2]*np.sin(x)+u+RUIDO*r.normal()
def mundo(i):
    r = np.random.default_rng([150, i]); return r, np.array([r.uniform(.2, .6), r.uniform(.1, .3), r.uniform(.15, .4)])
def observa(w, n, amp, r, h=(0., 0., 0.)):
    X, Y = [], []; x, p, q = h
    for _ in range(n):
        u = amp*r.uniform(-1, 1); y = paso(w, x, p, u, r); X.append((x, p, q)); Y.append(y-u); x, p, q = y, x, p
    return X, Y, (x, p, q)
def ajusta(X, Y, ext):
    """todos los modelos de 1 a 4 terminos. Se comprime con un QR a 13 filas: misma cuenta, mucho mas barata"""
    D = ops(*np.array(X).T); Y = np.array(Y); n = len(Y); esc = np.linalg.norm(D, axis=0)
    T = np.linalg.qr(np.column_stack([D/esc, Y]), mode='r'); D, y = T[:, :12], T[:, 12]; R = []
    for k, S in enumerate(GR, 1):
        Q, t = np.linalg.qr(D[:, S].transpose(1, 0, 2)); c = np.einsum('mnk,n->mk', Q, y); e = y-np.einsum('mnk,mk->mn', Q, c)
        e -= np.einsum('mnk,mk->mn', Q, np.einsum('mnk,mn->mk', Q, e)); v = (e**2).sum(1); ok = np.abs(np.diagonal(t, axis1=1, axis2=2)).min(1) > 1e-9
        b = n*np.log(v/n+1e-24)+k*log(n)+(2*log(comb(12, k)) if ext else 0.)
        R += [(b[j], tuple(map(int, S[j])), t[j], c[j], esc[S[j]]) for j in np.argsort(b)[:40] if ok[j]]
    R.sort(key=lambda z: z[0]); return R
def predice(m, x, p, q):
    return ops(np.asarray(x, float), np.asarray(p, float), np.asarray(q, float))[..., list(m[1])]@(np.linalg.solve(m[2], m[3])/m[4])
FIJA = (2., -1.2, 1.2, -2., .6)          # escrita antes de ejecutar, igual para todos
EST = ('elegidos', 'azar amplio', 'extremos al azar', 'lista fija'); g = np.linspace(-2, 2, 41)
def universo(i):
    out = {'i': i}
    r, w = mundo(i); X, Y, h = observa(w, PASOS, ENT, r)
    U = ENT*r.uniform(-1, 1, PASOS); rn = [r.normal() for _ in range(PASOS)]
    X0, Y0, h0 = observa(w, 1000, ENT, r, h)
    for ext in (0, 1):
        M = ajusta(X, Y, ext); m = M[0]; o = out['EBIC' if ext else 'BIC'] = {'m': m[1]}
        a = b = (0., 0., 0.); E = []
        for u, z in zip(U, rn):
            ya = w[0]*a[0]+w[1]*a[1]+w[2]*np.sin(a[0])+u; yb = float(predice(m, *b))+u; E.append(ya+RUIDO*z-yb); a = (ya, a[0], a[1]); b = (yb, b[0], b[1])
        o['rm'] = float(np.sqrt(np.mean(np.square(E))))
        s = np.sqrt(np.mean((np.array(Y)-predice(m, *np.array(X).T))**2)); d = np.abs(np.array(Y0)-predice(m, *np.array(X0).T)); o['falsas'] = int((d > 5*s).sum())
        o['err_ley'] = float(np.abs(np.array(X0)@np.array([w[0], w[1], 0])+w[2]*np.sin(np.array(X0)[:, 0])-predice(m, *np.array(X0).T)).max()/RUIDO)
        for nom in EST:
            rr = np.random.default_rng([153, i]); XX, YY = list(X), list(Y); H = h; MM = M; o[nom] = []
            for k in range(1, 6):
                if nom == 'elegidos':
                    viv = [z for z in MM if z[0] < MM[0][0]+10][:12]; viv = viv if len(viv) > 1 else MM[:2]
                    pr = np.stack([predice(z, g, np.full(41, H[0]), np.full(41, H[1])) for z in viv]); obj = g[np.argmax(pr.max(0)-pr.min(0))]
                elif nom == 'azar amplio': obj = rr.uniform(-1, 1)*2
                elif nom == 'extremos al azar': obj = 2. if rr.random() < .5 else -2.
                else: obj = FIJA[k-1]
                u = obj-float(predice(MM[0], *H)); y = paso(w, H[0], H[1], u, rr); XX.append(H); YY.append(y-u); H = (y, H[0], H[1])
                y = paso(w, H[0], H[1], 0., rr); XX.append(H); YY.append(y); H = (y, H[0], H[1]); MM = ajusta(XX, YY, ext); o[nom].append(int(MM[0][1] == VERDAD))
    return out
if __name__ == '__main__':
    if sys.argv[1] != 'junta':
        a, n = map(int, sys.argv[1:3]); D = [universo(i) for i in range(a, a+n)]; json.dump(D, open(f'{AQUI}/datos/p150_{RUIDO:g}_{a}.json', 'w')); sys.exit()
    a, b = map(int, sys.argv[2:4]); D = [d for f in glob.glob(f'{AQUI}/datos/p150_{RUIDO:g}_*.json') for d in json.load(open(f)) if a <= d['i'] < b]; n = len(D); D.sort(key=lambda d: d['i'])
    print(f'RUIDO {RUIDO:g}, universos {a} a {b-1} (hay {n})')
    for c in ('BIC', 'EBIC'):
        ex = np.array([tuple(d[c]['m']) == VERDAD for d in D]); rm = np.array([d[c]['rm'] for d in D]); fa = np.array([d[c]['falsas'] for d in D])
        print(f' {c:4s} ley exacta {100*ex.mean():.1f} %; error de trayectoria mediana {np.median(rm):.2e}, p99 {np.percentile(rm,99):.1e}, maximo {rm.max():.1e}; falsas alarmas {fa.sum()} en {1000*n} pasos, de {int((fa>0).sum())} universos', [(d['i'], d[c]['falsas'], d[c]['m'], round(d[c]['err_ley'], 1)) for d in D if d[c]['falsas'] > 1])
        for e in EST: print(f'   {e:18s} tras 1,2,3,5:', [f'{100*np.mean([d[c][e][k] for d in D]):.1f}' for k in (0, 1, 2, 4)])
        for e in EST[1:]:
            z = np.array([np.array(d[c]['elegidos'])-np.array(d[c][e]) for d in D]); print(f'   elegidos menos {e:18s} (puntos +-IC95 pareado):', [f'{100*z[:,k].mean():+.1f}+-{196*z[:,k].std(ddof=1)/np.sqrt(n):.1f}' for k in (0, 1, 2, 4)])
