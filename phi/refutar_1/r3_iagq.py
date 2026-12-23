"""Refutacion de iag_q con programas propios. Partes: q30 | q22 | q13 | q08 | q14 | q04"""
import numpy as np, random, math, sys, json, itertools, statistics as st
from numba import njit
from time import perf_counter as T
np.seterr(all='ignore'); parte = sys.argv[1]; O = '/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals/'
if parte == 'q30':
    def inst(rng, k):
        o = []
        for _ in range(k):
            A = np.zeros((48, 24), np.int16)
            for f in A: f[rng.choice(24, 3, replace=False)] = 1
            b = A@rng.integers(0, 2, 24) % 2; o.append((A, b.astype(np.int64), rng.integers(0, 2, 24)))
        return o
    @njit
    def regla(A, b, x0, w, x):
        m, n = A.shape; r = np.zeros(m, np.int64); deg = np.zeros(n); age = np.zeros(n)
        for j in range(n): x[j] = x0[j]
        for i in range(m):
            s = 0
            for j in range(n): s += A[i, j]*x[j]; deg[j] += A[i, j]
            r[i] = (s-b[i]) % 2
        for t in range(150):
            if r.sum() == 0: return 0, t+1
            bj = -1; bv = -1e300
            for j in range(n):
                bad = 0
                for i in range(m): bad += A[i, j]*r[i]
                v = w[0]*bad+w[1]*(deg[j]-bad)+w[2]*(bad/(deg[j]+1))+w[3]*(age[j]/(t+1))
                if v > bv: bv = v; bj = j
            x[bj] ^= 1
            for i in range(m): r[i] ^= A[i, bj]
            for j in range(n): age[j] += 1
            age[bj] = 0
        return r.sum(), 150
    @njit
    def gauss(A, b, x):
        m, n = A.shape; piv = np.zeros(n, np.int64)
        for j in range(n): x[j] = 0
        for i in range(m):
            f = b[i] << n
            for j in range(n): f |= np.int64(A[i, j]) << j
            for j in range(n):
                if f >> j & 1:
                    if piv[j]: f ^= piv[j]
                    else: piv[j] = f; f = 0; break
            if f: return False
        for j in range(n-1, -1, -1):
            if piv[j]:
                v = piv[j] >> n & 1
                for k in range(j+1, n): v ^= (piv[j] >> k & 1) & x[k]
                x[j] = v
        return True
    x = np.zeros(24, np.int64)
    def corre(data, w):
        z = [regla(A, b, s, w, x) for A, b, s in data]; return sum(q[0] == 0 for q in z), sum(q[1] for q in z)/len(z), float(np.mean([q[0] for q in z]))
    res = []
    for s in [30]+list(range(200, 230)):
        g = np.random.default_rng(s); tr, te = inst(g, 20), inst(g, 100); base = np.array([1., -1, 0, 0]); cand = [base]+[g.normal(size=4) for _ in range(40)]
        rk = sorted([(corre(tr, w), i) for i, w in enumerate(cand)], key=lambda p: (-p[0][0], p[0][2], p[0][1])); w = cand[rk[0][1]]
        ok = 0
        for A, b, _ in te: ok += gauss(A, b, x) and not ((A@x-b) % 2).any()
        res.append((s, corre(te, base)[0], corre(te, w)[0], ok, rk[0][1] == 0))
        if s == 30:
            a = []; c = []
            for _ in range(9):
                t = T(); [regla(A, b, q, w, x) for A, b, q in te]; a.append(T()-t)
                t = T(); [gauss(A, b, x) for A, b, q in te]; c.append(T()-t)
            print('compilados los dos: regla', round(1e4*st.median(a), 2), 'us por caso; Gauss', round(1e4*st.median(c), 2), 'us por caso; razon', round(st.median(a)/st.median(c), 1))
            print('volteos de entrenamiento', sum(int(20*corre(tr, q)[1]) for q in cand))
    print('semilla 30 (base, elegida, Gauss):', res[0][1:4]); n = np.array([r[2] for r in res[1:]]); b = np.array([r[1] for r in res[1:]])
    print('30 semillas nuevas 200-229: elegida', sorted(n.tolist()), 'media', n.mean(), '| base media', b.mean(), '| >=56:', int((n >= 56).sum()), '| Gauss 100/100 en', sum(r[3] == 100 for r in res), 'de', len(res), '| gana la base como elegida', sum(r[4] for r in res[1:]))
if parte == 'q22':
    par = lambda v: v.bit_count() & 1
    def tareas(s, rep=.9, N=5000):
        r = random.Random(s); lib = [r.getrandbits(64) for _ in range(32)]; return [(r.choice(lib) if r.random() < rep else r.getrandbits(64), r.randrange(2)) for _ in range(N)]
    def original(TT, dl):
        r = random.Random(123); mem = set(); c = e = 0; V = math.ceil(math.log2(1/dl))
        for a, b in TT:
            c += 1; cand = list(mem)
            while len(cand) > 1: x = r.getrandbits(64); y = par(a & x); c += 1; cand = [z for z in cand if par(z & x) == y]
            p = cand[0] if cand else None
            if p is not None:
                for _ in range(V):
                    x = r.getrandbits(64); c += 1
                    if par(a & x) != par(p & x): p = None; break
            if p is None: p = a; c += 64; mem.add(p)
            e += p != a
        return c, e
    class Ec:                                        # ecuaciones independientes en forma escalonada
        def __init__(s): s.f = {}
        def red(s, x):
            while x:
                k = x.bit_length()-1
                if k not in s.f: return x
                x ^= s.f[k]
            return 0
        def pon(s, x):
            x = s.red(x)
            if x: s.f[x.bit_length()-1] = x
            return bool(x)
    def mia(TT, dl, modo):
        """modo 'rep': pesos por frecuencia (regla del revisor, escrita de nuevo). modo 'solo': ademas compara con CUALQUIER ley viva
        al reutilizar ecuaciones: tras m respuestas independientes, reaprender cuesta 64-m."""
        r = random.Random(9); mem = {}; tot = 0; c = e = pe = 0
        for a, b in TT:
            c0 = c; c += 1; E = Ec(); m = 0; p = None
            viv = [(math.ceil(math.log2(tot/k/dl)) if modo == 'rep' else math.ceil(math.log2(len(mem)/dl)), z) for z, k in mem.items()]
            while viv:
                if len(viv) == 1 and viv[0][0] <= m: p = viv[0][1]; break
                if min(viv)[0] >= 64: break
                x = r.getrandbits(64)
                if not E.pon(x): continue
                y = par(a & x); c += 1; m += 1; viv = [t for t in viv if par(t[1] & x) == y]
            if p is None: c += 64-m; p = a            # quedan 64-m incognitas
            mem[p] = mem.get(p, 0)+1; tot += 1; e += p != a; pe = max(pe, c-c0)
        return c, e, pe
    F = []
    for s in [42]+list(range(500, 506)):
        TT = tareas(s); F.append([original(TT, 1e-3), mia(TT, 1e-3, 'rep'), mia(TT, 1e-3, 'uni'), original(TT, 1e-6), mia(TT, 1e-6, 'rep')])
        print(s, 'd=1e-3 original', F[-1][0], 'con frecuencia', F[-1][1], 'sin frecuencia', F[-1][2], '| 1e-6 original', F[-1][3], 'con frecuencia', F[-1][4], flush=True)
    m = lambda k: np.mean([f[k][0] for f in F]); print('sin memoria 325000; ahorro original 1e-3', 1-m(0)/325000, ' 1e-6', 1-m(3)/325000, '| rival frente al original: con frecuencia', 1-m(1)/m(0), 'sin frecuencia', 1-m(2)/m(0), ' 1e-6', 1-m(4)/m(3))
    print('suelo aproximado (1 + log2 32 + log2 1/delta en las repetidas, 65 en las nuevas):', 5000*(.9*(1+5+math.log2(1e3))+.1*65))
    for rep in (0, .1, .2, .25, .3, .5): TT = tareas(77, rep, 2000); print('  repeticion', rep, 'original/sin memoria: 1e-3', round(original(TT, 1e-3)[0]/130000, 3), ' 1e-6', round(original(TT, 1e-6)[0]/130000, 3), '| rival 1e-3', round(mia(TT, 1e-3, 'rep')[0]/130000, 3))
    TT = tareas(5, .5, 4000); nv = len({a for a, _ in TT}); print('garantia con delta=.05: errores', original(TT, .05)[1], mia(TT, .05, 'rep')[1], 'de', nv, 'leyes nuevas (tope', .05*nv, ')')
if parte == 'q13':
    g = {}; exec(open(O+'iag_q13.py').read().split('rng=np.random')[0], g); H = np.array(sorted(int(h) for h in g['H']), np.int64)
    @njit
    def dp(H):
        n = 16; N = 3**n; cnt = np.zeros(N, np.uint16); S = np.zeros(N, np.uint16); W = np.zeros(N, np.uint8); P = np.array([3**i for i in range(n)])
        for h in H:
            k = 0
            for i in range(n): k += (h >> i & 1)*P[i]
            cnt[k] = 1
        dg = np.zeros(n, np.int64)
        for k in range(N):                     # digito 2 = sin preguntar; los hijos tienen indice menor
            if k:
                i = 0
                while dg[i] == 2: dg[i] = 0; i += 1
                dg[i] += 1
            lib = -1
            for i in range(n):
                if dg[i] == 2: lib = i; break
            if lib < 0: continue
            cnt[k] = cnt[k-P[lib]]+cnt[k-2*P[lib]]
            if cnt[k] < 2: continue
            bs = 1 << 40; bw = 99
            for i in range(n):
                if dg[i] == 2:
                    a, b = k-P[i], k-2*P[i]; bs = min(bs, np.int64(S[a])+np.int64(S[b])); bw = min(bw, max(W[a], W[b]))
            S[k] = bs+cnt[k]; W[k] = bw+1
        return S[N-1], W[N-1], cnt[N-1]
    t = T(); s, w, c = dp(H); print('arbol optimo: media', s/c, 'peor', w, 'hipotesis', c, f'{T()-t:.1f} s')
    B = (H[:, None] >> np.arange(16)) & 1
    def fijo(o):
        gr = np.zeros(len(H), np.int64); tot = 0
        for j in o:
            _, iv, cn = np.unique(gr, return_inverse=True, return_counts=True); v = (cn[iv] > 1).sum()
            if not v: break
            tot += v; gr = iv*2+B[:, j]
        return tot/len(H)
    rg = np.random.default_rng(0); az = [fijo(rg.permutation(16)) for _ in range(300)]; mejor = (9e9, None); t = T()
    while T()-t < 25:
        o = list(rg.permutation(16)); v = fijo(o); cambio = True
        while cambio and T()-t < 25:
            cambio = False
            for i, j in itertools.combinations(range(16), 2):
                q = o[:]; q[i], q[j] = q[j], q[i]; u = fijo(q)
                if u < v-1e-12: v, o, cambio = u, q, True
        if v < mejor[0]: mejor = (v, [int(z) for z in o])
    print('orden natural', fijo(range(16)), '| al azar media', np.mean(az), 'min', min(az), '| mejor orden fijo encontrado', mejor)
if parte == 'q14':
    import io, contextlib, types
    src = open(O+'iag_q13.py').read().replace("open('/mnt/data/iag_q13_results.json','w').write(json.dumps(out,indent=2))", ''); m = types.ModuleType('iag_q13')
    with contextlib.redirect_stdout(io.StringIO()): exec(src, m.__dict__)
    sys.modules['iag_q13'] = m; h13 = json.load(open(O+'iag_q13_results.json')); print('Q13 igual al JSON:', m.out == h13)
    d = {}; exec(open(O+'iag_q14.py').read().split(";open('/mnt")[0], d); print('Q14 igual al JSON:', d['results'] == json.load(open(O+'iag_q14_results.json')))
    print('numero de JSON historicos:', len(__import__('glob').glob(O+'*_results.json')), ' programas:', len(__import__('glob').glob(O+'*.py')))
if parte == 'q08':
    I = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]); p = [I, X, Y, Z]; from scipy.linalg import qr
    P = [np.kron(a, b) for a in p for b in p][1:]; S = [(I+s*a)/2 for a in p[1:] for s in (-1, 1)]; Rr = [np.kron(a, b) for a in S for b in S]
    A = np.array([[np.trace(r@(1j*(h@o-o@h))).real for h in P] for r in Rr for o in P]); ix = qr(A.T, pivoting=True)[2][:15]; ut = np.abs(A).sum(1) > 1e-9
    tz = lambda M, k: k*np.trace(np.linalg.inv(M.T@M)); q = tz(A[ix], 15); a = tz(A, 540); u = tz(A[ut], ut.sum())
    print('medidas mudas', int((~ut).sum()), '| varianza total por disparo: 15 elegidas', q, ' las 540', a, ' solo utiles', u, '| error relativo 15/540', math.sqrt(q/a), ' utiles/540', math.sqrt(u/a))
    L = [[ir*15+4*x_+y_-1 for x_, y_ in ((a_, 0), (0, b_), (a_, b_))] for ir in range(36) for a_ in (1, 2, 3) for b_ in (1, 2, 3)]; G = [f for f in L if np.abs(A[f]).sum() > 1e-9]
    c = len(G)*np.trace(np.linalg.inv(sum(A[f].T@A[f] for f in G))); print('agrupadas a partes iguales entre', len(G), 'ajustes:', c, '-> disparos equivalentes frente a 15 elegidas:', q/c, ' frente a utiles', u/c)
    rnd = np.random.default_rng(1); v = [tz(A[s], 15) if np.linalg.matrix_rank(A[s]) == 15 else np.inf for s in (rnd.choice(540, 15, replace=False) for _ in range(4000))]; print('15 medidas al azar: rango completo en', np.isfinite(v).mean(), '; varianza mediana si sirve', np.median([z for z in v if np.isfinite(z)]))
if parte == 'q04':
    from itertools import combinations
    src = open(O+'iag_q04.py').read().split('D=sample(m,W)')[0].replace('default_rng(42)', 'default_rng(SEM)')
    @njit
    def busca(R, n, k):
        c = np.arange(k); hall = 0; res = np.zeros((20, k), np.int64); vis = 0; tab = np.zeros(64, np.int64); st_ = np.zeros(64, np.int64); marca = 0
        while True:
            vis += 1; marca += 1; ok = True
            for r in R:
                q = 0
                for j in range(k): q |= ((r >> c[j]) & 1) << j
                if st_[q] != marca: st_[q] = marca; tab[q] = r
                elif tab[q] != r: ok = False; break
            if ok and hall < 20: res[hall] = c; hall += 1
            i = k-1
            while i >= 0 and c[i] == n-k+i: i -= 1
            if i < 0: return vis, hall, res
            c[i] += 1
            for j in range(i+1, k): c[j] = c[j-1]+1
    busca(np.arange(5), 8, 6)
    for s in (42, 900, 901, 902, 903, 904):
        g = {}; exec(src.replace('SEM', str(s)), g); D = g['sample'](256, g['W']).astype(np.int64); R_ = (D << np.arange(32)).sum(1); t = T(); v, h, r = busca(R_, 32, 6); t = T()-t
        ver = sorted(int(np.where(g['perm'] == i)[0][0]) for i in range(6)); print('semilla', s, 'subconjuntos', v, 'compatibles', h, 'es el verdadero', h == 1 and r[0].tolist() == ver, f'{1e3*t:.0f} ms')
