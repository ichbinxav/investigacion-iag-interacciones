"""Saca, para la mitad de medir, que documentos manda PUENTE con UMBRAL y con FIJO a alfa = 2 % (mismas reglas que medir.py)."""
import hashlib, json, math
import numpy as np
z = np.load('rasgos.npz'); ids = z['ids']; NQ = len(ids); Q = z['QD']; Y = z['YD'].astype(int); s = np.load('puntuaciones_doc.npz')['PUENTE'].astype(float)
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
CONF = (mitad == 0) & (sub == 2); MED = mitad == 1; pos = Y == 1; a = .02; nc = int(CONF.sum())
o = np.lexsort((np.arange(len(s)), -s, Q)); r = np.empty(len(s), int); ini = np.r_[0, np.flatnonzero(np.diff(Q[o])) + 1]; r[o] = np.arange(len(s)) - np.repeat(ini, np.diff(np.r_[ini, len(s)])) + 1
mn = np.full(NQ, np.inf); np.minimum.at(mn, Q[pos], s[pos]); pr = np.zeros(NQ); np.maximum.at(pr, Q[pos], r[pos])
tau = np.sort(mn[CONF])[int(math.floor(a * (nc + 1))) - 1]; K = np.sort(pr[CONF])[int(math.ceil((1 - a) * (nc + 1))) - 1]
doc = np.arange(len(s)) - np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))][Q]
out = {'UMBRAL': {}, 'FIJO': {}}
for q in np.flatnonzero(MED):
    m = Q == q; out['UMBRAL'][str(ids[q])] = doc[m & (s >= tau)].tolist(); out['FIJO'][str(ids[q])] = doc[m & (r <= K)].tolist()
json.dump(dict(tau=float(tau), K=float(K), sel=out), open('seleccion_puente.json', 'w'))
print('tau %.4f, K %d; documentos de media: UMBRAL %.2f, FIJO %.2f; preguntas %d' % (tau, K, np.mean([len(v) for v in out['UMBRAL'].values()]), np.mean([len(v) for v in out['FIJO'].values()]), MED.sum()))
