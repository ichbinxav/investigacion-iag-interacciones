"""Sin modelo: que regla de eleccion generaliza (mitad elige, mitad examina) y cuanto predice la suma corregida por interaccion.
Criterio fijado antes de ver salidas: una regla mejora si gana a 'completa' en la mitad de examen con IC 95 % (sobre 200 particiones NO independientes: descriptivo).
La correccion de interaccion se ajusta SOLO en los 3 controles y se examina en los conjuntos de las rondas."""
from base import *
def tabla(p, niv):
    n0 = nll('calibracion', p); T = {}
    for k in G:
        o = []
        for d in niv:
            q = P.mueve(p, {k: d})
            if P.id(q) != P.id(p) and ('calibracion', P.id(q)) in DB: o.append((d, nll('calibracion', q) - n0, P.bytes(q) - P.bytes(p)))
        T[k] = o
    return T
f = arr(json.load(open(W / 'final.json'))['bits'])
r1 = P.mueve(SENC, elegido(H[0])['cambios'])
def elige(T, cap, idx, pes=0., enc=False):
    op = {}
    for k, o in T.items():
        z = []
        for d, x, b in o:
            m = x[idx].mean(); e = x[idx].std(ddof=1) / len(idx) ** .5
            z.append((d, (m * m * m / (m * m + e * e) if enc else m + pes * e), b))
        op[k] = z
    return mochila(op, cap)[0]
val = lambda T, ch, idx: sum(next(x for d, x, b in T[k] if d == c)[idx].mean() for k, c in ch.items())
print('=== mitad y mitad: efecto (suma) en la mitad NO usada para elegir')
rng = np.random.default_rng(31); REG = {'completa': (0., False), 'media ee': (.5, False), 'prudente 1ee': (1., False), 'prudente 2ee': (2., False), 'encogida': (0., True)}
for nom, p, niv in [('partida +-1', P.partida, (-1, 1)), ('partida multinivel', P.partida, (-2, -1, 1, 2, 3)), ('sencillo +-1', SENC, (-1, 1)), ('tras ronda 1', r1, (-1, 1))]:
    T = tabla(p, niv); cap = TOPE - P.bytes(p); R = {k: [] for k in REG}; dentro = []
    for _ in range(60):
        o = rng.permutation(64); a, b = o[:32], o[32:]
        for k, (w, e) in REG.items():
            ch = elige(T, cap, a, w, e); R[k].append(val(T, ch, b))
            if k == 'completa': dentro.append(val(T, ch, a))
    c = np.array(R['completa']); print(nom, '| completa en la mitad que elige', round(np.mean(dentro), 4), '|', {k: (round(np.mean(v), 4), f'gana {np.mean(np.array(v) < c):.0%}') for k, v in R.items()})
print('=== cuantas ventanas hacen falta (partida +-1; eleccion completa, examen en otras 32)')
T = tabla(P.partida, (-1, 1))
for n in (4, 8, 16, 32):
    v = []
    for _ in range(40): o = rng.permutation(64); v.append(val(T, elige(T, TOPE - P.bytes(P.partida), o[32:32 + n]), o[:32]))
    print(n, 'ventanas', round(np.mean(v), 4), 'desv', round(np.std(v), 4))
print('=== predictor del efecto conjunto: ajuste en controles, examen en rondas')
def caso(p, ch):
    b = nll('calibracion', p).mean(); s = sum(nll('calibracion', P.mueve(p, {k: d})).mean() - b for k, d in ch.items()); q = P.mueve(p, ch)
    a = sum(abs(nll('calibracion', P.mueve(p, {k: d})).mean() - b) for k, d in ch.items()); U = sum(abs(d) for d in ch.values()); return s, nll('calibracion', q).mean() - b, U, a
A = [caso(P.partida, C['planes'][k]['cambios']) for k in C['planes']]; E = []; p = SENC; visto = set()
for h in H:
    for c in h['candidatos']:
        i = P.id(P.mueve(p, c['cambios']))
        if c['cambios'] and i not in visto: visto.add(i); E.append(caso(p, c['cambios']) + (f"r{h['ronda']} {c['regla']}",))
    if h['aceptada']: p = P.mueve(p, elegido(h)['cambios'])
s, r, U, a = (np.array([x[i] for x in A]) for i in range(4))
mod = {'suma': lambda s, U, a: s}
rho = (s * r).sum() / (s * s).sum(); mod[f'suma x {rho:.3f}'] = lambda s, U, a: rho * s
c2 = ((r - s) * U ** 2).sum() / (U ** 4).sum(); mod[f'suma + {c2:.2e} n^2'] = lambda s, U, a: s + c2 * U ** 2
c1 = ((r - s) * U).sum() / (U ** 2).sum(); mod[f'suma + {c1:.2e} n'] = lambda s, U, a: s + c1 * U
c3 = ((r - s) * a * a).sum() / (a ** 4).sum(); mod[f'suma + {c3:.2f} (suma|d|)^2'] = lambda s, U, a: s + c3 * a * a
for x in E: print(x[4], 'n', x[2], 'suma', round(x[0], 4), 'real', round(x[1], 4), {k: round(float(m(x[0], x[2], x[3])), 4) for k, m in mod.items()})
for k, m in mod.items(): e = np.array([m(x[0], x[2], x[3]) - x[1] for x in E]); print(k, 'error abs medio', round(np.abs(e).mean(), 5), 'sin ronda 1', round(np.abs(e[2:]).mean(), 5), 'sesgo', round(e.mean(), 5))
print('=== volver a medir solo lo tocado: misma eleccion?')
M = {}; p = SENC; rec = 0; tot = 0
hist = [(H[0], None)]
def medir(p, ks):
    b = nll('calibracion', p); z = {}
    for k in ks:
        for d in (-1, 1):
            q = P.mueve(p, {k: d})
            if P.id(q) != P.id(p): x = nll('calibracion', q) - b; z[k, d] = (float(x.mean()), float(x.std(ddof=1) / 8))
    return z
M = medir(SENC, G); p = SENC
for h in H:
    if not h['aceptada']: continue
    ch = elegido(h)['cambios']; q = P.mueve(p, ch); todo = medir(q, G); solo = {k: v for k, v in M.items() if k[0] not in ch}; solo.update(medir(q, ch)); viejo = {k: v for k, v in M.items() if P.id(P.mueve(q, {k[0]: k[1]})) != P.id(q)}
    for k in todo: viejo.setdefault(k, todo[k])
    cap = TOPE - P.bytes(q)
    for reg, w in (('completa', 0.), ('prudente', 1.)):
        z = {}
        for nom, m in (('todo', todo), ('solo tocados', solo), ('nada', viejo)):
            op = {k: [(d, m[k, d][0] + w * m[k, d][1], P.bytes(P.mueve(q, {k: d})) - P.bytes(q)) for d in (-1, 1) if (k, d) in m] for k in G}; z[nom] = mochila(op, cap)[0]
        print('tras ronda', h['ronda'], reg, {n: (len(c), round(sum(todo[k, d][0] for k, d in c.items()), 5), 'igual' if c == z['todo'] else 'distinta') for n, c in z.items()}, 'medidas todo', len(todo), 'tocados', len(medir(q, ch)))
    M = todo; p = q
