import sys, json, re, subprocess, ctypes, random, itertools, math, time
B = sys.argv[1]; sys.path.insert(0, B); sys.dont_write_bytecode = True
import numpy as np, nucleo as N, banco, ad_documentos, ad_votos
out = {}
def guarda(k, v): out[k] = v; json.dump(out, open('resultados.json', 'w'), indent=1, ensure_ascii=False, default=float); print(k, json.dumps(v, ensure_ascii=False, default=float), flush=True)
d = json.load(open(B + '/politica_documentos.json')); T, Q = d['arboles'][0], d['q']; NOM = ['parar'] + d['nombres']
ENT = {6, 7, 8, 10, 11, 12}; esc = [1 if j in ENT else 1 << 14 for j in range(13)]
def dec(q): m = min(q[1], q[2]); return 0 if q[0] <= m else (1 if q[1] <= q[2] else 2)       # acciones: siempre las dos o ninguna, 'enlace' primero

# --- 1. precálculo: Q fuera, tests implicados fuera, ramas iguales unidas
def construye(podar):
    ids = {}; nod = []
    def rec(t, lo, hi):
        j, c, a, b = T[t]
        if j < 0: return ('h', dec(Q[a]))
        if podar and hi[j] <= c: return rec(a, lo, hi)
        if podar and lo[j] >= c: return rec(b, lo, hi)
        A = rec(a, lo, {**hi, j: min(c, hi[j])}); D = rec(b, {**lo, j: max(c, lo[j])}, hi)
        if podar and A == D: return A
        k = (j, c, A, D)
        if not podar or k not in ids: ids[k] = len(nod); nod.append(k)
        return ('n', ids[k])
    r = rec(0, {j: -math.inf for j in range(13)}, {j: math.inf for j in range(13)}); return nod, r
crudo, rc = construye(False); red, rr = construye(True)
def orden(nod, r):                                                       # raíz primero
    m = {}; L = []
    def v(x):
        if x[0] == 'n' and x[1] not in m: m[x[1]] = len(L); L.append(x[1]); v(nod[x[1]][2]); v(nod[x[1]][3])
    v(r); e = lambda x: 250 + x[1] if x[0] == 'h' else m[x[1]]
    return [(nod[i][0], nod[i][1], e(nod[i][2]), e(nod[i][3])) for i in L]
C1, C2 = orden(crudo, rc), orden(red, rr); assert len(C1) < 250
# --- cota inferior: umbrales que cualquier árbol equivalente en todo R^13 tiene que preguntar
hojas = []
def cajas(t, lo, hi):
    j, c, a, b = T[t]
    if j < 0: hojas.append((lo, hi, dec(Q[a]))); return
    if c > lo[j]: h = hi.copy(); h[j] = min(h[j], c); cajas(a, lo, h)
    if c < hi[j]: l = lo.copy(); l[j] = max(l[j], c); cajas(b, l, hi)
cajas(0, np.full(13, -np.inf), np.full(13, np.inf)); nec = set()
for (l, h, a), (l2, h2, b) in itertools.permutations(hojas, 2):
    if a != b:
        for j in np.flatnonzero(h == l2):
            o = np.arange(13) != j
            if (np.maximum(l, l2)[o] < np.minimum(h, h2)[o]).all(): nec.add((int(j), float(h[j])))
prof = lambda C, i=0: 0 if i >= 250 else 1 + max(prof(C, C[i][2]), prof(C, C[i][3]))
guarda('arbol', dict(nodos_original=len(T), preguntas_original=len(C1), preguntas_reducido=len(C2), umbrales_distintos_reducido=len({(j, c) for j, c, _, _ in C2}), cota_inferior=len(nec), profundidad=prof(C2), hojas_por_decision=np.bincount([dec(q) for q in Q[:160]]).tolist()))

# --- 2. código C
arr = lambda t, n, v: f'static const {t} {n}[]={{{",".join(map(str, v))}}};\n'
H = '#include <stdint.h>\n'; f = lambda x: repr(float(np.float32(x))) + 'f'; ent = lambda j, c: math.floor(c * esc[j])
S = {}
S['literal'] = H + 'typedef struct{float c;int16_t j;uint16_t a,b;}Nodo;\nstatic const Nodo T[]={' + ','.join(f'{{{f(c)},{j},{a},{b}}}' for j, c, a, b in T) + '};\nstatic const float Q[][3]={' + ','.join('{' + ','.join(f(v) for v in q) + '}' for q in Q) + '};\nint decide(const float*x){int t=0;while(T[t].j>=0)t=x[T[t].j]<=T[t].c?T[t].a:T[t].b;const float*q=Q[T[t].a];float m=q[2]<q[1]?q[2]:q[1];return q[0]<=m?0:q[1]<=q[2]?1:2;}\n'
def tabla(C, tipo, val): return H + arr(tipo, 'U', [val(j, c) for j, c, _, _ in C]) + arr('uint8_t', 'J', [n[0] for n in C]) + arr('uint8_t', 'I', [n[2] for n in C]) + arr('uint8_t', 'D', [n[3] for n in C]) + f'int decide(const {tipo}*x){{unsigned t=0;while(t<250)t=x[J[t]]<=U[t]?I[t]:D[t];return t-250;}}\n'
S['sin_Q_float'] = tabla(C1, 'float', lambda j, c: f(c)); S['reducida_float'] = tabla(C2, 'float', lambda j, c: f(c)); S['reducida_int16'] = tabla(C2, 'int16_t', ent)
def si(x): return f'return {x[1]};' if x[0] == 'h' else (lambda n: f'if(x[{n[0]}]<={ent(n[0], n[1])}){{{si(n[2])}}}else{{{si(n[3])}}}')(red[x[1]])
S['si_no_int16'] = H + 'int decide(const int16_t*x){' + si(rr) + '}\n'
S['un_umbral'] = H + f'int decide(const int16_t*x){{return x[5]<={math.floor(.37 * 16384)}?0:1;}}\n'
S['votos_completo'] = H + 'static uint8_t v[10];\nvoid empieza(void){for(int i=0;i<10;i++)v[i]=0;}\nint voto(unsigned k){v[k]++;unsigned a=0,b=0;for(int i=0;i<10;i++){if(v[i]>a){b=a;a=v[i];}else if(v[i]>b)b=v[i];}return a-b>=3;}\nint gana(void){int g=0;for(int i=1;i<10;i++)if(v[i]>v[g])g=i;return g;}\n'
def audita(r):                                                           # logaritmos en 1/256, redondeados hacia abajo: nunca más riqueza que la real
    b = [k / r for k in (.1, .2, .4, .7)]; bien = [math.floor(256 * math.log(1 - x * r)) for x in b]; mal = [math.floor(256 * math.log(1 + x * (1 - r))) for x in b]
    return bien, mal, math.ceil(256 * math.log(4 * 20))
bi, ma, top = audita(.02)
S['auditoria'] = H + 'static int32_t w[4];static uint8_t alarma;\n' + arr('int16_t', 'P', bi + ma) + f'int audita(int fallo){{for(int i=0;i<4;i++){{if(w[i]>-2000000000)w[i]+=P[fallo?i+4:i];if(w[i]>={top})alarma=1;}}return alarma;}}\n'
tam = {}
for n, s in S.items():
    open(n + '.c', 'w').write(s)
    for cpu, tg in (('m0plus', 'thumbv6m-none-eabi'), ('m4', 'thumbv7em-none-eabi')):
        subprocess.run(['clang', '-target', tg, '-mcpu=cortex-' + cpu, '-Os', '-ffreestanding', '-fno-unwind-tables', '-fstack-usage', '-c', n + '.c', '-o', f'{n}.{cpu}.o'], check=True)
        h = subprocess.run(['objdump', '-h', f'{n}.{cpu}.o'], capture_output=True, text=True).stdout; z = {}
        for m in re.finditer(r'^\s*\d+ (\.(?:text|rodata|data|bss)\S*)\s+([0-9a-f]{8})', h, re.M): z[m[1].split('.')[1]] = z.get(m[1].split('.')[1], 0) + int(m[2], 16)
        sy = subprocess.run(['objdump', '-t', f'{n}.{cpu}.o'], capture_output=True, text=True).stdout
        pila = max(int(l.split('\t')[1]) for l in open(f'{n}.{cpu}.su'))
        tam[n + '.' + cpu] = dict(codigo=z.get('text', 0), tablas=z.get('rodata', 0) + z.get('data', 0), programa=z.get('text', 0) + z.get('rodata', 0) + z.get('data', 0), ram=z.get('bss', 0) + z.get('data', 0), pila=pila, faltan=sorted({l.split()[-1] for l in sy.splitlines() if '*UND*' in l and l.split()[-1] != '*UND*'}))
    subprocess.run(['clang', '-Os', '-shared', '-o', n + '.dylib', n + '.c'], check=True)
guarda('tamano', tam); guarda('json_bytes', len(open(B + '/politica_documentos.json').read()))
lib = {n: ctypes.CDLL(f'./{n}.dylib') for n in S}

# --- 3. igualdad con nucleo.py
ad = ad_documentos.Documentos(B + '/datos/documentos.jsonl.gz'); pol = N.Politica(**d)
des = [i for i in range(len(ad.R)) if banco.hashlib.sha256(('nucleo-comun-20261223-' + ad.R[i]['id']).encode()).hexdigest() and int(banco.hashlib.sha256(('nucleo-comun-20261223-' + ad.R[i]['id']).encode()).hexdigest(), 16) % 2 == 0]; se = set(des); exa = [i for i in range(len(ad.R)) if i not in se]
F = {n: (ctypes.c_float * 13) for n in ('literal', 'sin_Q_float', 'reducida_float')}; V16 = ctypes.c_int16 * 13
def aplica(n, x):
    if n in F: return lib[n].decide(F[n](*x))
    v = [math.floor(a * esc[j]) for j, a in enumerate(x)]; assert all(-32768 <= a < 32768 for a in v), x
    return lib[n].decide(V16(*v))
def py(x): return dec(Q[N.celda(T, x)])
arboles = ['literal', 'sin_Q_float', 'reducida_float', 'reducida_int16', 'si_no_int16', 'un_umbral']
def recorre(casos, elige):
    g = fa = 0; fin = []; X = []
    for c in casos:
        n = N.Nodo(ad, ad.inicio(c), 0, 0.0)
        while n.acc:
            X.append(n.x); a = elige(n)
            if a == 0: break
            n = n.hijo(ad, NOM[a])
        g += n.g; fa += n.f; fin.append(n.e[1])
    return g / len(casos), int(fa), fin, X
t0 = time.time(); g0, f0, e0, X0 = recorre(exa, lambda n: 0 if (a := pol.decide(n)) is None else NOM.index(a)); XM = max(max(abs(v) for v in x) for x in X0)
res = dict(python=dict(coste=g0, fallos=f0, casos=len(exa), decisiones=len(X0), comparaciones_media=float(np.mean([sum(1 for _ in camino(x)) for x in X0])) if 'camino' in globals() else None))
for n in arboles:
    g, fa, e, X = recorre(exa, lambda q: aplica(n, q.x)); res[n] = dict(coste=g, fallos=fa, finales_distintos=sum(a != b for a, b in zip(e, e0)), decisiones_distintas=sum(aplica(n, x) != py(x) for x in X0))
res['segundos'] = time.time() - t0; guarda('examen', res)
# misma mitad de prueba que usó el núcleo para certificar (45 % de desarrollo)
casos = list(des); random.Random(0).shuffle(casos); cal = casos[int(.55 * len(casos)):]; r = {}
for n, el in (('python', lambda q: 0 if (a := pol.decide(q)) is None else NOM.index(a)), ('reducida_int16', lambda q: aplica('reducida_int16', q.x))):
    g, fa, e, _ = recorre(cal, el); r[n] = dict(casos=len(cal), fallos=fa, coste=g, cota=N.cota(fa, len(cal), .05 / 3)); r[n + '_fin'] = e
guarda('certificacion', dict(python=r['python'], int16=r['reducida_int16'], finales_distintos=sum(a != b for a, b in zip(r['python_fin'], r['reducida_int16_fin']))))
# puntos al azar, mitad pegados a los umbrales
rg = random.Random(1); U = [(j, c) for j, c, _, _ in T if j >= 0]; dif = dict.fromkeys(arboles[:5], 0); M = 40000
for i in range(M):
    x = [float(rg.randrange(0, 1500 if j == 12 else 11)) if j in ENT else rg.random() * 1.5 for j in range(13)]
    if i % 2:
        for j, c in rg.sample(U, 6): x[j] = c + (rg.choice((-1, 0, 1)) if j in ENT else rg.choice((-1, 0, 1)) * 10 ** rg.uniform(-9, -2))
    p = py(x)
    for n in dif: dif[n] += aplica(n, x) != p
guarda('azar', dict(puntos=M, distintas=dif))
# --- 4. votos y auditoría
av = ad_votos.Votos(B + '/datos/votos.npz'); _, ex = banco.reparto('votos', av); L = lib['votos_completo']; mal = 0; g = fa = 0; pv = N.Politica(**json.load(open(B + '/politica_votos.json')))
for c in ex:
    L.empieza(); k = 0
    for v in av.v[c]:
        k += 1
        if L.voto(int(v)): break
    w = L.gana(); g += k; fa += w not in av.gana[c]
    if c % 10 == 0: n = pv.corre(av, N.Nodo(av, av.inicio(c), 0, 0.0)); mal += (n.n, n.e[2].index(max(n.e[2]))) != (k, w)
guarda('votos', dict(casos=len(ex), votos_media=g / len(ex), fallos=fa, distintos_de_python_en_1_de_10=mal))
A = {}
for p in (.01, .02, .06, .1):
    alC = []; alP = []; antes = 0
    for s in range(200):
        rr_ = random.Random(s); w = [0] * 4; e = [1.0] * 4; tc = tp = None
        for t in range(1, 1501):
            q = rr_.random() < p
            for i in range(4): w[i] += (ma if q else bi)[i]; e[i] *= 1 + (.1, .2, .4, .7)[i] / .02 * (q - .02)
            if tc is None and max(w) >= top: tc = t
            if tp is None and sum(e) / 4 >= 20: tp = t
            if tc and tp: break
        antes += tc is not None and (tp is None or tc < tp); alC.append(tc or 1e9); alP.append(tp or 1e9)
    A[p] = dict(avisos_entero=sum(x < 1e9 for x in alC), avisos_python=sum(x < 1e9 for x in alP), mediana_entero=float(np.median(alC)), mediana_python=float(np.median(alP)), entero_antes=antes)
guarda('auditoria', A)
# --- 5. memoria mínima de la regla «ventaja 3», con reloj externo y tope N (Myhill-Nerode por fuerza bruta)
def minimo(k, N_, m=3):
    niveles = [{(0,) * k}]; par = lambda c: (lambda o: o[0] - o[1] >= m)(sorted(c, reverse=True)); hj = lambda c, i: c[:i] + (c[i] + 1,) + c[i + 1:]
    for t in range(N_ - 1): niveles.append({h for c in niveles[-1] for i in range(k) if not par(h := hj(c, i))})
    sig = {}; R = []
    for t in range(N_ - 1, -1, -1):
        cl = {}; act = {}
        for c in niveles[t]:
            f_ = []
            for i in range(k):
                h = hj(c, i); f_.append(('g', h.index(max(h))) if par(h) or t + 1 == N_ else ('c', sig[h]))
            act[c] = cl.setdefault(tuple(f_), len(cl))
        sig = act; R.append((len(niveles[t]), len(cl)))
    return dict(maximo_cuentas=max(a for a, _ in R), maximo_minimo=max(b for _, b in R))
guarda('memoria_minima', {f'k={k},N={n}': minimo(k, n) for k, n in ((2, 8), (2, 20), (3, 8), (3, 14), (4, 8), (4, 12))})
