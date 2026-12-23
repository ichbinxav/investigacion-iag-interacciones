import numpy as np
from pathlib import Path
assert set(open('study14/download.log'))<=set(open('download.log'))
assert len(set(open('study14/download.log')))==29
z=np.load('study14/results.npz')
assert np.isfinite(z['loss']).all()
ids=z['ids']
def grams(rows):return {tuple(t[i:i+8]) for t in rows for i in range(len(t)-7)}
print('Shared eight-token sequences between new windows and calibration or old test', len(grams(ids[:6]) & grams(ids[6:])))
for j,k in enumerate(z['names']):
 a=z['loss'][j]
 print(k,'PPL calibration / old / new',*[round(np.exp(g.mean()),3) for g in np.split(a,[2,6])], 'correct', int(z['acc'][j,6:].sum()),'of 96')
print('GPTQ target',np.exp(z['loss'][0,6:].mean())*1.02)
print('All 29 source fragment hashes match earlier run')
