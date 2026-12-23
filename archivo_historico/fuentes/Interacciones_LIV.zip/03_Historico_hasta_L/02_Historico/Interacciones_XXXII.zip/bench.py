import csv,numpy as np
from pathlib import Path
from experiment import blocks,plans,search
from engine import *
prior={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('gain.csv'))}
def binary(y,x,b,name):
 p=plans(x)[prior[name,b]];O=Oracle(simulated(y));cache={}
 def read(q):
  if q not in cache:cache[q]=O.query(list(indices(q)),0)
  return cache[q]
 assert search(read,p)==y
 return O.stats()
# fixed tariff scenarios in units per binary query, plus per bit and inclusion
tariffs=[(1,1,1,0,0),(1,1.3,2,.05,.002),(1,2,5,.1,.01)]
def cost(s,t):
 c,b,v,o,q,w=s
 return o*t[0]+q*t[1]+w*t[2]+b*t[3]+v*t[4]
def main():
 with open('bench.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','pos','method','calls','bits','volume','or','count','weighted','sel0','sel1','sel2'])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   cums=np.zeros((3,15));pos=np.ones(8);total=np.ones(8)*2
   for b,x,y in blocks(f):
    r=list(range(128));s=np.argsort(x,kind='stable').tolist();rank={i:j//16 for j,i in enumerate(s)};prob=[pos[rank[i]]/total[rank[i]] for i in r]
    ps=[('binary',None,None,None)]+[(m,o,h,p) for m,o,h,p in [
     ('count',r,128,None),('count',s,128,None),('count',s,128,prob),('count',s,32,None),
     ('moment1',r,128,None),('moment1',s,128,None),('moment2',r,128,None),('moment2',s,128,None),
     ('moment3',r,128,None),('moment3',s,128,None),('moment3',s,64,None),('moment3',s,32,None),
     ('pack',s,8,None),('pack',s,128,None)]]
    # deterministic initial rule selects binary for expensive weighted, count for cheap
    selected=[int(np.argmin(a)) if (a!=0).any() else 0 for a in cums]
    for j,(m,o,h,p) in enumerate(ps):
     if j==0:stats=binary(y,x,b,f.stem)
     else:
      O=Oracle(simulated(y));z=recover(O,o,m,h,p);assert z==y,(f,b,j,z,y)
      stats=O.stats()
     wr.writerow([f.stem,b,y.bit_count(),j,*stats,*[int(j==i)for i in selected]])
     for k,t in enumerate(tariffs):cums[k,j]+=cost(stats,t)
    for i in r:pos[rank[i]]+=int(y>>i&1);total[rank[i]]+=1
   stream.flush();print(f.stem,flush=True)
if __name__=='__main__':main()
