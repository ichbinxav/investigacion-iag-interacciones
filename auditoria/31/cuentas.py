from base import *
B = BR['brazos']; a = {k: P.media(arr(B['partida']['bits']), k) for k in G}; b = {k: P.media(arr(B['rondas']['bits']), k) for k in G}
for t in ('attn', 'mlp'):
    d = {k: b[k] - a[k] for k in G if t in k}; print(t, 'suben', sum(x > 1e-9 for x in d.values()), 'bajan', sum(x < -1e-9 for x in d.values()), 'igual', sum(abs(x) < 1e-9 for x in d.values())); print({k: round(x, 2) for k, x in d.items() if abs(x) > 1e-9})
