"""Votos, SOLO mitad de desarrollo. A: elegir profundidad de la auditoria parcial. B: juzgarla."""
import json, hashlib, numpy as np, math, os
from auditoria import *
z = np.load('../../datos/votos.npz'); V = np.split(z['voto'], np.cumsum(z['n'])[:-1])
dev = [i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(), 16) % 2 == 0]
def caso(v):
    n = len(v); H = np.cumsum(np.eye(10, dtype=int)[v], 0); o = np.sort(H, 1); g = o[:, -1] - o[:, -2]
    s = int(np.argmax(g >= 3)) if (g >= 3).any() else n - 1
    j = int(H[s].argmax()); otros = np.delete(H, j, 1).max(1); d = otros - H[:, j]      # d>0: otra clase va por delante
    F = int(d[-1] > 0); quedan = n - 1 - np.arange(n)
    seguro = (d <= -quedan) | (d > quedan); fin = max(s, int(np.argmax(seguro)))        # primer voto en que F ya es seguro
    assert int(d[fin] > 0) == F
    return s + 1, n - s - 1, fin - s, F, [int(d[min(s + t, fin)] > 0) for t in T], [min(t, fin - s) for t in T], H[-1].max() / n
T = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30]
R = [caso(V[i]) for i in dev]; esp = np.array([r[:4] for r in R]); Y = np.array([r[4] for r in R]); K = np.array([r[5] for r in R]); ac = np.array([r[6] for r in R])
mitad = np.array([int(hashlib.sha256(f'auditoria-{i}'.encode()).hexdigest(), 16) % 2 for i in dev])
out = dict(casos=len(dev)); np.savez_compressed('casos_dev.npz', esp=esp, Y=Y, K=K, ac=ac, mitad=mitad, T=T)
for nom, q in (('A', mitad == 0), ('B', mitad == 1), ('todo', mitad >= 0)):
    b = q; h = q & (ac < .9); e = esp[b]; o = {}
    o['n'] = [int(b.sum()), int(h.sum())]; o['coste_politica'] = e[:, 0].mean(); o['auditoria_entera'] = e[:, 1].mean(); o['auditoria_hasta_seguro'] = e[:, 2].mean()
    o['fallo'] = [esp[b, 3].mean(), esp[h, 3].mean()]; o['kl_por_voto_entera'] = kl(o['fallo'][0], o['fallo'][1]) / e[:, 1].mean(); o['kl_por_voto_hasta_seguro'] = kl(o['fallo'][0], o['fallo'][1]) / e[:, 2].mean()
    o['parcial'] = [(T[t], round(K[b, t].mean(), 3), round(Y[b, t].mean(), 5), round(Y[h, t].mean(), 5), round(kl((Y[b, t].sum() + .5) / (b.sum() + 1), (Y[h, t].sum() + .5) / (h.sum() + 1)) / K[b, t].mean(), 6)) for t in range(len(T))]
    cl = np.minimum(esp[:, 0], 12); p = (np.bincount(cl[b], minlength=13)[3:] + .5); u = (np.bincount(cl[h], minlength=13)[3:] + .5); p /= p.sum(); u /= u.sum()
    o['kl_gratis_por_caso'] = float((p * np.log(p / u)).sum()); o['P(votos>3)'] = [float((esp[b, 0] > 3).mean()), float((esp[h, 0] > 3).mean())]
    out[nom] = o
json.dump(out, open('medidas.json', 'w'), indent=1, default=float); print(json.dumps(out, default=float))
