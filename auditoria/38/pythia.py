import json,numpy as np
from pathlib import Path
L=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Local_Mac/MPS')
W={}
for v in('safe','negative'):
    d=json.loads((L/f'mps_{v}_63_exploratory.json').read_text())
    for k in('cpu_windows','mps_windows'):
        x=d[k]
        if not W: print(type(x).__name__, list(x[0]) if isinstance(x[0],dict) else type(x[0]))
        key=[q for q in x[0] if 'nll' in q.lower() and isinstance(x[0][q],list)][0]
        W[v,k]=np.array([np.mean(r[key]) for r in x])
        print(v,k,'ppl',np.exp(W[v,k].mean()),d['bits_per_parameter'])
r=np.random.default_rng(38)
for k in('cpu_windows','mps_windows'):
    d=W['negative',k]-W['safe',k];b=d[r.integers(0,63,(20000,63))].mean(1)
    print(k,'%+.4f %% [%.3f, %.3f]'%(100*np.expm1(d.mean()),*(100*np.expm1(np.quantile(b,[.025,.975])))))
