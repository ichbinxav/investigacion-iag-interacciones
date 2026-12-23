import random, numpy as np, banco as B, math
ad = B.app('documentos'); D, _ = B.reparto('documentos', ad); random.Random(0).shuffle(D); k = int(.7 * len(D)); A, T = D[:k], D[k:]
def ult(i, a):
    e = ad.inicio(i); n = 0; g = 0
    while ad.fallo(e): ac = dict(ad.acciones(e)); g += ac[a]; e = ad.aplica(e, a); n += 1
    return n, g
ref = sum(sum(ad.R[i]['tok']) for i in T)
for a in ('siguiente', 'enlace'):
    u = np.array([ult(i, a) for i in T]); print(a, 'evidencia completa tras k documentos:', [float(round((u[:, 0] <= k).mean(), 3)) for k in range(1, 11)], 'ahorro si se supiera parar', 1 - u[:, 1].sum() / ref)
print('ahorro perfecto', 1 - sum(sum(ad.R[i]['tok'][j] for j in ad.R[i]['hace']) for i in T) / ref)
# orden aprendido: logística por documento, con lo ya elegido; entrenada solo con A
def pares(i, e):
    o, b, t, h, cita, enq, comp, q, D, tot = ad.pre(i); top = b[o[0]] + 1e-9; l = [j for j in range(len(D)) if j not in e]
    W = set().union(*[D[k] for k in e]) if e else set()
    return l, np.array([[b[j] / top, enq[j], max([cita[k][j] for k in e], default=0), max([cita[j][k] for k in e], default=0), comp, comp * enq[j], len(e), len(e) * max([cita[k][j] for k in e], default=0),
        sum(ad.idf(w) for w in q if w in set(D[j]) and w not in W) / tot, float(enq[j] > .9), float(max([cita[k][j] for k in e], default=0) > .9), comp * max([cita[k][j] for k in e], default=0), (1-comp) * max([cita[k][j] for k in e], default=0), t[j] / 200] for j in l], float), [j in h for j in l]
from sklearn.linear_model import LogisticRegression as L
rng = random.Random(1); X = []; Y = []
for i in A:
    e = ()
    for _ in range(min(5, len(ad.R[i]["d"]) - 1)):
        l, x, y = pares(i, e); X.append(x); Y += y
        c = [j for j, z in zip(l, y) if z]; e += (rng.choice(c) if c and rng.random() < .8 else rng.choice(l),)
X = np.concatenate(X)
for nom, m in (('logística', L(max_iter=2000)),):
    m.fit(X, Y); u = []
    for i in T:
        e = (); n = 0
        while not set(ad.R[i]['hace']) <= set(e): l, x, _ = pares(i, e); e += (l[int((x @ m.coef_[0]).argmax())],)
        u.append((len(e), sum(ad.R[i]['tok'][j] for j in e)))
    u = np.array(u); print(nom, [float(round((u[:, 0] <= k).mean(), 3)) for k in range(1, 11)], 'ahorro si se supiera parar', 1 - u[:, 1].sum() / ref)
