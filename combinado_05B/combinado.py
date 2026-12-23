"""Prueba combinada: vocabulario por frecuencia x reparto de capas, a igual tamano. Ver PROTOCOLO.md.
El plan de bits de partida sale del MISMO codigo que intercambios_05B (se ejecuta su cabecera congelada)."""
import sys, json, pickle, importlib.util, math
from pathlib import Path
AQUI = Path(__file__).resolve().parent; INT = AQUI.parent / 'intercambios_05B'
SALIDA, CODEC, LECTOR = sys.argv[1:4]
src = (INT / 'intercambio.py').read_text(); corte = "log('cuantizando partida')"; assert src.count(corte) == 1
sys.argv = ['intercambio.py', '--previas', 'no-se-usa', '--out', SALIDA]
exec(compile(src.split(corte)[0], 'intercambio.py', 'exec'))
def modulo(n, p):
    s = importlib.util.spec_from_file_location(n, p); x = importlib.util.module_from_spec(s); s.loader.exec_module(x); return x
enc6 = modulo('codec6', CODEC).encode; lector = modulo('lector', LECTOR)
EMB = 'model.embed_tokens.weight'; V, D = params[EMB].shape; G = D // 128
m.float()                                   # todos los brazos se evaluan en float32; el plan ya esta calculado
assert all(params[n] is dict(m.named_parameters())[n] for n in params)
OT = [n for n in eligible if n != EMB]
RAW = {n: ST.get_tensor(n).float() for n in params if n not in eligible}

# ------------------------------------------------ textos
X = {}; META = {}
for f in ('examen', 'noticias'):
    d = [x for l in ('en', 'es', 'zh') for x in pickle.load(open(AQUI / f'{f}.{l}.pkl', 'rb'))]
    X[f] = torch.tensor([x['ids'] for x in d]); META[f] = [x['idioma'] for x in d]; assert X[f].shape[1] == 513
C = {l: np.zeros(V) for l in ('en', 'es', 'zh')}
for l in C:
    for x in pickle.load(open(AQUI / f'calib.{l}.pkl', 'rb')): np.add.at(C[l], np.array(x['ids']), 1)
frec = {'tres': sum(c / c.sum() for c in C.values()), 'en': C['en']}
orden = {k: np.argsort(-v, kind='stable') for k, v in frec.items()}   # empates: por identificador

# ------------------------------------------------ vocabulario
TOPE = coste_plan(EMB, bits_base(EMB))      # la escala diagonal del vocabulario se paga igual en todos los brazos
def fila(b): return G * (16 * b + 2)
def anchuras(o):
    b = np.full(V, 2); b[o[:8192]] = 6; b[o[8192:40273]] = 4
    cab = 2 * (1 + overhead('weight:' + EMB)) + math.ceil(3 * V / 8)
    k = (TOPE - cab - int(fila(b).sum())) // (fila(3) - fila(2)); assert 0 <= k <= V - 40273, k
    b[o[40273:40273 + k]] = 3; return b, cab + int(fila(b).sum())
def pon_tabla(b, cab=0):
    w = np.ascontiguousarray(original(EMB)); z = np.empty_like(w); t = 0
    for q in np.unique(b):
        r = np.nonzero(b == q)[0]; y, buf = enc6(np.ascontiguousarray(w[r]).reshape(-1), int(q), True, 3); z[r] = y.reshape(len(r), D); t += buf.nbytes
    assert t == int(fila(b).sum()); params[EMB].copy_(torch.from_numpy(z).to(DEV)); return t

# ------------------------------------------------ evaluacion
RES = {}; BYTES = {}
# los bytes de todos los brazos son SOLO del modelo: a los nuestros se les resta el tokenizador y la configuracion
ASSETS = sum(overhead('asset:' + f.name) + f.stat().st_size for f in modelpath.iterdir() if f.is_file() and (f.suffix in ('.json', '.txt', '.model', '.tiktoken') or f.name.startswith('LICENSE')) and not f.name.endswith('.index.json'))
NUESTROS = ('uniforme', 'actual', 'vocab', 'vocab_en', 'ambos', 'capas')
def mide(nom, nbytes):
    BYTES[nom] = int(nbytes) - (ASSETS if nom in NUESTROS else 0); assert nom not in NUESTROS or BYTES[nom] <= bytes_base - ASSETS
    for f in X:
        n, k = [], []
        for ids in X[f]:
            ids = ids.to(DEV); z = m(ids[None, :-1], use_cache=False).logits[0].float()
            n.append(torch.nn.functional.cross_entropy(z, ids[1:], reduction='none').cpu().numpy()); k.append((z.argmax(-1) == ids[1:]).cpu().numpy())
        RES[f'{f}.nll.{nom}'] = np.array(n, 'f'); RES[f'{f}.ok.{nom}'] = np.array(k); assert np.isfinite(RES[f'{f}.nll.{nom}']).all()
    log(nom, 'bytes', BYTES[nom], 'bits', round(BYTES[nom] * 8 / N, 4), 'PPL examen', round(math.exp(RES[f'examen.nll.{nom}'].mean()), 3))

# comprobaciones de tamano antes de gastar tiempo de GPU
CAMBIOS = [json.loads(l) for l in open(INT / 'resultados.jsonl')][-1]['sencillo']; assert 'embed' not in CAMBIOS
dc = sum(coste(k, p) for k, p in CAMBIOS.items()); assert dc <= 0
bt, tt = anchuras(orden['tres']); be, te = anchuras(orden['en'])
mide('original', sum(p.numel() for p in params.values()) * 2)

# uniforme: la misma proporcion de 3 bits en todas partes, sin sensibilidad ni proteccion. El resto se arrastra entre
# tensores del mismo tipo (q_proj de todas las capas, luego k_proj...) para que las matrices de una sola tesela reciban su parte.
def plan_uniforme():
    tipo = lambda n: (re.sub(r'layers\.\d+\.', '', n), int((re.search(r'layers\.(\d+)\.', n) or [0, 0])[1]))
    filas = [(n, i, R * (params[n].shape[1] // 128) * 16) for n in sorted(eligible, key=tipo) for i, R, b in plan[n]]
    tope = sum(t[3] * 16 * (t[5] - 2) for t in alloc); frac = tope / sum(c for *_, c in filas); assert 0 <= frac <= 1
    bpt = {n: {} for n in eligible}; saldo = gasto = 0
    for n, i, c in filas:
        saldo += frac * c; sube = saldo >= c / 2 and gasto + c <= tope; bpt[n][i] = 3 if sube else 2
        if sube: saldo -= c; gasto += c
    return bpt, gasto, tope
BU, gu, tu = plan_uniforme(); log('uniforme: sobran', tu - gu, 'bytes; parte a 3 bits por tipo', {t: round(float(np.mean([b - 2 for n in eligible if t in n for b in BU[n].values()])), 3) for t in ('embed', 'q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj')})
for n in eligible: escribir(n, BU[n])
mide('uniforme', bytes_base + sum(coste_plan(n, BU[n]) - coste_plan(n, bits_base(n)) for n in eligible))

for n in eligible: escribir(n, bits_base(n))
mide('actual', bytes_base)
pon_tabla(bt); mide('vocab', bytes_base - TOPE + tt)
pon_tabla(be); mide('vocab_en', bytes_base - TOPE + te)
pon_tabla(bt); aplicar(CAMBIOS); mide('ambos', bytes_base - TOPE + tt + dc)
escribir(EMB, bits_base(EMB)); mide('capas', bytes_base + dc)

# ------------------------------------------------ controles de 4 bits oficiales
def oficial(st, f):
    ks = set(st.keys()); q = 0; usados = set()
    for n, p in params.items():
        b = n[:-7] if n.endswith('.weight') else None
        if b and b + '.qweight' in ks: z = f(st, b).astype('f'); q += 1; usados |= {b + s for s in ('.qweight', '.qzeros', '.scales', '.g_idx')}
        else: z = st.get(n).astype('f'); usados.add(n)
        assert z.shape == tuple(p.shape), n; p.copy_(torch.from_numpy(np.ascontiguousarray(z)).to(DEV))
    assert q == len(OT), q; log('oficial', q, 'matrices; sin usar:', sorted(ks - usados)[:4])
tam = lambda p: Path(p).stat().st_size
s = lector.ST(lector.GPTQ); oficial(s, lector.gptq_weight)
err = [float(np.linalg.norm(params[n].cpu().numpy() - original(n)) / np.linalg.norm(original(n))) for n in OT[::20]]; log('GPTQ: error relativo', round(min(err), 3), round(max(err), 3)); assert max(err) < .3
mide('gptq', tam(lector.GPTQ))
b5 = np.full(V, 5); mide_b = pon_tabla(b5); mide('gptq_tabla5', tam(lector.GPTQ) - V * D * 2 + mide_b)
s = lector.ST(lector.AWQ); oficial(s, lector.awq_weight)
dup = 'lm_head.weight' in s.keys(); igual = dup and bool((s.get('lm_head.weight') == s.get(EMB)).all()); assert not dup or igual
mide('awq', tam(lector.AWQ) - (V * D * 2 if dup else 0))

rango = np.empty(V, int); rango[orden['tres']] = np.arange(V)
for f in X: RES[f + '.idioma'] = np.array(META[f]); RES[f + '.rango'] = rango[X[f][:, 1:].numpy()]
np.savez(Path(SALIDA) / 'resultados.npz', **RES); json.dump(dict(bytes=BYTES, bytes_tokenizador=ASSETS, cambios=CAMBIOS, filas={k: {int(q): int((b == q).sum()) for q in np.unique(b)} for k, b in (('tres', bt), ('en', be))}), open(Path(SALIDA) / 'resumen.json', 'w'), indent=1)
log('fin')
