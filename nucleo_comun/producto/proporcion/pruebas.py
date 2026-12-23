import json, random, subprocess, time, itertools, sys
import numpy as np, productor as P, verificador as V
ET = sys.argv[1]                               # etapas: fuerza, ventanas, resto (cada una con su turno)
sal = open(f'resultados_{ET}.txt', 'w')
def di(*a): s = ' '.join(map(str, a)); print(s, flush=True); sal.write(s + '\n'); sal.flush()
lote = []; veredicto = []
def ver(pb, cb): r = V.verifica(pb, cb); lote.append(json.dumps([pb.decode(), cb.decode()])); veredicto.append(r[0]); return r
rng = random.Random(7); T0 = time.time()
if ET == 'fuerza':
    # 1. Solidez por fuerza bruta: la verdad se obtiene enumerando estados, sin usar la teoría
    ac = fal = bue = just = just1 = tot = 0
    for _ in range(150):
        n = 5; X = np.array(list(itertools.product(range(3), repeat=n))); costes = [rng.randint(1, 4) for _ in range(n)]; F = []
        for _ in range(rng.randint(1, 3)):
            I = sorted(rng.sample(range(n), rng.randint(2, n))); w = [rng.choice([-3, -2, -1, 1, 2, 3]) for _ in I]; F.append(dict(i=I, w=w, t=rng.randint(-3, 5)))
        Y = np.array([[int(X[:, f['i']][e] @ f['w'] >= f['t']) for f in F] for e in range(len(X))]); yid = np.unique(Y, axis=0, return_inverse=True)[1].ravel()
        mini = np.full(len(X), 10**6); prueba = {}
        for S in itertools.chain.from_iterable(itertools.combinations(range(n), r) for r in range(n + 1)):
            g = np.unique(X[:, S], axis=0, return_inverse=True)[1].ravel() if S else np.zeros(len(X), int)
            lo = np.full(g.max() + 1, 99); hi = np.full(g.max() + 1, -1); np.minimum.at(lo, g, yid); np.maximum.at(hi, g, yid); ok = (lo == hi)[g]; prueba[S] = ok
            mini = np.where(ok, np.minimum(mini, sum(costes[i] for i in S)), mini)
        pb = P.problema(n=n, dominio=[0, 2], costes=costes, tipo='umbrales', filas=F)
        for e in rng.sample(range(len(X)), 4):
            resp = ''.join(map(str, Y[e])); val = [S for S in prueba if prueba[S][e]]; S = min(val, key=len) if rng.random() < .5 else rng.choice(val)
            cb = P.certifica(pb, resp, [(i, int(X[e, i])) for i in S]); bueno = json.loads(cb)
            for k in range(8):
                c = json.loads(cb)
                if k: 
                    op = rng.randrange(6)
                    if op == 0 and c['leido']: c['leido'].pop(rng.randrange(len(c['leido'])))
                    if op == 1: c['suelo']['L'] += rng.randint(1, 3)
                    if op == 2: c['suelo']['y'] = [[j, rng.randint(0, c['suelo']['den'])] for j in range(len(F))]; c['suelo']['L'] = rng.randint(1, sum(costes))
                    if op == 3 and c['leido']: q = rng.choice(c['leido']); q[1] = rng.randrange(3)
                    if op == 4: j = rng.randrange(len(resp)); c['respuesta'] = resp[:j] + str(1 - int(resp[j])) + resp[j + 1:]
                    if op == 5: R = rng.sample(range(n), rng.randint(0, n)); c['leido'] = [[i, int(X[e, i])] for i in R]
                ok, r = ver(pb, P.sella(c)); comp = np.ones(len(X), bool)
                for i, v in c['leido']: comp &= X[:, i] == v
                cierto = all(''.join(map(str, y)) == c['respuesta'] for y in np.unique(Y[comp], axis=0)) and mini[comp].min() >= c['suelo']['L']
                tot += 1; ac += ok; fal += ok and not cierto
                if not k: bue += ok; just += c['suelo']['L'] == mini[comp].min(); just1 += 1
    di(f'1. fuerza bruta: {tot} certificados, {ac} aceptados, {fal} aceptados falsos; {bue}/{just1} legítimos aceptados; suelo exacto (= mejor mínimo posible) en {just}/{just1}')
if ET == 'ventanas':
    # 2. Ventanas
    nr = np.random.default_rng(1); w, k, n = 20, 5, 2000
    for p in (.05, .25, .5):
        for rep in range(3):
            x = (nr.random(n) < p).astype(int); pb = P.problema(n=n, dominio=[0, 1], costes=1, tipo='ventanas', ancho=w, k=k)
            r, le = P.lee_ventanas(x, w, k); _, iz = P.lee_ventanas(x, w, k, False); t = time.perf_counter(); cb = P.certifica(pb, r, le); tp = time.perf_counter() - t
            t = time.perf_counter(); ok, v = ver(pb, cb); tv = time.perf_counter() - t; C = P.suelo(json.loads(pb), r, {i: int(a) for i, a in enumerate(x)})['L']
            t = time.perf_counter(); s = np.convolve(x, np.ones(w, int), 'valid') >= k; tr = time.perf_counter() - t; assert r == ''.join(map(str, s.astype(int))) and ok, v
            di(f'2. ventanas p={p}: leído {len(le)} (izq-der {len(iz)}) de {n}; suelo sin conocer lo no leído {v["suelo"]}, conociéndolo todo {C}; L/Q {v["suelo"]/len(le):.3f}; {len(cb)} B; fabricar {tp*1e3:.0f} ms, comprobar {tv*1e3:.0f} ms, recalcular {tr*1e3:.2f} ms')
            if rep == 0 and p == .25: open('ejemplos/ventanas_problema.json', 'wb').write(pb); open('ejemplos/ventanas_certificado.json', 'wb').write(cb)
if ET == 'resto':
    # 3. Clasificador de dígitos (argmax lineal entero)
    from sklearn.datasets import load_digits; from sklearn.linear_model import LogisticRegression
    import warnings; warnings.filterwarnings('ignore')
    D = load_digits(); X = D.data.astype(int); perm = np.random.default_rng(0).permutation(len(X)); a, e = perm[:900], perm[900:]
    m = LogisticRegression(C=.01, max_iter=300).fit(X[a], D.target[a]); W = np.rint(m.coef_ * 1000).astype(np.int64); b = np.rint(m.intercept_ * 1000).astype(np.int64)
    orden = np.argsort(-W.std(0)); pb = P.problema(n=64, dominio=[0, 16], costes=1, tipo='argmax', W=W.tolist(), b=b.tolist()); Q, Qf, L, B, tv = [], [], [], [], []
    for i in e[:150]:
        c, le = P.lee_argmax(X[i], W, b, 16); cf, lf = P.lee_argmax(X[i], W, b, 16, orden); assert c == cf == int(np.argmax(W @ X[i] + b))
        cb = P.certifica(pb, c, le); t = time.perf_counter(); ok, v = ver(pb, cb); tv.append(time.perf_counter() - t); assert ok, v; Q.append(len(le)); Qf.append(len(lf)); L.append(v['suelo']); B.append(len(cb))
    di(f'3. dígitos (150 de examen, acierto del modelo completo {(np.argmax(X[e]@W.T+b,1)==D.target[e]).mean():.3f}): leído medio {np.mean(Q):.1f} de 64, orden fijo {np.mean(Qf):.1f}, suelo medio {np.mean(L):.1f}; L/Q mediana {np.median(np.array(L)/Q):.3f}; adaptativo pierde en {(np.array(Q)>Qf).sum()}; mínimo exacto en {(np.array(L)==Q).sum()}; {np.mean(B):.0f} B; comprobar {np.median(tv)*1e3:.2f} ms')
    open('ejemplos/digitos_problema.json', 'wb').write(pb); open('ejemplos/digitos_certificado.json', 'wb').write(cb)
    # 4. Datos sellados y ataques, sobre la última imagen
    x = X[i]; raiz, prueba = P.merkle(x, b'clave de ejemplo'); p2 = json.loads(pb); p2['raiz'] = raiz; pb2 = P.sella(p2); cb2 = P.certifica(pb2, c, le, ancla=[prueba(j) for j, _ in le]); assert ver(pb2, cb2)[0]
    di(f'4. certificado sellado {len(cb2)} B frente a {len(cb)} B; imagen entera 64 B')
    open('ejemplos/sellado_problema.json', 'wb').write(pb2); open('ejemplos/sellado_certificado.json', 'wb').write(cb2)
    def ataque(nom, pb, cb, f):
        q = json.loads(cb); f(q); ok, r = ver(pb, P.sella(q)); di(f'   {nom}: {"ACEPTADO" if ok else "rechazado"} ({r if not ok else "sin aviso"})')
    def mentir(q):                                     # cambia una lectura de forma que la conclusión sigue saliendo
        for l in q['leido']:
            d = W[c, l[0]] - W[:, l[0]]
            if (d >= 0).all() and l[1] < 16: l[1] = 16; q['suelo'] = dict(den=1, y=[], L=0); return
        for l in q['leido']:
            for v in range(17):
                z = json.loads(json.dumps(q)); [t for t in z['leido'] if t[0] == l[0]][0][1] = v
                z['suelo'] = dict(den=1, y=[], L=0); z.pop('ancla', 0)
                if v != l[1] and V.verifica(pb, P.sella({**z, 'problema_sha256': json.loads(cb)['problema_sha256']}))[0]: l[1] = v; q['suelo'] = z['suelo']; return
        raise SystemExit('no se encontró mentira coherente')
    for nom, f in [('quitar una lectura', lambda q: q['leido'].pop()), ('subir el suelo en 1', lambda q: q['suelo'].update(L=q['suelo']['L'] + 1)), ('otra clase', lambda q: q.update(respuesta=(c + 1) % 10)), ('peso negativo', lambda q: q['suelo']['y'][0].__setitem__(1, -5)), ('lectura repetida', lambda q: q['leido'].append(q['leido'][0])), ('valor fuera de rango', lambda q: q['leido'][0].__setitem__(1, 99)), ('otro problema', lambda q: q.update(problema_sha256='0' * 64)), ('lectura inventada coherente, sin sello', mentir)]: ataque(nom, pb, cb, f)
    ataque('lectura inventada coherente, con sello', pb2, cb2, mentir)
    # 5. Riesgo
    def riesgo(f_real, n):
        N = 100000; malos = set(np.random.default_rng(5).choice(N, f_real, replace=False).tolist()); pr = P.problema(tipo='riesgo', N=N, n=n, riesgo=[1, 100], delta=[1, 20], semilla='faro-2026-12-23')
        reg = [int.from_bytes(V.sha(f'faro-2026-12-23|{j}'.encode()), 'big') % N for j in range(n)]
        return pr, P.sella(dict(formato='basta-certificado/1', problema_sha256=P.hashlib.sha256(pr).hexdigest(), registro=[[j, int(j in malos)] for j in reg]))
    for fr, n in ((200, 1000), (200, 298), (0, 298), (0, 299), (1500, 1000)):
        pr, cr = riesgo(fr, n); t = time.perf_counter(); r = ver(pr, cr); di(f'5. riesgo real {fr/1000:.1f} %, muestra {n}: {r}, {(time.perf_counter()-t)*1e3:.1f} ms')
        if n == 1000 and fr == 200: open('ejemplos/riesgo_problema.json', 'wb').write(pr); open('ejemplos/riesgo_certificado.json', 'wb').write(cr); ataque('esconder casos malos eligiendo otros', pr, cr, lambda q: q['registro'][0].__setitem__(0, 1))
# 6. Acuerdo entre verificadores
import os, tempfile
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False) as g: g.write('\n'.join(lote))
js = [json.loads(l) for l in subprocess.run(['node', 'verificador.js', '--lote', g.name], capture_output=True, text=True, check=True).stdout.split('\n') if l]; os.unlink(g.name)
di(f'6. acuerdo Python/JavaScript: {sum(a == b[0] for a, b in zip(veredicto, js))}/{len(veredicto)}; mediana en JavaScript {np.median([b[2] for b in js]):.2f} ms'); di(f'total {time.time()-T0:.1f} s')
