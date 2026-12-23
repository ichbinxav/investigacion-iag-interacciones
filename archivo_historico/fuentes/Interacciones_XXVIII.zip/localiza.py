import csv
from pathlib import Path
import numpy as np
def locate(test,order,size):
 out=[];calls=volume=0
 def visit(a,known=False):
  nonlocal calls,volume
  if not known:
   calls+=1;volume+=len(a)
   if not test(a):return False
  if len(a)==1:out.append(a[0])
  else:
   h=len(a)//2
   left=visit(a[:h])
   visit(a[h:],not left)
  return True
 for i in range(0,len(order),size):visit(order[i:i+size])
 return out,calls,volume
def main():
 with open('localiza.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow('base b eventos j auto volumen mejor'.split()+['c'+str(i) for i in range(15)])
  for f in sorted(Path('datos').glob('*.npz')):
   d=np.load(f);s=int(d['split'].item());x=d['x'].astype(float);y=d['y'].astype(int)
   L=(len(y)-s)//128;history=np.zeros(15)
   for b in np.linspace(0,L-1,min(L,120),dtype=int):
    sl=slice(s+128*b,s+128*(b+1));v=x[sl];t=y[sl].tolist()
    plans=[(list(range(128)),1)]+[(o,2**p) for o in (list(range(128)),np.argsort(v,kind='stable').tolist()) for p in range(1,8)]
    j=int(history.argmin())
    hits,c,vol=locate(lambda a:any(t[i] for i in a),*plans[j])
    rebuilt=[int(i in hits) for i in range(128)]
    costs=[locate(lambda a:any(rebuilt[i] for i in a),*p)[1] for p in plans]
    history+=costs
    assert rebuilt==t and costs[j]==c
    wr.writerow([f.stem,b,sum(t),j,c,vol,min(costs),*costs])
if __name__=='__main__':main()
