"coste total de vida segun REGLAS (obs, 480 si no aprende, + CPU/0,02) en los mundos comunes. Uso: coste_total_v4.py carpeta_v4"
import json, sys, os
for v in '123456':
    R = {}
    for m in ('inventora', 'memoria', 'compresor'):
        f = f'{sys.argv[1]}/vida_{v}_{m}_con.jsonl'
        if os.path.exists(f): R[m] = [json.loads(l) for l in open(f).read().splitlines()]
    if len(R) < 3 or min(map(len, R.values())) < 40: continue
    n = min(map(len, R.values())); o = f'vida {v}, {n} mundos: '
    for m, r in R.items():
        r = r[:n]; b = sum(480 if x['coste'] == 960 else x['obs'] for x in r); s = sum(x['seg'] + x['entre'] for x in r); o += f'| {m} obs {b} CPU {s:.0f} s ' + ' '.join(f'total({p})={b + s / p:.0f}' for p in (.2, .02, .002)) + ' '
    print(o)
