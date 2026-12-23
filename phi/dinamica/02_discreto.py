"""PHI-121/123 (formulas), PHI-124/126 (761 hipotesis), PHI-127/129 (retardos XOR/AND), PHI-130/132 (automatas).
Todos los parametros que el documento no da son MIOS: sirve para «coherente», nunca para «reproducido»."""
import json, os, sys, time, itertools
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
out = {}

# =============== PHI-124: 761 hipotesis con 5 respuestas ==================
def familia(tipo):
    """761 funciones F5^3 -> F5 distintas. Primero las 625 afines (o bilineales), luego relleno."""
    X = np.array(list(itertools.product(range(5), repeat=3)))
    C = np.array(list(itertools.product(range(5), repeat=4)))
    if tipo == "afin+productos":
        T = (C[:, [0]] + C[:, 1:] @ X.T) % 5
        extra = [(a + b*X[:, i]*X[:, j]) % 5 for (i, j) in ((0, 1), (0, 2), (1, 2), (0, 0), (1, 1), (2, 2), (0, 1)) for a in range(5) for b in range(1, 5)]
        extra += [(a + b*X[:, 0]*X[:, 1]*X[:, 2]) % 5 for a in range(5) for b in range(1, 5)]
        extra += [(a + b*X[:, 0]**2*X[:, 1]) % 5 for a in range(5) for b in range(1, 5)]
        T = np.vstack([T]+[np.array(extra)])
    else:                              # aleatoria: sin estructura
        T = np.random.default_rng(761).integers(0, 5, (800, 125))
    T = np.unique(T, axis=0)
    rng = np.random.default_rng(1)
    if len(T) > 761:                   # quitar al azar hasta 761
        T = T[np.sort(rng.permutation(len(T))[:761])]
    return T.astype(np.int64)

def separados(T, vivos):
    sub = T[vivos]; n = len(vivos)
    cnt = np.stack([(sub == r).sum(0) for r in range(5)])
    return n*n-(cnt**2).sum(0)

def arbol(T, politica, rng=None):
    """numero de consultas para CADA una de las hipotesis (censo, no muestra). Devuelve vector y pares evaluados"""
    M = len(T); q = np.zeros(M, int); trabajo = 0
    pila = [(np.arange(M), 0)]
    while pila:
        v, d = pila.pop()
        if len(v) == 1: q[v] = d; continue
        if politica == "voraz":
            s = separados(T, v); trabajo += len(v)*T.shape[1]; k = int(np.argmax(s))
        else:                          # azar entre preguntas que separan algo
            sub = T[v]; util = np.flatnonzero((sub != sub[0]).any(0)); trabajo += len(v)*T.shape[1]; k = int(rng.choice(util))
        for r in range(5):
            w = v[T[v, k] == r]
            if len(w): pila.append((w, d+1))
    return q, trabajo

def fijo(T, orden):
    """consultas en orden fijo hasta quedar una sola (sin adaptarse)"""
    M = len(T); q = np.full(M, len(orden)); viv = [np.arange(M)]
    for d, k in enumerate(orden, 1):
        nue = []
        for v in viv:
            for r in range(5):
                w = v[T[v, k] == r]
                if len(w) == 1: q[w] = d
                elif len(w): nue.append(w)
        viv = nue
        if not viv: break
    return q
r124 = {}
for tipo in ("afin+productos", "aleatoria"):
    T = familia(tipo); assert len(T) == 761
    t = time.process_time(); qv, _ = arbol(T, "voraz"); tv = time.process_time()-t
    t = time.process_time(); qa = np.array([arbol(T, "azar", np.random.default_rng(s))[0] for s in range(20)]); ta = (time.process_time()-t)/20
    # diseno fijo voraz (se decide una vez y vale para todas las hipotesis)
    clases = np.zeros(len(T), int); orden = []
    while len(np.unique(clases)) < len(T):
        mej = max(range(T.shape[1]), key=lambda k: len(np.unique(clases*5+T[:, k])))
        orden.append(mej); clases = np.unique(clases*5+T[:, mej], return_inverse=True)[1]
    qf = fijo(T, orden); ql = fijo(T, range(125))
    r124[tipo] = {"voraz media,max (censo de las 761)": [float(qv.mean()), int(qv.max())],
      "azar util media,max": [float(qa.mean()), int(qa.max())], "azar util: % de arranques con max<=5": float((qa.max(1) <= 5).mean()),
      "diseno fijo voraz media,max": [float(qf.mean()), int(qf.max())],
      "orden de lista media,max": [float(ql.mean()), int(ql.max())],
      "segundos arbol completo voraz / azar": [tv, ta]}
out["PHI-124"] = r124

# =============== PHI-121: buscar formulas frente a resolver un sistema ==================
rng = np.random.default_rng(121)
expo = [e for e in itertools.product(range(4), repeat=3) if sum(e) <= 3]          # 20 monomios
leyes = {"a+bc": lambda a, b, c: a+b*c, "ab^2": lambda a, b, c: a*b*b, "a-b(2a-1)": lambda a, b, c: a-b*(2*a-1)}
r121 = {}
for n in (6, 10, 15, 20):
    ok = 0; tt = []
    for rep in range(200):
        for f in leyes.values():
            P = rng.integers(-4, 5, (n, 3)).astype(float); Q = rng.integers(-9, 10, (100, 3)).astype(float)
            t = time.process_time()
            V = np.stack([np.prod(P**e, 1) for e in np.array(expo)], 1); y = f(*P.T)
            # OMP exacto: se para cuando el residuo es cero
            S = []; r = y.copy(); esc = np.linalg.norm(V, axis=0)+1e-300
            while np.abs(r).max() > 1e-9 and len(S) < 6:
                S.append(int(np.argmax(np.abs(V.T@r)/esc))); w = np.linalg.lstsq(V[:, S], y, rcond=None)[0]; r = y-V[:, S]@w
            tt.append(time.process_time()-t)
            W = np.stack([np.prod(Q**np.array(expo)[j], 1) for j in S], 1)
            ok += np.abs(W@w-f(*Q.T)).max() < 1e-6
    r121[n] = {"leyes acertadas de 600 (OMP, 20 monomios)": ok, "ms por ley": 1e3*float(np.median(tt))}
out["PHI-121 rival"] = r121

# =============== PHI-127: dos de ocho retardos ==================
pares = list(itertools.combinations(range(8), 2))
H = np.array(list(itertools.product((0, 1), repeat=8)))
hip = [(p, op) for p in pares for op in ("xor", "and")]
Th = np.array([(H[:, i] ^ H[:, j]) if op == "xor" else (H[:, i] & H[:, j]) for (i, j), op in hip])   # 56 x 256
r127 = {}
# a) datos autonomos: la serie se genera a si misma
no_id = {"xor": 0, "and": 0}; const = {"xor": 0, "and": 0}; nserie = 20
for h, ((i, j), op) in enumerate(hip):
    for s in range(nserie):
        z = list(np.random.default_rng([127, h, s]).integers(0, 2, 8))
        for t in range(512):
            z.append(z[-1-i] ^ z[-1-j] if op == "xor" else z[-1-i] & z[-1-j])
        z = np.array(z); idx = sum(z[8-1-d:len(z)-1-d]*(1 << (7-d)) for d in range(8))
        comp = (Th[:, idx] == z[8:]).all(1).sum(); no_id[op] += comp > 1; const[op] += len(set(z[-64:])) == 1
r127["serie autonoma de 512: % NO identificable (xor, and)"] = [100*no_id[o]/(28*nserie) for o in ("xor", "and")]
r127["serie autonoma: % que acaba constante (xor, and)"] = [100*const[o]/(28*nserie) for o in ("xor", "and")]
# b) con entradas libres
def cuenta(pol, s):
    rr = np.random.default_rng([128, s]); q = []
    for h in range(56):
        v = np.arange(56); n = 0
        while len(v) > 1:
            if pol == "voraz":
                u = Th[v].sum(0); k = int(np.argmin(np.abs(2*u-len(v))+rr.random(256)*.5))
            else: k = int(rr.integers(256))
            v = v[Th[v, k] == Th[h, k]]; n += 1
        q.append(n)
    return q
qv = np.array([cuenta("voraz", s) for s in range(20)]); qa = np.array([cuenta("azar", s) for s in range(20)])
r127["entradas libres, 56 hipotesis: voraz media,max / azar media,max / cota log2"] = [float(qv.mean()), int(qv.max()), float(qa.mean()), int(qa.max()), float(np.log2(56))]
# c) controles: funcion cualquiera de los 8 retardos, cuantas pasan segun observaciones
rr = np.random.default_rng(129); ctl = rr.integers(0, 2, (4000, 256))
r127["controles al azar aceptados % tras n observaciones"] = {n: 100*float(np.mean([(Th[:, k := rr.integers(0, 256, n)] == c[k]).all(1).any() for c in ctl])) for n in (4, 8, 12, 16, 24)}
#    control dificil: ley XOR/AND con una excepcion en 1 de las 256 configuraciones
def dif(n, reps=2000):
    a = 0
    for _ in range(reps):
        h = rr.integers(56); c = Th[h].copy(); c[rr.integers(256)] ^= 1; k = rr.integers(0, 256, n); a += (Th[:, k] == c[k]).all(1).any()
    return 100*a/reps
r127["control dificil (1 excepcion de 256) aceptado % tras n"] = {n: dif(n) for n in (16, 64, 256, 512)}
out["PHI-127"] = r127
out = json.loads(json.dumps(out, default=lambda o: o.item()))
json.dump(out, open(os.path.join(AQUI, "res_02.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
