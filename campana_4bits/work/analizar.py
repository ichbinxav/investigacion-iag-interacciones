#!/usr/bin/env python3
"""Analiza las corridas nuevas: bytes exactos, bits/peso del plan, PPL e IC.

Reutiliza la contabilidad de bytes de extraer.py (sensibilidad/) sobre records.json.
Uso: python3 -I analizar.py <base_dir> <shapes.json>
"""
import json, sys, math, re
from pathlib import Path
import numpy as np

BASE = Path(sys.argv[1])
SHAPES = json.loads(Path(sys.argv[2]).read_text())


def desglose(tagdir):
    """Bytes por categoria y reparto de bits por tesela, leido de records.json."""
    recs = json.loads((tagdir / 'records.json').read_text())
    cat = dict(assets=0, formato=0, raw=0, scale=0, residual=0, payload=0)
    hist = {2: 0, 3: 0, 4: 0}
    pesos_por_b = {2: 0, 3: 0, 4: 0}
    grupos_por_b = {2: 0, 3: 0, 4: 0}
    for name, off, length in recs:
        hdr = 12 + len(name.encode())
        if name.startswith('asset:'):
            cat['assets'] += hdr + length; continue
        if name == 'format':
            cat['formato'] += hdr + length; continue
        kind, rest = name.split(':', 1)
        if kind == 'raw':
            cat['raw'] += hdr + length; continue
        if kind == 'scale':
            cat['scale'] += hdr + length; continue
        if kind == 'residual':
            cat['residual'] += hdr + length; continue
        tname, i = rest.rsplit(':', 1)
        i = int(i)
        rows, cols = SHAPES[tname]
        R = min(128, rows - i)
        ng = R * (cols // 128)
        b = (((length - 1) / ng) - 2) / 16
        assert abs(b - round(b)) < 1e-9, (tname, i, b)
        b = int(round(b))
        cat['payload'] += hdr + length
        hist[b] += 1
        pesos_por_b[b] += R * cols
        grupos_por_b[b] += ng
    return cat, hist, pesos_por_b, grupos_por_b


def ic(nll, nivel=1.96):
    """IC de la PPL por el delta sobre la media de NLL entre ventanas."""
    v = np.asarray(nll, dtype=float)
    n = len(v)
    mu = v.mean()
    ee = v.std(ddof=1) / math.sqrt(n)
    return math.exp(mu), math.exp(mu - nivel * ee), math.exp(mu + nivel * ee), mu, ee, n


filas = []
for stage in ('dev', 'test'):
    sd = BASE / stage
    if not sd.is_dir():
        continue
    for d in sorted(sd.iterdir()):
        rj = d / 'result.json'
        if not rj.is_file():
            continue
        r = json.loads(rj.read_text())
        f = dict(stage=stage, etiqueta=d.name, bits=r['target_bits'], mask=r['mask'],
                 bytes=r['payload_bytes'], bits_ef=r['effective_bits'],
                 raw_ppl=r['raw_ppl'], ppl=r['ppl'], acc=r['accuracy'],
                 T=r['temperature'], n_vent=r['scored_windows'],
                 tok=r['window_token_count'], seg=r['seconds_dequantized'],
                 dev_sha=r['dev_sha256'][:12], test_sha=r['test_sha256'][:12])
        p, lo, hi, mu, ee, n = ic(r['raw_window_nll'])
        f.update(ppl_ic=(p, lo, hi), nll_mu=mu, nll_ee=ee)
        f['nll'] = r['raw_window_nll']
        if (d / 'records.json').is_file():
            cat, hist, pw, gw = desglose(d)
            tot = sum(cat.values())
            f.update(cat=cat, hist=hist, pesos_por_b=pw, grupos_por_b=gw,
                     bytes_recalc=tot, N=r['parameters'],
                     bits_recalc=tot * 8 / r['parameters'])
        filas.append(f)

json.dump(filas, (BASE / 'work' / 'nuevas.json').open('w'), indent=1)

print(f"{'stage':5s} {'etiqueta':10s} {'bits_obj':>8s} {'mask':>4s} {'bytes':>10s} "
      f"{'bits/peso':>10s} {'raw_ppl':>12s} {'IC95':>26s} {'acc':>7s} {'b2/b3/b4 teselas':>20s}")
for f in filas:
    h = f.get('hist', {})
    p, lo, hi = f['ppl_ic']
    print(f"{f['stage']:5s} {f['etiqueta']:10s} {f['bits']:8.2f} {f['mask']:4d} "
          f"{f['bytes'] or 0:10d} {f['bits_ef'] or float('nan'):10.6f} {f['raw_ppl']:12.4f} "
          f"[{lo:10.4f},{hi:10.4f}] {f['acc']:7.4f} "
          f"{h.get(2,0):6d}/{h.get(3,0):5d}/{h.get(4,0):5d}")
    if 'bits_recalc' in f:
        assert abs(f['bytes_recalc'] - f['bytes']) == 0, (f['etiqueta'], f['bytes_recalc'], f['bytes'])
print('\n(bytes recalculados de records.json coinciden exactamente con payload_bytes)')
