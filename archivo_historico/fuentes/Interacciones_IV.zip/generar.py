import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json,csv
import numpy as np
from pathlib import Path
p=Path(__file__).parent;R=p/'resultados';dest=p/'output';dest.mkdir(exist_ok=True)
def load(k):return json.loads((R/(k+'.json')).read_text())
raw=np.load(p/'datos/digitos.npz');x=raw['X'];y=raw['y'];examples=[]
for v in csv.DictReader(open(R/'votos.csv')):
    if v['method']!='reachable':continue
    i=int(v['idx'])
    assert y[i]==int(v['y'])
    examples.append(dict(idx=i,x=x[i].tolist(),y=int(v['y']),pred=int(v['prediction']),n=int(v['reads']),mask=v['mask']))
assert len(examples)==360
data=dict(forest=load('bosque'),cost=load('ahorro'),curve=load('intervalos'),networks=load('resumen_redes'),examples=examples)
src=(p/'informe.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__SCRIPT__',(p/'informe.js').read_text())
(dest/'Interacciones_IV.html').write_text(src)
