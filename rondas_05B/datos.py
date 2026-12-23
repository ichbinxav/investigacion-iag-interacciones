"""Ventanas (solo CPU). Calibracion y validacion salen de mitades distintas de cal.jsonl; examen, de dev a partir de la ventana 152."""
import json, hashlib, sys, numpy as np
from pathlib import Path
from tokenizers import Tokenizer
C = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
W = Path(__file__).resolve().parent; L = 257
T = Tokenizer.from_file(str(C / 'model/tokenizer.json'))
def toks(s):
    t = [json.loads(l)['text'] for l in open(C / f'data/{s}.jsonl') if l.strip()]
    return np.array(T.encode('\n\n'.join(t), add_special_tokens=False).ids, dtype=np.int64)
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
cal, dev = toks('cal'), toks('dev'); print('tokens cal', len(cal), 'dev', len(dev))
escalas = cal[:12 * 129]; assert sha(escalas.reshape(12, 129)) == 'accb9834320dbeb95793273fa0b2383b3f44de9441d01eda4f13275abe2bf8dd'
viejas = dev[:152 * L].reshape(152, L); assert sha(viejas[:24]) == 'a607d203aa08109d87e30d0cc33c6c1389e9365956642b932795174f12128f8b'
assert sha(viejas).startswith('8e6c032881b6')
rng = np.random.default_rng(7); mitad = len(cal) // 2
nx = min(512, len(dev) // L - 152); E = dev[152 * L:(152 + nx) * L].reshape(nx, L)
gr = lambda v: {v[j:j + 24].tobytes() for j in range(len(v) - 23)}
prohibido = set().union(*(gr(v) for v in E), *(gr(v) for v in viejas), gr(escalas))   # textos del examen o ya gastados
def muestra(a, b, n):
    sal, ini = [], []
    for i in rng.permutation((b - a) // L):
        v = cal[a + i * L: a + (i + 1) * L]; g = gr(v)
        if g & prohibido: print('ventana descartada por solape', a + i * L, repr(T.decode(v[:24].tolist()))); continue
        prohibido.update(g); sal.append(v); ini.append(int(a + i * L))
        if len(sal) == n: break
    o = np.argsort(ini); return np.stack(sal)[o], [ini[j] for j in o]
A, ia = muestra(4096, mitad - 20000, 128)
B, ib = muestra(mitad + 20000, len(cal), 256)
P = dict(escalas=escalas.reshape(12, 129), viejas=viejas, calibracion=A, validacion=B, examen=E)
np.savez(W / 'ventanas.npz', **P)
# solape: ninguna secuencia de 24 tokens compartida entre particiones
G = {k: {v[j:j + 24].tobytes() for v in a for j in range(a.shape[1] - 23)} for k, a in P.items()}; sol = {}
ks = list(G)
for i, x in enumerate(ks):
    for y in ks[i + 1:]: sol[f'{x}/{y}'] = len(G[x] & G[y])
info = dict(formas={k: a.shape for k, a in P.items()}, sha256={k: sha(a) for k, a in P.items()}, solape_24gramas=sol,
            inicio_calibracion=ia, inicio_validacion=ib, tokens=dict(cal=len(cal), dev=len(dev)), examen_dev=[152, 152 + nx])
json.dump(info, open(W / 'ventanas.json', 'w'), indent=1); print(json.dumps({k: info[k] for k in ('formas', 'sha256', 'solape_24gramas', 'examen_dev')}, indent=1))
