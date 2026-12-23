"""Analisis del examen, escrito y congelado ANTES de abrirlo. Uso: analiza.py CARPETA [vidas esperadas]
Un mundo con error cuenta como 8 tareas falladas, prediccion fallada y sin alarma. Unidad: la vida; remuestreo de vidas 10.000."""
import json, sys, glob, os, collections
import numpy as np
from scipy.stats import beta
D = sys.argv[1]; NV = int(sys.argv[2]) if len(sys.argv) > 2 else 60; sal = {}
RIV = ['ric', 'mix', 'rsp', 'bos', 'tab', 'cat', 'azar']; PRINCIPAL = 'ric'; ABL = ['sin_memoria', 'sin_comprueba', 'sin_inventa', 'sin_elige', 'sin_reserva']
def lee(e, nv=NV):
    V = {}
    for p in sorted(glob.glob(f'{D}/{e}__*.jsonl')):
        for l in open(p): d = json.loads(l); assert d['vida'] not in V, (e, d['vida']); V[d['vida']] = d['mundos']
    if not V: return None
    if sorted(V) != list(range(nv)): print(f'!!! {e}: faltan vidas, hay {len(V)} de {nv}')
    return V
def ok(f): return (0, 8) if 'error' in f else (sum(t[1] for t in f['tareas']), len(f['tareas']))
def alarma(f): return [] if 'error' in f else [int(a) for a, x in f['informe'].items() if x == 'ajena']
def porvida(V, fun, filtro=lambda f: True): return np.array([np.sum([fun(f) for f in V[v] if filtro(f)] or [(0, 0)], 0) for v in sorted(V)], float)
R = np.random.default_rng(20261223); IDX = R.integers(0, NV, (10000, NV))
def razon(X, i=None): i = IDX if i is None else i; s = X[i].sum(1); return s[:, 0] / np.maximum(s[:, 1], 1e-9)
def pct(X): return 100 * X[:, 0].sum() / max(X[:, 1].sum(), 1e-9)
def dif(X, Y): d = 100 * (razon(X) - razon(Y)); return pct(X) - pct(Y), *np.percentile(d, [2.5, 97.5])
def cp(k, n): return (0. if k == 0 else 100 * beta.ppf(.025, k, n - k + 1), 100. if k == n else 100 * beta.ppf(.975, k + 1, n - k))
def pa(f): return (0, 1) if 'error' in f else (f['pred_ajena'][0], f['pred_ajena'][2])
T = {e: lee(e) for e in ['con'] + RIV + ['ora'] + ABL + ['con100', 'ric100', 'mix100']}; T = {e: v for e, v in T.items() if v}; C = T['con']
aj = lambda f: f['ajena']; no = lambda f: not f['ajena']
print('mundos con error:', {e: sum('error' in f for v in V.values() for f in v) for e, V in T.items()})
fam = sorted({f['tipo'] for v in C.values() for f in v if f['ajena']}); C1 = {}
for g in fam: q = [bool(alarma(f)) for v in C.values() for f in v if f['tipo'] == g]; C1[g] = 100 * np.mean(q)
m1 = np.mean(list(C1.values())); fa = [bool(alarma(f)) for v in C.values() for f in v if not f['ajena']]
print(f"\nC1 alarma en ajenos, media de {len(fam)} familias: {m1:.1f} %  -> {'PASA' if m1 >= 50 else 'FALLA'}   peor familia {min(C1.values()):.0f} %")
print(f"C2 falsas alarmas: {sum(fa)} de {len(fa)} = {100 * np.mean(fa):.2f} %, limite superior {cp(sum(fa), len(fa))[1]:.2f} %  -> {'PASA' if np.mean(fa) <= .01 else 'FALLA'}")
P = {e: porvida(V, ok) for e, V in T.items() if '100' not in e}; ds = {e: dif(P['con'], P[e]) for e in RIV if e in P}
for e, (d, a, b) in ds.items(): print(f"C3 conjunto {pct(P['con']):.2f} % - {e} {pct(P[e]):.2f} % = {d:+.2f} puntos [{a:+.2f} a {b:+.2f}]" + ('   <- rival elegido en desarrollo' if e == PRINCIPAL else ''))
peor = min(ds, key=lambda e: ds[e][0]); print(f"C3 peor caso: {peor} -> {'PASA' if ds[peor][1] > 0 and ds[PRINCIPAL][1] > 0 else 'FALLA'}")
print('\nTodos: tareas (todas | ajenos | catalogo), prediccion en acciones ajenas, alarma ajenos | catalogo, CPU media y maxima')
for e, V in T.items():
    f = [x for v in V.values() for x in v]; cpu = [x['cpu'] for x in f if 'cpu' in x]
    print(f"  {e:14s} {pct(porvida(V, ok)):6.2f} | {pct(porvida(V, ok, aj)):6.2f} | {pct(porvida(V, ok, no)):6.2f}   pred_aj {pct(porvida(V, pa, aj)):5.1f}   alarma {100 * np.mean([bool(alarma(x)) for x in f if aj(x)]):5.1f} | {100 * np.mean([bool(alarma(x)) for x in f if no(x)]):4.1f}   CPU {np.mean(cpu):.2f} / {max(cpu):.1f}")
print('\nPor familia: alarma, tareas (conjunto, rivales, techo), prediccion en ajenas (conjunto, principal)')
for g in fam:
    q = lambda f: f['tipo'] == g; print(f"  {g:10s} alarma {C1[g]:5.1f}  tareas {pct(porvida(C, ok, q)):5.1f} " + ' '.join(f"{e} {pct(porvida(T[e], ok, q)):5.1f}" for e in RIV + ['ora'] if e in T) + f"   pred {pct(porvida(C, pa, q)):5.1f} / {pct(porvida(T[PRINCIPAL], pa, q)):5.1f}")
d = dif(porvida(C, ok, aj), porvida(T[PRINCIPAL], ok, aj)); print(f"\nSolo mundos ajenos, tareas frente al principal: {d[0]:+.2f} [{d[1]:+.2f} a {d[2]:+.2f}]")
d = dif(porvida(C, pa, aj), porvida(T[PRINCIPAL], pa, aj)); print(f"S1 prediccion en acciones ajenas frente al principal: {d[0]:+.1f} [{d[1]:+.1f} a {d[2]:+.1f}]")
W = [f for v in C.values() for f in v if f['ajena'] and 'error' not in f]; h = sum(len(set(alarma(f)) & set(f['acciones_ajenas'])) for f in W); t = sum(len(f['acciones_ajenas']) for f in W); m = sum(len(set(alarma(f)) - set(f['acciones_ajenas'])) for f in W)
print(f"S2 acciones ajenas senaladas: {h} de {t} ({100 * h / t:.1f} %); acciones normales senaladas por error en esos mundos: {m} de {6 * len(W) - t}")
print('S3 el conjunto menos cada version recortada (todas las tareas | tareas ajenas | prediccion en ajenas):')
for e in ABL:
    if e in T: print(f"  {e:14s} " + ' | '.join('%+.2f [%+.2f a %+.2f]' % dif(porvida(C, u, q), porvida(T[e], u, q)) for u, q in ((ok, lambda f: True), (ok, aj), (pa, aj))))
k3 = lambda a, b: (lambda f: a <= f['k'] < b); print('S4 primeros 3 mundos y ultimos 3 de cada vida (tareas):', ' '.join(f"{e} {pct(porvida(T[e], ok, k3(0, 3))):.2f} -> {pct(porvida(T[e], ok, k3(7, 10))):.2f};" for e in ('con', 'sin_memoria', PRINCIPAL) if e in T))
if 'con100' in T:
    X = porvida(T['con100'], ok); print('S5 con 100 unidades:', ' ; '.join('frente a %s %+.2f [%+.2f a %+.2f]' % (e, *dif(X, porvida(T[e], ok))) for e in ('ric100', 'mix100') if e in T))
for e in ('con', 'ric', 'mix'):
    V = lee(e + 'raras', 10)
    if V: f = [x for v in V.values() for x in v]; print(f"S6 excepciones raras, {e}: alarma {sum(bool(alarma(x)) for x in f)} de {len(f)}, tareas {pct(porvida(V, ok)):.1f} %")
c = [f['cpu'] for v in C.values() for f in v if 'cpu' in f]; print(f"S7 CPU por mundo: media {np.mean(c):.2f} s (tope 6), maximo {max(c):.1f} s (tope 20), por encima de 20: {sum(x > 20 for x in c)}")
