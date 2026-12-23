"""Efecto pareado por ventana de 'sensitivity' (bit 2 de la mascara) en dev, separado por trellis y presupuesto."""
import json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[2];K=R/'campana_4bits/dev'
C=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/dev')
def N(b,m):
    for q in(C,K):
        f=q/f'b{b}-m{m:02d}/result.json'
        if f.is_file(): return np.array(json.loads(f.read_text())['raw_window_nll'])
for t in(1,0):
    for b in('2.5','2.75','3'):
        E=[]
        for m in range(32):
            if m&4 or (m&1)!=t: continue
            x,y=N(b,m|4),N(b,m)
            if x is not None and y is not None:
                d=x-y;E.append((d.mean(),d.mean()/(d.std(ddof=1)/math.sqrt(len(d)))))
        E=np.array(E);print(f'trellis={t} bits={b}: pares {len(E)}, mejoran {(E[:,0]<0).sum()}, |t|>1,96 a favor {(E[:,1]<-1.96).sum()} en contra {(E[:,1]>1.96).sum()}, media geometrica {100*math.expm1(E[:,0].mean()):+.2f} %')
