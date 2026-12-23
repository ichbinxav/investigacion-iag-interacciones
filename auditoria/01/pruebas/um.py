import json,glob,numpy as np
def lee(e): return [f for p in glob.glob(f'resultados/{e}__*.jsonl') for l in open(p) for f in json.loads(l)['mundos']]
mx=lambda f:max([float(x.split()[0]) for x in f['detalle'].values() if x.strip()])
for e,er in (('con','conraras'),('ric','ricraras'),('mix','mixraras'),('con100',None)):
    c=np.array([mx(f) for f in lee(e) if not f['ajena']]); print(e,'catalogo max sospecha: percentiles 50/95/99/max',np.percentile(c,[50,95,99,100]).round(2))
    if er:
        r=np.array([mx(f) for f in lee(er)]); print('  raras alarma con umbral (raras,catalogo)',{u:(int((r>u).sum()),int((c>u).sum())) for u in (3,2,1,0,-.5,-1,-2)})
