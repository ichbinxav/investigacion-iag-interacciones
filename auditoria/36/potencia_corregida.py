import json, math
from pathlib import Path
import numpy as np
CAMP=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/dev')
MIO=Path(__file__).resolve().parents[2]/'campana_4bits'
def N(stage,tag):
    for p in ([MIO/stage/tag/'result.json'] + ([CAMP/tag/'result.json'] if stage=='dev' else [])):
        if p.is_file(): return np.array(json.loads(p.read_text())['raw_window_nll'])
    raise KeyError(tag)
def par(x,y):
    d=x-y; mu=d.mean(); ee=d.std(ddof=1)/math.sqrt(len(d))
    return mu,ee,mu/ee,100*(math.exp(mu)-1),100*(math.exp(mu-1.96*ee)-1),100*(math.exp(mu+1.96*ee)-1)

print('POTENCIA: comparaciones pareadas por ventana (mismo texto en ambas ramas)')
print(f"{'comparacion':34s} {'n':>4s} {'dlnPPL':>9s} {'ee':>8s} {'t':>8s} {'cambio %':>10s} {'IC95 %':>22s}  resoluble")
comp=[('test','PREINSCRITO 2.5-m15 / 4-m31','b2.5-m15','b4-m31'),
      ('test','4-m31 vs BF16','b4-m31','bf16'),
      ('test','4.25-m31 vs BF16  (irreducible)','b4.25-m31','bf16'),
      ('test','2.5-m15 vs BF16','b2.5-m15','bf16'),
      ('test','4.25-m31 vs 4-m31','b4.25-m31','b4-m31'),
      ('dev','2.5-m15 / 4-m31 (analogo dev)','b2.5-m15','b4-m31'),
      ('dev','4-m31 vs BF16','b4-m31','bf16'),
      ('dev','4.25-m31 vs BF16  (irreducible)','b4.25-m31','bf16'),
      ('dev','4.25-m31 vs 4-m31','b4.25-m31','b4-m31'),
      ('dev','4-m31 vs 4-m15','b4-m31','b4-m15'),
      ('dev','4.25-m31 vs 4.25-m15','b4.25-m31','b4.25-m15'),
      ('dev','3-m15 vs 3-m31','b3-m15','b3-m31'),
      ('dev','3-m31 vs 3-m27 (sensitivity|res=1)','b3-m31','b3-m27'),
      ('dev','3-m31 vs 3-m29 (diag|res=1)','b3-m31','b3-m29'),
      ('dev','3-m31 vs 3-m23 (protect|res=1)','b3-m31','b3-m23'),
      ('dev','3-m15 vs 3-m11 (sensitivity)','b3-m15','b3-m11'),
      ('dev','4-m00 vs 4-m15 (trellis OFF)','b4-m00','b4-m15'),
      ('dev','4.25-m00 vs 4.25-m15 (trellis OFF)','b4.25-m00','b4.25-m15'),
      ]
for st,lab,a,b in comp:
    try: x,y=N(st,a),N(st,b)
    except KeyError as e: print('  falta',e); continue
    mu,ee,t,c,lo,hi=par(x,y)
    res='SI' if abs(t)>1.96 else 'NO (IC95 cruza 0)'
    print(f'{st+": "+lab:34s} {len(x):4d} {mu:+9.5f} {ee:8.5f} {t:+8.2f} {c:+10.2f} [{lo:+9.2f},{hi:+9.2f}]  {res}')

print()
print('FACTORIAL a 3 bits, mitad con trellis=1 (16 mascaras impares, dev raw_ppl):')
res={}
for m in range(1,32,2):
    try: res[m]=math.exp(N('dev','b3-m%02d'%m).mean())
    except KeyError: pass
print('  ', {m:round(v,3) for m,v in sorted(res.items())})
nom=['trellis','diag','sensitivity','protect','residual']
print('  efecto principal (razon geometrica de PPL al activar la bandera, dentro de trellis=1):')
for i in (1,2,3,4):
    on=[math.log(v) for m,v in res.items() if m>>i & 1]; off=[math.log(v) for m,v in res.items() if not (m>>i & 1)]
    if on and off:
        print(f'    {nom[i]:12s} x{math.exp(np.mean(on)-np.mean(off)):.4f}  (n={len(on)} vs {len(off)})')
