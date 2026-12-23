import os,json,numpy as np,glob,hashlib
def read(n,mode):return json.load(open(f'{n}_{mode}_test.json'))
with open('RESULTADOS.md','w') as f:
 print('# Predicción en WikiText-2 · 3.072 objetivos por modelo\n',file=f)
 print('Las referencias son g4 y nf. Por cada modelo se toma la de menor perplejidad. Se muestra además g4float, un control con tablas de vocabulario FP16 y tamaño estimado. Los intervalos son descriptivos. Se remuestrearon las mismas 24 ventanas en cada pareja, 10.000 veces. Esta comparación incluye la selección experimental de variantes.\n',file=f)
 print('| Modelo | Variante | Bytes | Bits/peso | PPL ↓ | Top-1 % | Δ PPL % | IC 95 % del cambio |\n|---|---|---:|---:|---:|---:|---:|---:|',file=f)
 for n in (70,160,410):
  ref=min((read(n,mode) for mode in ('g4','nf')),key=lambda r:r['ppl'])
  for mode in ('fp','g4float','g4','nf','opt','tail','optindex','tailindex','relaxed'):
   if not os.path.exists(f'{n}_{mode}_test.json'):continue
   r=read(n,mode);d=np.subtract(r['loss'],ref['loss'])
   assert np.isclose(np.exp(np.mean(r['loss'])),r['ppl']) and len(d)*128==r['count']
   lo,hi=np.percentile(np.expm1(np.random.default_rng(42).choice(d,(10000,len(d))).mean(1))*100,[2.5,97.5])
   rel=np.expm1(d.mean())*100
   print('| %dM | %s | %d | %.6f | %.3f | %.2f | %+.2f | [%+.2f, %+.2f] |'%(n,mode,r['bytes'],r['bpw'],r['ppl'],r['accuracy']*100,rel,lo,hi),file=f)
