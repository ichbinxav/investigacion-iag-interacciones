import numpy as np
from collections import defaultdict
d=defaultdict(list)
for l in open('full.txt'):
 i,m,*a=l.split();d[m].append(list(map(float,a)))
for m,a in d.items():
 assert len(a)==6
 a=np.array(a)
 if m=='extra':print(m,a.mean(0))
 else:print(m,a[:,-(14 if m in ['K','MAP','pairs','orig'] else 12)-1].mean(),np.median(a[:,1 if m in ['K','MAP','pairs','orig'] else 2]))
for m in ('0','2'):
 for t in ('hold','alice'):
  a=np.array([l.split()[3:] for l in open('transfer.txt') if l.split()[1:3]==[m,t]],float)
  print(m,t,a.mean(0),100*(1-a.mean(0)[2]/a.mean(0)[0]))
