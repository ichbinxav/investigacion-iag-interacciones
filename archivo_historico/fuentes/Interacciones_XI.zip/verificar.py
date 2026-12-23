"""Offline test. Each decision sees three auxiliary fields and selectively queries VPact."""
import numpy as np
from pathlib import Path
import csv
data=np.load('estaciones.npz')
for name in ['meteo','saale']:
 a=data[name].astype('i8')
 saved={int(row['threshold']):row for row in csv.DictReader(open(name+'_doble.csv')) if row['year']=='all'}
 x=a[:,0]*a[:,1];z=a[:,2]
 for t,L,U,l,u in [(25,24958780,25011684,2103,2107),(24,23982820,24000180,2038,2039),(22,21993150,21994713,1899,1899)]:
  low1=x<=L-2*16378;high1=x>=U+2*16378
  low2=(z<=l-2)&(z>-99900);high2=(z>=u+2)&(z<99900)
  low=low1&low2;high=high1&high2
  rows=np.flatnonzero(~(low|high))
  answer=high.copy()
  answer[rows]=a[rows,3]>=100*t
  # Only now open the entire validation target vector.
  truth=a[:,3]>=100*t
  counts=[len(a),int(truth.sum()),len(rows),int((answer&~truth).sum()),int((truth&~answer).sum())]
  assert counts==[int(saved[t][c]) for c in ('n','pos','qdual','fpdual','fndual')]
  print(name,t,counts)
  j=int(np.flatnonzero(low)[0])
  mod=truth.copy();mod[j]=True
  assert np.array_equal(mod[rows],truth[rows]) and not answer[j]

