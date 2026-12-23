import os,sys,struct,csv
from pathlib import Path
import numpy as np
from experiment import blocks
files=sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz'))
reference={(a['base'],int(a['b'])):a for a in csv.DictReader(open('residual.csv'))}
def batch():
 return [(f.stem,list(blocks(f))) for f in files]
if __name__=='__main__':
 assert len(files)==14
 n=p=0
 with open('bank.bin','wb') as o:
  for name,rows in batch():
   o.write(struct.pack('<i',len(rows)))
   print(name,len(rows))
   for b,x,y in rows:
    a=reference[name,b];n+=128;p+=y.bit_count()
    assert np.isfinite(x).all()
    o.write(np.asarray(x,dtype='<f8').tobytes()+y.to_bytes(16,'little')+struct.pack('<6i',b,*[int(a[k]) for k in ['calls','predictor','bits','volume','signed']]))
 assert n==820864 and p==23654
