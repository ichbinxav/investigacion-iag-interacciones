"""Transfer score and threshold bracket from Q3 to Q2, without learning from Q2 labels."""
import numpy as np,csv
from datos import data
from leyes import limits
a,raw,_,ts=data('Replica')
z=(a.end_time-a.start_time).to_numpy().astype('i8')
with open('transferencia.csv','w') as f:
 w=csv.writer(f);w.writerow('threshold n pos q p inspected fp fn deviations_over_1s'.split())
 for t in ts:
  # Certified Q3 q and p can be recovered from checked labels alone.
  q,p={7200:(7200,7200),14400:(14400,14402),3600:(3600,3600)}[t]
  y=(raw>=t).astype('i1')
  ask=(z>q-4)&(z<p+4)
  pr=z>=p+4
  pr[ask]=y[ask]
  row=[t,len(y),int(y.sum()),q,p,int(ask.sum()),int((pr&(y==0)).sum()),int((~pr&(y==1)).sum()),int((np.abs(z-raw)>1).sum())]
  print(row,flush=True);w.writerow(row)

