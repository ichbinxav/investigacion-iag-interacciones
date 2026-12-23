import numpy as np
def filtrar(valores,umbral):
 idx=np.flatnonzero(valores>=umbral)
 return idx
if __name__=='__main__':
 import csv,glob
 # Reconstitute binary indicators for the transfer volume test only.
 n=hits=0
 for i in range(3,11):
  with open('%02d.parquet.csv'%i) as f:
   a=list(csv.DictReader(f))
  y=np.repeat(np.array([int(r['y']) for r in a],dtype=np.int8),[int(r['n']) for r in a])
  idx=filtrar(y,1)
  check=np.zeros_like(y);check[idx]=1
  assert np.array_equal(check,y)
  n+=len(y);hits+=len(idx)
 print(n,hits,100*(1-hits/n))
