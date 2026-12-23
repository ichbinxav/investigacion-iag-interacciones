"""Control negativo: estropea a proposito copias en memoria de lo publicado y comprueba que el comparador lo ve."""
import json, sys, copy, random; from pathlib import Path
M = Path(__file__).resolve().parent; sys.path.insert(0, str(M)); import repite as r
R = r.R; n = v = 0; rng = random.Random(3)
def hojas(o, p=()):
    if isinstance(o, dict):
        for k, x in o.items(): yield from hojas(x, p + (k,))
    elif isinstance(o, list):
        for k, x in enumerate(o): yield from hojas(x, p + (k,))
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and o: yield p
for nom, j in r.J.items():
    for g, p in j.get('jsons', {}).items():
        if p is None: continue
        d = r.lee_json(R / p); H = list(hojas(d)); assert not r.difs_json(d, d)
        for q in rng.sample(H, min(20, len(H))):
            e = copy.deepcopy(d); o = e
            for k in q[:-1]: o = o[k]
            o[q[-1]] *= 1 + 1e-6; x = r.difs_json(e, d); n += 1; v += len(x) == 1; len(x) == 1 or print('NO DETECTADA', nom, p, q, o[q[-1]], x[:2])
    if j.get('pub'):
        t = (R / j['pub']).read_text(); m = [x for x in r.NUM.finditer(t) if x.group()[-1].isdigit()]
        for x in rng.sample(m, min(20, len(m))): i = x.end() - 1; u = t[:i] + str((int(t[i]) + 1) % 10) + t[i + 1:]; n += 1; z = r.compara_texto(u, t)[0]; v += z == 'DIFIERE'; z == 'DIFIERE' or print('NO DETECTADA', nom, j['pub'], repr(t[max(0, i - 25):i + 5]), z)
print('alteraciones detectadas', v, 'de', n)
