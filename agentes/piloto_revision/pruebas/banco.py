"""Prueba prerregistrada. Uso: banco.py ESCENARIO SENSIBILIDAD REPS DESDE [votos.npz]   (escenarios S1..S6, cifar, digitos)
Usa las mismas funciones que el cliente: Regla, elegir y cota_errores de revision.py."""
import sys, os, json, random, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from revision import Regla, elegir, cota_errores, limite_inferior
esc, sens, reps, desde = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
S = lambda x: 1 / (1 + np.exp(-x)); Lg = lambda p: np.log(p / (1 - p)); METODOS = ('P', 'L+', 'L', 'A+', 'A', 'L0'); N, CUPO, AZAR = (160, 40, 24) if esc == 'digitos' else (400, 100, 60)
COSTES = [1, 1, 1, 1, 1, 3, 3, 3, 10, 20]        # CIFAR-10H y dígitos: se reparten al azar entre clases; la de 20 es «siempre persona»

def simulado(g):
    n = 10 * N; tipo = g.choice(8, n, p=[.03, .2, .2, .17, .15, .1, .05, .1]); err = np.clip(g.beta(.5, 9, n), 1e-6, .95); conf = 1 - err; malo = tipo == 7; sem2 = np.arange(n) >= 5 * N
    if esc == 'S2': conf = S(2 * Lg(np.clip(conf, .01, 1 - 1e-6)) + 1)
    if esc == 'S4': err = g.permutation([.01, .02, .03, .05, .08, .12, .02, .05])[tipo]
    if esc in ('S3', 'S5'): b = malo if esc == 'S3' else malo & sem2; err = np.where(b, .3, err); conf = np.where(malo, 1 - g.beta(1, 60, n), conf)
    if esc == 'S6': err = err * .06; conf = 1 - err
    e = g.random(n) < err; det = np.where(e, g.random(n) < sens, False)              # detectado por el proceso persona + árbitro
    tabla = {str(i): (c, i == 0) for i, c in enumerate([20, 1, 1, 1, 1, 3, 10, 3])}
    return tipo, conf, e, det, det, e & ~det, tabla, g.binomial(60, sens)

if esc == 'cifar':
    z = np.load(sys.argv[5]); A, I, L, T = (z[k].astype(np.int64) for k in 'AILT'); ver = np.zeros(10000, int); ver[I] = T
def votos_barajados(g):
    k = np.lexsort((g.random(len(I)), I)); i, l = I[k], L[k]; ini = np.searchsorted(i, np.arange(10000)); return np.stack([l[ini + j] for j in range(7)], 1)
def proceso(dec, r, a):    # discrepancia -> árbitro; si el árbitro coincide con el sistema se mantiene; si no, vale lo que diga el árbitro
    mal = (r != dec) & (a != dec); return mal, np.where(mal, a, dec)
def cifar(g):
    V = votos_barajados(g); C = np.stack([(V[:, :3] == c).sum(1) for c in range(10)], 1); dec = (C + g.random(C.shape) * .5).argmax(1); conf = C.max(1) / 3
    mal, fin = proceso(dec, V[:, 3], V[:, 4]); o = g.permutation(10000); lote, fuera = o[:4000], o[4000:]; e = dec != ver
    reales = g.permutation(fuera[e[fuera]]); otros, _ = proceso(dec, V[:, 5], V[:, 6]); hallados = g.permutation(fuera[(e & otros)[fuera]]); inv = g.permutation(fuera)[:60]; falsa = (ver[inv] + g.integers(1, 10, 60)) % 10
    ctrl = [(int(mal[reales[:60]].sum()), len(reales[:60])), (int(proceso(falsa, V[inv, 3], V[inv, 4])[0].sum()), 60), (int(mal[hallados[:60]].sum()), len(hallados[:60]))]
    c = g.permutation(COSTES); tabla = {str(i): (int(x), x == 20) for i, x in enumerate(c)}; q = lote
    return dec[q], conf[q], e[q], mal[q], (e & mal)[q], (fin != ver)[q], tabla, ctrl

if esc == 'digitos':
    from sklearn.datasets import load_digits; from sklearn.linear_model import LogisticRegression; DX, DY = load_digits(return_X_y=True); DX = DX / 16
def digitos(g):
    o = g.permutation(len(DY)); a, b = o[:150], o[150:1750]; m = LogisticRegression(max_iter=300).fit(DX[a], DY[a]); q = m.predict_proba(DX[b]); assert np.isfinite(q).all(); dec = m.classes_[q.argmax(1)]; e = dec != DY[b]
    c = g.permutation(COSTES); return dec, q.max(1), e, e, e, np.zeros(len(b), bool), {str(i): (int(x), x == 20) for i, x in enumerate(c)}, None

salida = []
for rep in range(desde, desde + reps):
    g = np.random.default_rng(1000 + rep); tipo, conf, e, hall, _, tras, tabla, ctrl = {'cifar': cifar, 'digitos': digitos}.get(esc, simulado)(g)
    # e = error real; hall = la revisión lo marca como error; tras = la respuesta sigue mal después de revisarla
    ts = [str(t) for t in tipo]; cf = conf.tolist(); cos = np.array([tabla[t][0] for t in ts]); gra = cos >= 3; siem = np.array([tabla[t][1] for t in ts]); W2 = np.arange(5 * N, 10 * N); fila = dict(rep=rep, tasa=float(e[W2].mean()), grave=float((e & gra)[W2].mean()))
    if ctrl is not None and esc == 'cifar': fila['controles'] = ctrl
    for m in METODOS:
        rng = random.Random(rep * 100 + METODOS.index(m)); regla = Regla(); tab = tabla if m in ('P', 'L+', 'A+', 'L0') else {k: (1, v[1]) for k, v in tabla.items()} if m == 'L' else {k: (1, False) for k in tabla}
        azar = 0 if m == 'L0' else CUPO if m[0] == 'A' else AZAR; hist = []; TT = []; rev = np.zeros(10 * N, bool); mu = np.zeros(10 * N, bool); lim = None
        if m == 'L0': tab = {k: (1, v[1]) for k, v in tabla.items()}
        for t in range(10):
            ix = range(t * N, (t + 1) * N); az = max(0, CUPO - int(siem[t * N:(t + 1) * N].sum())) if m == 'A+' else azar
            if m == 'P' and t == 5: regla = Regla.aprender(hist)
            d, s, M = elegir([(i, ts[i], cf[i]) for i in ix], CUPO, az, regla, tab, rng); sel = list(d) + list(s); rev[sel] = True; mu[list(s)] = True
            if t < 5: hist += [(cf[i], ts[i], int(hall[i])) for i in sel]
            else: TT.append((M, len(s)))
            if t == 9 and m == 'L0': lim = not any(hall[i] and gra[i] for i in sel)
        queda = np.where(rev, tras, e)[W2]; r = dict(coste=float((queda * cos[W2]).sum()), errores=int(queda.sum()), graves=int((queda & gra[W2]).sum()), revisados=int(rev[W2].sum()))
        if m == 'L0':
            nr = ~rev[W2]; r.update(limpio=bool(lim), tasa_grave_no_rev=float((e & gra)[W2][nr].mean()))
        else:
            # población del certificado: casos no elegidos a propósito en la semana 2; quedan errores no corregidos (los de la muestra no detectados cuentan)
            dirigido = rev & ~mu; pob = ~dirigido[W2]; Mt = int(pob.sum()); assert Mt == sum(a for a, _ in TT); r['poblacion'] = Mt
            for nom, f in (('todos', np.ones(10 * N, bool)), ('graves', gra)):
                k = int((hall & f & mu)[W2].sum()); real = int((np.where(mu & hall, False, e) & f)[W2][pob].sum()); val = []
                pares = [(None, None)] if (sens == 1 and esc != 'cifar') else [(ctrl, 60)] if esc != 'cifar' else ctrl + [(None, None)]
                for ok, n in pares: u = cota_errores(k, TT, .05 if ok is None else .04, 1.0 if ok is None else limite_inferior(ok, n, .01)); val.append(u)
                r['cert_' + nom] = dict(real=real, cotas=val, k=k)
        fila[m] = r
    salida.append(fila)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brutos'); os.makedirs(d, exist_ok=True); json.dump(salida, open(os.path.join(d, f'{esc}_{sens:g}_{desde:04d}.json'), 'w'))
print(esc, sens, desde, 'hecho', flush=True)
