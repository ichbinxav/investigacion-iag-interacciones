"""Rehace las 152 ventanas de intercambios_05B (solo tokenizador, sin modelo) y agrupa el examen por articulo."""
import json, hashlib, re, bisect, numpy as np
from pathlib import Path
from tokenizers import Tokenizer
R = Path(__file__).resolve().parents[2]; W = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
T = Tokenizer.from_file(str(W/'model/tokenizer.json')); I = [json.loads(l) for l in open(R/'intercambios_05B/resultados.jsonl')]; e = I[-1]
t = []; obj = 152*257
for l in open(W/'data/dev.jsonl'):
    if l.strip(): t.append(json.loads(l)['text'])
    if len(t) % 64 == 0:
        enc = T.encode('\n\n'.join(t), add_special_tokens=False)
        if len(enc.ids) > obj+2048: break
ids = np.array(enc.ids[:obj], dtype=np.int64).reshape(152,257); h = hashlib.sha256(ids.tobytes()).hexdigest(); print('sha', h[:12], '(el registro dice 8e6c032881b6)'); assert h.startswith('8e6c032881b6')
s = '\n\n'.join(t); off = [a for a,_ in enc.offsets[:obj]]
ini = [(m.start(), m.group(1)) for m in re.finditer(r'(?m)^\s*= ([^=\n]+?) =\s*$', s)]; pos = [p for p,_ in ini]
art = np.array([bisect.bisect_right(pos, c+2)-1 for c in off]).reshape(152,257)
dueno = np.array([np.bincount(np.maximum(a,0)).argmax() for a in art])          # articulo mayoritario de cada ventana
c = set(art[:24].ravel()); x = set(art[24:].ravel()); print('articulos: eleccion', len(c), '; examen', len(x), '; comunes', [ini[i][1] for i in sorted(c & x)])
g = dueno[24:]; print('ventanas de examen por articulo', np.bincount(np.unique(g, return_inverse=True)[1]).tolist())
def ic(d, g):
    r = np.random.default_rng(7); _, k = np.unique(g, return_inverse=True); G = k.max()+1; a = np.bincount(k, d, G); n = np.bincount(k, minlength=G); j = r.integers(0, G, (20000, G))
    return [round(float(100*(np.exp(v)-1)),2) for v in (d.mean(), *np.quantile(a[j].sum(1)/n[j].sum(1), [.025,.975]))]
limpio = np.array([not (set(a) & c) for a in art[24:]]); print('ventanas de examen sin articulos de la eleccion', int(limpio.sum()))
for a,b in (('sencillo','partida'),('conjunto','partida'),('conjunto','sencillo')):
    d = np.array(e['nll'][a])-np.array(e['nll'][b]); m = [d[g==k].mean() for k in np.unique(g)]
    print(f'{a}-{b}: por ventana', ic(d, np.arange(128)), '| por articulo', ic(d, g), '| por articulo y sin compartidos', ic(d[limpio], g[limpio]), '| articulos que mejoran', sum(v<0 for v in m), 'de', len(m), '| ventanas', int((d<0).sum()))
from scipy.stats import t as tt
for a,b in (('sencillo','partida'),('conjunto','sencillo')):
    d = np.array(e['nll'][a])-np.array(e['nll'][b]); m = np.array([d[g==k].mean() for k in np.unique(g)]); h = tt.ppf(.975,len(m)-1)*m.std(ddof=1)/len(m)**.5
    print(f'{a}-{b}: t con un voto por articulo', [round(float(100*(np.exp(v)-1)),2) for v in (m.mean(), m.mean()-h, m.mean()+h)])
