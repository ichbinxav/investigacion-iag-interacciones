"""Reparto de bits en varias rondas. Reanudable: cada medida se guarda y el algoritmo, determinista, se repite leyendo de disco.
Uso: rondas.py {todo|comprobar|rondas|controles|tensor}   Codigo 75 = se acabo el tiempo, relanzar."""
import sys; sys.path.insert(0, '/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
import random, re
FASE = sys.argv[1]; MAXR = 8; T0 = time.time()
P = Plan(W / 'mps')
CAMB = [json.loads(l) for l in open(INT / 'resultados.jsonl')][-1]['sencillo']; assert 'embed' not in CAMB
SENC = P.mueve(P.partida, CAMB, tope=4); TOPE = P.bytes(SENC); assert TOPE == 185250503 - 14336, TOPE
B = Banco(P, W / 'mediciones.jsonl', limite=780); CAL = B.V['calibracion'] = B.V['calibracion'][::2]; assert len(CAL) == 64
def guarda(nombre, x): json.dump(x, open(W / nombre, 'w'), indent=1, ensure_ascii=False)
ser = lambda p: {n: v.tolist() for n, v in p.items()}

def comprobar():
    a, b = B.lote('viejas', P.partida, [P.partida, SENC], ['partida', 'sencillo'])
    prev = [json.loads(l) for l in open(INT / 'resultados.jsonl')][-1]; r = {}
    for n, v in (('partida', a), ('sencillo', b)):
        z = np.array(prev['nll'][n]); r[n] = dict(ppl_antes=math.exp(z.mean()), ppl_ahora=math.exp(v[24:].mean()), max_dif_ventana=float(np.abs(v[24:] - z).max())); log(n, r[n])
    assert all(abs(r[k]['ppl_antes'] - r[k]['ppl_ahora']) < .1 for k in ('partida', 'sencillo')), 'no repite el ensayo anterior'
    r['cambio_pct'] = [pct(x) for x in ic(b[24:] - a[24:])]; guarda('comprobacion.json', r); log(r['cambio_pct'])
    for n in P.g['L05.mlp'] + [EMB]: assert P.bt(n, P.partida[n]) == P.j['coste_plan'][n]

def bloque(k): return int(re.search(r'L(\d\d)|layers\.(\d+)\.', k).group(1) or re.search(r'layers\.(\d+)\.', k).group(1))
def opciones(p, G, M, pes=0.):
    return {k: [(d, M[k, d]['d'] + pes * M[k, d]['ee'], P.bytes(P.mueve(p, {k: d}, G)) - P.bytes(p)) for d in (-1, 1) if (k, d) in M and P.id(P.mueve(p, {k: d}, G)) != P.id(p)] for k in G}

def busca(G, pre):
    """Bucle de rondas desde el reparto sencillo."""
    p = SENC; M = {}; pend = set(G); H = []; fin = None; muestra = set(); muestreo = random.Random(7)
    base_val = B.lote('validacion', p, [p], [f'{pre}r0'])[0]
    for r in range(1, MAXR + 1):
        n0 = B.lote('calibracion', p, [p], [f'{pre}r{r-1}'])[0]; medidos = sorted(pend); dirs = []; ps = []
        for k in medidos:
            for d in (-1, 1):
                q = P.mueve(p, {k: d}, G); M.pop((k, d), None) if P.id(q) == P.id(p) else (dirs.append((k, d)), ps.append(q))
        deriva = []
        for (k, d), v in zip(dirs, B.lote('calibracion', p, ps, [f'{pre}r{r} {k} {d:+d}' for k, d in dirs])):
            x = v - n0; nuevo = dict(d=float(x.mean()), ee=float(x.std(ddof=1) / len(x) ** .5), ronda=r)
            if (k, d) in M: deriva.append(dict(grupo=k, paso=d, vieja=M[k, d]['d'], nueva=nuevo['d'], ee=nuevo['ee'], ronda_vieja=M[k, d]['ronda'], motivo='muestra' if k in muestra else 'vecino_o_repaso'))
            M[k, d] = nuevo
        frescos = all(M[k]['ronda'] == r for k in M)
        cap = TOPE - P.bytes(p); C = []
        for nom, pes in (('completa', 0.), ('prudente', 1.)):
            ch, pred = mochila(opciones(p, G, M, pes), cap)
            C.append((nom, ch, sum(M[k, d]['d'] for k, d in ch.items())))
        qs = [P.mueve(p, ch, G) for _, ch, _ in C]; re_ = [float((v - n0).mean()) for v in B.lote('calibracion', p, qs, [f'{pre}r{r} conjunto {c[0]}' for c in C])]
        j = int(np.argmin(re_)); q = qs[j]; assert P.bytes(q) <= TOPE
        vv = B.lote('validacion', p, [q], [f'{pre}r{r} elegido'])[0]; z = ic(vv - base_val); ok = z[2] < 0
        h = dict(ronda=r, medidos=len(dirs), frescos=frescos, candidatos=[dict(regla=c[0], cambios=c[1], suma=c[2], real=x, bytes=P.bytes(y)) for c, x, y in zip(C, re_, qs)], elegido=C[j][0],
                 validacion=dict(ppl_antes=math.exp(base_val.mean()), ppl_despues=math.exp(vv.mean()), cambio_pct=[pct(x) for x in z]), aceptada=ok, deriva=deriva)
        H.append(h); guarda(f'{pre}historia.json', H); log('RONDA', r, C[j][0], len(C[j][1]), 'cambios; suma', round(C[j][2], 4), 'real', round(re_[j], 4), 'validacion %', [round(pct(x), 2) for x in z], 'aceptada' if ok else 'RECHAZADA')
        if not ok:
            if frescos: fin = 'validacion no excluye el cero con todas las medidas recientes'; break
            pend = set(G); muestra = set(); continue          # antes de parar, vuelve a medir todo desde el mismo reparto
        toc = {bloque(k) for k in C[j][1]}; pend = {k for k in G if any(abs(bloque(k) - b) <= 1 for b in toc)}; resto = sorted(set(G) - pend); muestra = set()
        if r % 2 == 0 and resto: muestra = set(muestreo.sample(resto, min(8, len(resto)))); pend |= muestra
        p = q; base_val = vv; guarda(f'{pre}reparto_r{r}.json', dict(bytes=P.bytes(p), id=P.id(p), bits=ser(p)))
    guarda(f'{pre}final.json', dict(motivo=fin or f'tope de {MAXR} rondas', rondas_aceptadas=sum(h['aceptada'] for h in H), bytes=P.bytes(p), id=P.id(p), bits=ser(p))); log('FIN', fin)

def controles():
    """Una sola pasada desde la partida. a) solo +-1; b) varios bits con las medidas +-1 y extrapolacion teorica (error /4 por bit); c) varios bits, cada nivel medido."""
    p = P.partida; n0 = B.lote('calibracion', p, [p], ['partida'])[0]; niv = (-2, -1, 1, 2, 3); L = []; vistos = {}
    for d in (-1, 1, 2, 3, -2):
        for k in sorted(P.g):
            q = P.mueve(p, {k: d}); i = P.id(q)
            if (d == 3 and k.endswith('mlp')) or i == P.id(p) or i in vistos.get(k, set()): continue
            vistos.setdefault(k, set()).add(i); L.append((k, d, q))
    R = B.lote('calibracion', p, [q for *_, q in L], [f'control {k} {d:+d}' for k, d, _ in L])
    m = {(k, d): (float((v - n0).mean()), float((v - n0).std(ddof=1) / len(v) ** .5), P.bytes(q) - P.bytes(p)) for (k, d, q), v in zip(L, R)}
    # factores relativos al paso +-1: subir quita 3/4, 15/16, 63/64 del error; bajar lo multiplica por 4 y por 16
    fac = {1: 1, 2: 1.25, 3: 1.3125, -1: 1, -2: 5}
    op = {'una_ronda_nueva': {k: [(d, m[k, d][0], m[k, d][2]) for d in (-1, 1) if (k, d) in m] for k in P.g},
          'una_pasada_extrapolada': {k: [(d, m[k, int(np.sign(d))][0] * fac[d], m[k, d][2]) for d in niv if (k, d) in m and (k, int(np.sign(d))) in m] for k in P.g},
          'una_pasada_medida': {k: [(d, m[k, d][0], m[k, d][2]) for d in niv if (k, d) in m] for k in P.g}}
    sal = {}
    for nom, o in op.items():
        ch, pred = mochila(o, TOPE - P.bytes(p)); q = P.mueve(p, ch); c = B.lote('calibracion', p, [q], [nom])[0]; v = B.lote('validacion', p, [q], [nom])[0]; assert P.bytes(q) <= TOPE
        sal[nom] = dict(cambios=ch, suma=pred, real=float((c - n0).mean()), ppl_validacion=math.exp(v.mean()), bytes=P.bytes(q), id=P.id(q), bits=ser(q)); log(nom, 'suma', round(pred, 4), 'real', round(sal[nom]['real'], 4), 'PPL validacion', round(math.exp(v.mean()), 3), ch)
    v = B.lote('validacion', p, [p], ['partida'])[0]
    guarda('controles.json', dict(medidas={f'{k} {d:+d}': x for (k, d), x in m.items()}, planes=sal, ppl_validacion_partida=math.exp(v.mean())))

try:
    if FASE == 'comprobar': comprobar()
    elif FASE == 'rondas': busca(P.g, '')
    elif FASE == 'todo':
        if not (W / 'comprobacion.json').exists():
            comprobar(); q = B.vigila(); log('memoria tras comprobar', round(q, 3), 'driver', round(torch.mps.driver_allocated_memory() / 1e9, 3))
            if q > 1.45: log('Error: margen de memoria insuficiente'); (W / 'comprobacion.json').unlink(); sys.exit(3)
        if not (W / 'final.json').exists(): busca(P.g, '')
        controles()
    elif FASE == 'controles': controles()
    elif FASE == 'tensor': busca({n: [n] for n in P.tes if n != EMB}, 'tensor_')
except SinTiempo: log('tiempo agotado; medidas nuevas', B.nuevas); sys.exit(75)
log('fase', FASE, 'terminada', round(time.time() - T0), 's')
