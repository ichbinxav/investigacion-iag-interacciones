"""Comparación emparejada, solo desarrollo Galaxy Zoo; exploratoria."""
import hashlib
import json
import random
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'nucleo_comun' / 'v2'))
import nucleo2 as N
from ad_galaxias import Galaxias

data = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'nucleo_comun' / 'datos_nuevos' / 'galaxy_zoo' / 'desarrollo.npz'
ad = Galaxias(str(data))
order = sorted(range(len(ad.ids)), key=lambda j: hashlib.sha256(('calibra-v2-' + str(ad.ids[j])).encode()).digest())
cal, ev = order[:3000], order[3000:]
pol = N.aprende(ad, cal, riesgo=.02, delta=.05, semilla=0, caminos=N.Caminos(ad, cal), propuesta=[])
rng = random.Random('sorteo-evaluacion-0')
v2, simple, fv2, fs = [], [], [], []
for i in ev:
    e = pol.corre(ad, N.raiz(ad, i, rng.random(), conoce=False), conoce=False).e
    v2.append(e[1]); fv2.append(ad.fallo(e))
    state = ad.inicio(i)
    while True:
        counts = sorted(state[2], reverse=True)
        if counts[0] - counts[1] >= 5 or not ad.acciones(state):
            break
        state = ad.aplica(state, 'voto')
    simple.append(state[1]); fs.append(ad.fallo(state))
a, b = np.array(v2), np.array(simple)
gen = np.random.default_rng(20261223)
boot = gen.integers(0, len(a), (2000, len(a)), dtype=np.int32)
ratios = a[boot].mean(axis=1) / b[boot].mean(axis=1)
print(json.dumps(dict(n_cal=len(cal), n_eval=len(ev), v2=float(a.mean()), simple=float(b.mean()),
  ratio=float(a.mean()/b.mean()), ratio_ci95=np.quantile(ratios,[.025,.975]).tolist(),
  errors_v2=int(sum(fv2)), errors_simple=int(sum(fs)),
  note='Desarrollo, regla sencilla no recalibrada en esta prueba; no examen ni coste de vigilancia.')))
