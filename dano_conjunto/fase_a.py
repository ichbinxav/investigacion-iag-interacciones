"""Fase A (descriptiva, con medidas YA hechas en rondas_05B; no ejecuta el modelo).
Pregunta: la falta de aditividad, es un encogimiento parejo de todos los grupos (no cambia el reparto)
o es desigual y estable (si lo cambia)? La reconstruccion de bases es la de compresion_bits/analiza.py."""
import json, hashlib, itertools, os, sys
import numpy as np
B = os.path.abspath('..'); W = B + '/rondas_05B/'
j = json.load(open(W + 'mps/plan.json')); G = {k: v for k, v in j['grupos'].items() if k != 'embed'}
PART = {n: np.array([b for i, R, b in v], np.int8) for n, v in j['plan'].items()}
z = np.load(W + 'mps/escalas.npz'); cols = {n: len(z[n]) for n in PART}
R = {n: np.array([r for i, r, b in v]) for n, v in j['plan'].items()}
cab = {n: sum(13 + len(f'weight:{n}:{i}'.encode()) for i, r, b in v) for n, v in j['plan'].items()}
nb = lambda p: j['fuera_del_plan'] + sum(int((R[n] * (cols[n] // 128) * (16 * p[n].astype(int) + 2)).sum()) + cab[n] for n in p)
def mv(p, ch, tope=6):
    q = dict(p)
    for k, d in ch.items():
        for n in G[k]: q[n] = np.clip(p[n].astype(int) + d, 2, tope).astype(np.int8)
    return q
id_ = lambda p: hashlib.sha256(b''.join(n.encode() + p[n].tobytes() for n in sorted(p))).hexdigest()[:16]
assert nb(PART) == j['bytes_base']
DB = {}
for l in open(W + 'mediciones.jsonl'):
    x = json.loads(l); DB[x['particion'], x['id']] = np.array(x['nll'])
cal = lambda p: DB['calibracion', id_(p)]; tiene = lambda p: ('calibracion', id_(p)) in DB
prev = [json.loads(l) for l in open(B + '/intercambios_05B/resultados.jsonl')]; CAMB = prev[-1]['sencillo']
SENC = mv(PART, CAMB, 4); H = json.load(open(W + 'historia.json'))
bases = [('partida', PART), ('sencillo', SENC)]; p = SENC
for h in H:
    if h['aceptada']:
        p = mv(p, [c for c in h['candidatos'] if c['regla'] == h['elegido']][0]['cambios']); bases.append((f"r{h['ronda']}", p))
def sueltas(b):
    n0 = cal(b); s = {}
    for k in G:
        for d in (-1, 1):
            q = mv(b, {k: d})
            if id_(q) != id_(b) and tiene(q): s[k, d] = (cal(q) - n0, nb(q) - nb(b))
    return s
S = {n: sueltas(b) for n, b in bases}; bd = dict(bases)
PAR, IMP = np.arange(0, 64, 2), np.arange(1, 64, 2)
rng = np.random.default_rng(20261223)
print('bases:', {n: len(s) for n, s in S.items()})
print('\n== 1. Grupos NO tocados: el cambio de su valor al cambiar de base, es parejo o desigual?')
print('par de bases | grupos | rho | desviacion real entre grupos del resto (nats) | la que daria solo el ruido | fiabilidad entre mitades [IC95]')
filas = []
for a, b in itertools.combinations(S, 2):
    pa, pb = bd[a], bd[b]; toc = {k for k in G if any((pa[n] != pb[n]).any() for n in G[k])}
    ks = [k for k in S[a] if k in S[b] and k[0] not in toc]
    if len(ks) < 12: continue
    X = np.array([S[a][k][0] for k in ks]); Y = np.array([S[b][k][0] for k in ks])
    rho = lambda i: float((X[:, i].mean(1) * Y[:, i].mean(1)).sum() / (X[:, i].mean(1) ** 2).sum())
    # resto de cada grupo frente al encogimiento comun; rho de una mitad, resto en la otra
    e1 = (Y[:, PAR] - rho(IMP) * X[:, PAR]).mean(1); e2 = (Y[:, IMP] - rho(PAR) * X[:, IMP]).mean(1)
    r = float(np.corrcoef(e1, e2)[0, 1])
    bs = []
    for _ in range(2000):
        i = rng.integers(0, len(ks), len(ks))
        if np.std(e1[i]) > 0 and np.std(e2[i]) > 0: bs.append(np.corrcoef(e1[i], e2[i])[0, 1])
    E = Y - rho(np.arange(64)) * X; real = float(E.mean(1).std(ddof=1)); ruido = float(np.sqrt((E.var(1, ddof=1) / 64).mean()))
    filas.append((a, b, len(ks), rho(np.arange(64)), real, ruido, r, np.percentile(bs, 2.5), np.percentile(bs, 97.5)))
    print('%-8s -> %-8s | %2d | %.2f | %.4f | %.4f | %+.2f [%+.2f a %+.2f]' % filas[-1])
    if (a, b) in (('partida', 'sencillo'), ('partida', 'r5')):
        zz = E.mean(1) / np.sqrt(E.var(1, ddof=1) / 64); o = np.argsort(-np.abs(zz))[:6]
        print('      los que mas se apartan:', ', '.join('%s%+d %+.4f (z=%+.1f)' % (ks[i][0], ks[i][1], E.mean(1)[i], zz[i]) for i in o))
        print('      grupos con |z|>2: %d de %d (por azar se esperan %.1f); |z|>3: %d' % ((abs(zz) > 2).sum(), len(ks), .0455 * len(ks), (abs(zz) > 3).sum()))

print('\n== 2. Lo que esta en juego, SOLO entre grupos no tocados: elegir con medidas viejas o con frescas')
print('Se elige con las ventanas pares y se juzga con las impares de la base nueva. Subir y bajar 1 bit sin gastar mas bytes. 200 repartos de ventanas.')
def elige(val, byt, kmax=6):
    "voraz: mejores subidas (ganancia<0) pagadas con las bajadas mas baratas, sin pasarse de bytes"
    sub = sorted([k for k in val if k[1] == 1 and val[k] < 0], key=lambda k: val[k] / byt[k])[:kmax]
    baj = sorted([k for k in val if k[1] == -1], key=lambda k: val[k] / -byt[k])
    mejor, mv_ = 0., []
    for ns in range(1, len(sub) + 1):
        U = sub[:ns]; nec = sum(byt[k] for k in U); V = []; aho = 0
        for k in baj:
            if aho >= nec: break
            if k[0] in {u[0] for u in U}: continue
            V.append(k); aho += -byt[k]
        if aho < nec: continue
        t = sum(val[k] for k in U + V)
        if t < mejor: mejor, mv_ = t, U + V
    return mv_
for a, b in itertools.combinations(S, 2):
    pa, pb = bd[a], bd[b]; toc = {k for k in G if any((pa[n] != pb[n]).any() for n in G[k])}
    ks = [k for k in S[a] if k in S[b] and k[0] not in toc]
    if len(ks) < 30: continue
    byt = {k: S[b][k][1] for k in ks}; D = []; com = []; nv = []; nf = []; GV = []; GF = []
    for rep in range(200):
        pm = rng.permutation(64); e, ju = pm[:32], pm[32:]
        vieja = {k: float(S[a][k][0][e].mean()) for k in ks}; fresca = {k: float(S[b][k][0][e].mean()) for k in ks}
        mv_v, mv_f = elige(vieja, byt), elige(fresca, byt)
        gv = float(sum(S[b][k][0][ju].mean() for k in mv_v)); gf = float(sum(S[b][k][0][ju].mean() for k in mv_f))
        D.append(gf - gv); GV.append(gv); GF.append(gf); com.append(len(set(mv_v) & set(mv_f))); nv.append(len(mv_v)); nf.append(len(mv_f))
    D = np.array(D)
    print('%-8s -> %-8s | %2d grupos-cambio | con viejas %+.4f (%.1f cambios) | con frescas %+.4f (%.1f) | ventaja de re-medir %+.4f [%+.4f a %+.4f] | en comun %.1f'
          % (a, b, len(ks), np.mean(GV), np.mean(nv), np.mean(GF), np.mean(nf), D.mean(), np.percentile(D, 2.5), np.percentile(D, 97.5), np.mean(com)))
