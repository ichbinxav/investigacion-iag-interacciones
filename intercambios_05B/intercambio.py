#!/usr/bin/env python3
"""Mapa de sensibilidad por devolucion de precision: "un grupo cada vez".

Parte de un modelo YA comprimido (mismo plan de bits que el barrido WeightLab) y,
para cada grupo de tensores, le devuelve precision (+1 bit por tesela, o BF16
completo) midiendo la perplejidad recuperada por MB adicional sobre la RESPUESTA
FINAL del modelo, no sobre un sustituto.

Claves del diseno:
  * Comparacion PAREADA por ventana: la misma ventana se puntua en la linea base y
    en cada variante, asi que el error tipico del contraste baja ~3,4x frente al de
    la PPL absoluta (medido sobre el barrido: 0,065 -> 0,019 en ln PPL con 24 ventanas).
  * Se devuelve el grupo a su estado base despues de cada sonda, asi que todas las
    sondas se miden contra la MISMA linea base.
  * El coste en bytes es exacto y se calcula del plan, no se estima.
  * Nada se escribe en la carpeta de la campana; los pesos originales se leen en
    modo solo lectura desde el safetensors.

Uso tipico:
  python restituir.py --grupos bloque --ventanas 48
  python restituir.py --grupos tensor --modo bf16 --limite 3     # prueba de concepto
"""
import argparse, json, math, os, re, sys, time, hashlib
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from safetensors import safe_open

CAMPANA = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22'
               '/quiero-que-ejecutes-la-campa-a')
WEIGHTLAB = CAMPANA / 'outputs/Benchmarks/Mac_Qwen/WeightLab'
sys.path.insert(0, str(WEIGHTLAB))
from codec import encode  # noqa: E402

FLAG_NAMES = ['trellis', 'diag', 'sensitivity', 'protect', 'residual']
TILE = 128

ap = argparse.ArgumentParser()
ap.add_argument('--model', default=str(CAMPANA / 'work/mac_campaign/model'))
ap.add_argument('--data', default=str(CAMPANA / 'work/mac_campaign/data'))
ap.add_argument('--out', default='/private/tmp/claude-501/s/042050857586/scratchpad'
                                '/sensibilidad/restitucion')
ap.add_argument('--bits', type=float, default=3.0, help='presupuesto de la linea base')
ap.add_argument('--mask', type=int, default=15, help='15 = trellis+diag+sensitivity+protect')
ap.add_argument('--grupos', choices=['familia', 'bloque', 'tensor'], default='bloque')
ap.add_argument('--modo', choices=['paso', 'bajada', 'bf16'], default='paso',
                help='paso=+1 bit/tesela, bajada=-1 bit/tesela, bf16=restitucion total')
ap.add_argument('--ventanas', type=int, default=48)
ap.add_argument('--longitud', type=int, default=256)
ap.add_argument('--limite', type=int, default=0, help='solo las N primeras sondas (prueba)')
ap.add_argument('--solo', default='', help='lista de grupos separados por coma')
ap.add_argument('--previas', required=True)
ap.add_argument('--seed', type=int, default=22)
a = ap.parse_args()

OUT = Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)
torch.set_num_threads(2)
torch.manual_seed(a.seed)
torch.set_grad_enabled(False)
DEV = 'mps' if torch.backends.mps.is_available() else 'cpu'
flags = {n: bool(a.mask & (1 << i)) for i, n in enumerate(FLAG_NAMES)}
if flags['residual']:
    sys.exit('residual=1 mezcla el termino de rango bajo con la devolucion de bits; '
             'usa una mascara sin residual (p.ej. 15).')


def log(*x):
    print(f'[{time.strftime("%H:%M:%S")}]', *x, flush=True)


# --------------------------------------------------------------- modelo y datos
log('cargando modelo')
modelpath = Path(a.model)
tok = AutoTokenizer.from_pretrained(a.model, local_files_only=True, trust_remote_code=False)
m = AutoModelForCausalLM.from_pretrained(a.model, local_files_only=True,
                                         trust_remote_code=False,
                                         dtype=torch.bfloat16).eval()
m.config.use_cache = False
N = sum(v.numel() for v in m.parameters())


def datos(split, n, L):
    """Identico a run_model.py: prefijo tokenizado hasta frontera de documento."""
    f = Path(a.data) / (split + '.jsonl')
    textos, objetivo = [], n * (L + 1)
    with f.open() as h:
        for line in h:
            if not line.strip():
                continue
            textos.append(json.loads(line)['text'])
            if len(textos) % 64 == 0:
                ids = tok('\n\n'.join(textos), add_special_tokens=False,
                          return_attention_mask=False)['input_ids']
                if len(ids) > objetivo + 2048:
                    break
        else:
            ids = tok('\n\n'.join(textos), add_special_tokens=False,
                      return_attention_mask=False)['input_ids']
    assert len(ids) >= objetivo, (len(ids), objetivo)
    ids = np.array(ids[:n * (L + 1)], dtype=np.int64).reshape(n, L + 1)
    return torch.tensor(ids), hashlib.sha256(ids.tobytes()).hexdigest()


cal, ch = datos('cal', 12, 128)
todas, dh = datos('dev', 152, a.longitud)
dev, examen = todas[:24], todas[24:]
log(f'dev: {a.ventanas} ventanas x {a.longitud} tokens  sha={dh[:12]}')

params = dict(m.named_parameters())
mods = dict(m.named_modules())
eligible = {n: v for n, v in params.items()
            if v.ndim == 2 and v.shape[1] % 128 == 0 and v.dtype == torch.bfloat16}
log(f'{len(eligible)} tensores elegibles, {N:,} parametros')

# --------------------------------------------------------------- calibracion
stat, grad, counter, handles = {}, {}, {}, []
for n, w in eligible.items():
    mod = mods.get(n.rsplit('.', 1)[0])
    if not isinstance(mod, torch.nn.Linear):
        continue

    def hook(mod, inputs, output, n=n):
        x = inputs[0].detach().reshape(-1, inputs[0].shape[-1]).float()
        stat[n] = stat.get(n, 0) + x.square().sum(0).cpu()
        counter[n] = counter.get(n, 0) + len(x)
        if flags['sensitivity'] and output.requires_grad:
            def bh(g, n=n):
                z = g.detach().reshape(-1, g.shape[-1]).float()
                grad[n] = grad.get(n, 0) + z.square().sum(0).cpu()
            output.register_hook(bh)
    handles.append(mod.register_forward_hook(hook))

m.to(DEV)
cal = cal.to(DEV)
if flags['sensitivity']:
    m.requires_grad_(False)
    for ids in cal[:4]:
        with torch.enable_grad():
            emb = m.get_input_embeddings()(ids[None, :-1]).detach().requires_grad_(True)
            z = m(inputs_embeds=emb, use_cache=False).logits.float()
            torch.nn.functional.cross_entropy(z.reshape(-1, z.shape[-1]), ids[1:]).backward()
for ids in cal:
    m(ids[None, :-1], use_cache=False)
for h in handles:
    h.remove()
cal = cal.cpu()
if DEV == 'mps':
    torch.mps.empty_cache()
params = dict(m.named_parameters())
log('calibracion hecha')

# --------------------------------------------------------------- plan de bits
def overhead(name):
    return 12 + len(name.encode())


escalas, alloc, fijo, escrito = {}, [], 0, 0
# bytes de cabecera que no dependen del plan de bits (assets + format + raw)
for f in modelpath.iterdir():
    if f.is_file() and (f.suffix in ('.json', '.txt', '.model', '.tiktoken')
                        or f.name.startswith('LICENSE')) and not f.name.endswith('.index.json'):
        escrito += overhead('asset:' + f.name) + f.stat().st_size
escrito += overhead('format') + len(json.dumps(
    {'format': 'WL22-1', 'mask': a.mask, 'group': 128, 'tile': TILE,
     'seed': 19, 'model': str(modelpath.name)}, sort_keys=True).encode())
for n, w in params.items():
    if n not in eligible:
        escrito += overhead('raw:' + n) + w.numel() * 2

for n, w in eligible.items():
    rows, cols = w.shape
    g = cols // 128
    st_ = stat.get(n)
    sc = (np.ones(cols, dtype='f') if st_ is None
          else np.sqrt(st_.numpy() / max(1, counter[n]) + 1e-12))
    sc /= max(float(np.median(sc)), 1e-8)
    sc = (np.clip(sc, .25, 4).astype('f2').astype('f') if flags['diag']
          else np.ones(cols, dtype='f'))
    escalas[n] = sc
    if flags['diag']:
        fijo += overhead('scale:' + n) + cols * 2
    wc = w.float().cpu().numpy()
    for i in range(0, rows, TILE):
        R = min(TILE, rows - i)
        energia = float(np.mean((wc[i:i + R] * sc) ** 2))
        if flags['sensitivity'] and n in grad:
            gr = grad[n].numpy()
            energia *= float(np.mean(gr[i:i + R]) / max(float(np.mean(gr)), 1e-30))
        if flags['protect'] and ('embed_tokens' in n or 'lm_head' in n
                                 or any(f'layers.{k}.' in n for k in range(4))):
            energia *= 4
        fijo += overhead(f'weight:{n}:{i}') + 1 + R * g * 2
        alloc.append([n, i, R, R * g, energia, 2])
    del wc

presupuesto = int(a.bits * N / 8)
minimo = escrito + fijo + sum(t[3] * 32 for t in alloc)
restante = presupuesto - minimo
assert restante >= 0, (minimo * 8 / N, a.bits)
opciones = sorted([(t[4] * k, i, b) for i, t in enumerate(alloc)
                   for b, k in [(3, 1.), (4, .25)]], reverse=True)
for _, i, b in opciones:
    t = alloc[i]
    coste = t[3] * 16
    if t[5] == b - 1 and coste <= restante:
        t[5] = b
        restante -= coste
plan = {}
for n, i, R, ng, e, b in alloc:
    plan.setdefault(n, []).append((i, R, b))
bytes_base = escrito + fijo + sum(t[3] * 16 * t[5] for t in alloc)
log(f'plan listo: {bytes_base/2**20:.2f} MB = {bytes_base*8/N:.4f} bits/peso '
    f'(objetivo {a.bits}), holgura {restante} B')

# --------------------------------------------------------------- utilidades
ST = safe_open(str(modelpath / 'model.safetensors'), framework='pt')
_orig_cache = {}


def original(n):
    """Pesos originales en float32 (solo lectura del safetensors)."""
    if n not in _orig_cache:
        _orig_cache.clear()          # una sola entrada: el embed ocupa 0,5 GB en f32
        _orig_cache[n] = ST.get_tensor(n).float().numpy()
    return _orig_cache[n]


def escribir(n, bits_por_tesela):
    """Re-codifica el tensor n con los bits indicados por tesela y lo escribe en el
    modelo. bits_por_tesela: dict i -> b, o None para BF16 exacto. Devuelve bytes."""
    w = params[n]
    sc = escalas[n]
    orig = original(n)
    total = 0
    for i, R, b in plan[n]:
        if bits_por_tesela is None:
            w[i:i + R].copy_(torch.from_numpy(orig[i:i + R]).to(device=w.device,
                                                                dtype=w.dtype))
            total += R * w.shape[1] * 2
            continue
        bb = bits_por_tesela[i]
        z, buf = encode(np.ascontiguousarray(orig[i:i + R] * sc), bb, flags['trellis'], 3)
        w[i:i + R].copy_(torch.from_numpy(z / sc).to(device=w.device, dtype=w.dtype))
        total += buf.nbytes + 1 + overhead(f'weight:{n}:{i}')
    return total


def bits_base(n):
    return {i: b for i, R, b in plan[n]}


def bits_variante(n):
    if a.modo == 'bf16':
        return None
    d = {}
    for i, R, b in plan[n]:
        d[i] = min(4, b + 1) if a.modo == 'paso' else max(2, b - 1)
    return d


def coste_plan(n, bpt):
    """Bytes del tensor n bajo un plan de bits dado (payload+cabeceras, sin scale)."""
    if bpt is None:
        rows, cols = params[n].shape
        return sum(R * cols * 2 for _, R, _ in plan[n])
    cols = params[n].shape[1]
    return sum(R * (cols // 128) * (16 * bpt[i] + 2) + 1 + overhead(f'weight:{n}:{i}')
               for i, R, _ in plan[n])


# --------------------------------------------------------------- evaluacion
dev_d = dev.to(DEV)


def evaluar():
    nll = []
    for ids in dev_d:
        logits = m(ids[None, :-1], use_cache=False).logits[0].float()
        nll.append(float(torch.nn.functional.cross_entropy(logits, ids[1:])))
    return nll


# --------------------------------------------------------------- grupos
def familia_de(n):
    if 'embed_tokens' in n:
        return 'tabla_embebido'
    if '.self_attn.' in n:
        return 'atencion'
    if '.mlp.' in n:
        return 'mlp'
    return 'otros'


def clave(n):
    if a.grupos == 'tensor':
        return n
    if a.grupos == 'familia':
        return familia_de(n)
    if 'embed_tokens' in n:
        return 'embed'
    b = re.search(r'layers\.(\d+)\.', n).group(1)
    return f'L{int(b):02d}.{"attn" if ".self_attn." in n else "mlp"}'


grupos = {}
for n in eligible:
    grupos.setdefault(clave(n), []).append(n)
orden = sorted(grupos, key=lambda k: (k != 'embed', k))
if a.solo:
    pedidos = [s.strip() for s in a.solo.split(',')]
    orden = [k for k in pedidos if k in grupos]
if a.limite:
    orden = orden[:a.limite]
log(f'{len(grupos)} grupos definidos; se sondean {len(orden)}: {orden[:6]}'
    f'{" ..." if len(orden) > 6 else ""}')


import itertools
def bits_de(n, paso): return {i: max(2, min(4, b + paso)) for i, R, b in plan[n]}
def coste(k, paso): return sum(coste_plan(n, bits_de(n, paso)) - coste_plan(n, bits_base(n)) for n in grupos[k])
def aplicar(cambios):
    for k, p in cambios.items():
        for n in grupos[k]: escribir(n, bits_de(n, p))
def deshacer(cambios):
    for k in cambios:
        for n in grupos[k]: escribir(n, bits_base(n))
log('cuantizando partida')
for n in eligible: escribir(n, bits_base(n))
nll0 = np.array(evaluar()); log('PPL partida calibracion', math.exp(nll0.mean()))
prev = [json.loads(l) for l in open(a.previas)]
base_prev = np.array(json.load(open(a.previas.replace('sondas_', 'base_').replace('.jsonl', '.json')))['nll_base'])
log('diferencia maxima con la partida de las sondas previas', float(np.abs(nll0 - base_prev).max()))
assert np.abs(nll0 - base_prev).max() < 2e-3
sonda = {(r['grupo'], 1): (r['d_lnppl'], r['d_bytes']) for r in prev}
F = (OUT / 'resultados.jsonl').open('w')
def guarda(**k): F.write(json.dumps(k) + chr(10)); F.flush()
for k in orden:
    if k != 'embed' and not k.endswith('.mlp'): continue
    db = coste(k, -1)
    if db == 0: continue
    aplicar({k: -1}); v = np.array(evaluar()); deshacer({k: -1})
    sonda[k, -1] = (float((v - nll0).mean()), db); guarda(tipo='bajada', grupo=k, d=sonda[k, -1][0], bytes=db, nll=v.tolist()); log(k, 'baja', round(sonda[k, -1][0], 4), db)
# mejores conjuntos segun la suma: para cada numero de bajadas, las mas baratas por byte; subidas por mochila voraz
ups = sorted([(d / b, d, b, k) for (k, p), (d, b) in sonda.items() if p == 1 and b > 0 and d < 0])
dws = sorted([(d / -b, d, b, k) for (k, p), (d, b) in sonda.items() if p == -1])
C = {}
for q in range(1, 7):
    for baja in itertools.combinations(dws[:12], q):
        lib = -sum(x[2] for x in baja); suma = sum(x[1] for x in baja); no = {x[3] for x in baja}; ch = {x[3]: -1 for x in baja}; gasto = 0
        for _, d, b, k in ups:
            if k not in no and gasto + b <= lib: ch[k] = 1; gasto += b; suma += d
        C[tuple(sorted(ch.items()))] = (suma, gasto - lib)
top = sorted(C.items(), key=lambda x: x[1][0])[:12]; log(len(C), 'conjuntos posibles')
med = []
for j, (c, (suma, db)) in enumerate(top):
    ch = dict(c); aplicar(ch); v = np.array(evaluar()); deshacer(ch); real = float((v - nll0).mean()); med.append(real)
    guarda(tipo='conjunto', orden=j, cambios=ch, suma=suma, real=real, bytes=db, nll=v.tolist()); log('conjunto', j, 'suma', round(suma, 4), 'real', round(real, 4), 'bytes', db, 'cambios', len(ch))
sen, con = dict(top[0][0]), dict(top[int(np.argmin(med))][0]); dev_d = examen.to(DEV); E = {}
for nom, ch in (('partida', {}), ('sencillo', sen), ('conjunto', con)):
    if nom == 'conjunto' and con == sen: E[nom] = E['sencillo']; continue
    aplicar(ch); E[nom] = evaluar(); deshacer(ch); log('examen', nom, math.exp(np.mean(E[nom])))
rng = np.random.default_rng(7); ix = rng.integers(0, 128, (20000, 128)); res = {}
for x, y in (('sencillo', 'partida'), ('conjunto', 'partida'), ('conjunto', 'sencillo')):
    d = np.array(E[x]) - np.array(E[y]); q = np.quantile(d[ix].mean(1), [.025, .975]); res[x + ' frente a ' + y] = [100 * (math.exp(z) - 1) for z in (d.mean(), *q)]
guarda(tipo='examen', ppl={k: math.exp(np.mean(v)) for k, v in E.items()}, cambio_pct=res, mismo=con == sen, sencillo=sen, conjunto=con, nll=E)
print(json.dumps(res, indent=1), 'mismo conjunto:', con == sen); log('fin')
