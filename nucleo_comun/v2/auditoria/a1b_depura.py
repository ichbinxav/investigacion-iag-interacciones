"""Depura las diferencias entre el orden fijo del núcleo y mi fuerza bruta (semilla 11, familia -rasgo 0)."""
from comun import *
import nucleo2 as N
import a1_moneda as M
s = 11; n = 300; rng = np.random.default_rng([s, 78]); c, z = M.gen(rng, n, 'AB'[s % 2]); det = []; N.aprende(M.AD, range(n), .1, .05, semilla=s, caminos=M.caminos(c, z), detalle=det, escalones=('fijas',))
d = [x for x in det if x['escalon'] == 'fija' and x['claves'] == [[0, -1]]][0]; print({k: v for k, v in d.items() if k != '_pol'}, d['_pol'].d)
X, P = c['X'], c['P']; K = -X[:, :, 0]; cand = sorted({(float(K[i, t]), float(z[i])) for i in range(n) for t in range(M.T + 1) if P[i, t]}, reverse=True)
suc = N._sucesos(N._clave(c, [(0, -1)]), c, z); cs = np.cumsum(suc['dF']); print('sucesos', len(suc['i']), 'tope', d['tope'])
ev = [(float(K[i, t]), float(w), float(x), bool(f)) for i, t, w, x, f in zip(suc['i'], suc['t'], suc['z'], cs, suc['fin'])]
k = 0
for th in cand:
    mio = M.fallos(dict(tipo='x', claves=[[0, -1]], umbral=[th[0]], sorteo=th[1]), c, z).sum()
    suyo = max([e[2] for e in ev if (e[0], e[1]) >= th], default=0.0); suyo_ult = [e for e in ev if (e[0], e[1]) >= th][-1:] 
    if mio != suyo or mio >= d['tope'] - 1: print(th, 'mío', mio, 'suyo (máx)', suyo, suyo_ult); k += 1
    if k > 14: break
# ¿algún caso para en mi evaluador sin ser «récord»?
th = (-0.06, 0.70); t_mio = para_matriz(dict(claves=[[0, -1]], umbral=[th[0]], sorteo=th[1]), X, z, P); pol = N.Politica(tipo='regla', accion='a', claves=[[0, -1]], umbral=[th[0]], sorteo=th[1]); w = N._para(pol, c, z); t_suyo = np.where(w.any(1), w.argmax(1), -1)
print('paradas iguales con el mismo umbral:', (t_mio == t_suyo).all(), 'fallos', c['F'][np.arange(n), np.where(t_mio >= 0, t_mio, 4)].sum(), N.mide_caminos(pol, M.caminos(c, z))[1].sum())
