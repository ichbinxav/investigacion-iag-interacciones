import csv,random,numpy as np
from pathlib import Path
from experiment import blocks,plans,search
from engine import *
from dynamic import build,solve
from bench import tariffs,prior
def methods(x,prob,b=None,base=None,binary_plan=None):
 r=list(range(128));s=np.argsort(x,kind='stable').tolist()
 a=[None]+[(m,o,h,p) for m,o,h,p in [
 ('count',r,128,None),('count',s,128,None),('count',s,128,prob),('count',s,32,None),
 ('moment1',r,128,None),('moment1',s,128,None),('moment2',r,128,None),('moment2',s,128,None),
 ('moment3',r,128,None),('moment3',s,128,None),('moment3',s,64,None),('moment3',s,32,None),
 ('pack',s,8,None),('pack',s,128,None)]]
 a +=[(m,o,h,None) for m,o,h in [(m,o,h) for m in ['moment4','moment6','moment8','moment12','moment16'] for o in [r,s] for h in [128]]+[('moment6',s,64),('moment8',s,64)]]
 a += [('bayes',s,128,prob)]
 def decoder(O,j):
  if j==0:
   p=plans(x)[prior[base,b] if binary_plan is None else binary_plan];cache={}
   def read(q):
    if q not in cache:cache[q]=O.query(list(indices(q)),0)
    return cache[q]
   return search(read,p)
  if j<28:
   m,o,h,p=a[j];return recover(O,o,m,h,p)
  return solve(O,[r,s][(j-28)%2],A[(j-28)//2])
 return decoder
A=[build(t,w)[0]for t in tariffs for w in [True,False]]
def check(O,z):
 a=list(range(128));return O.query(a,3,[1 if z>>i&1 else -1 for i in a])==z.bit_count()
def recover3(decode,j,Os):
 try:z=decode(Os[0],j)
 except ValueError:return decode(Os[1],j)
 if check(Os[1],z):return z
 if check(Os[2],z):return z
 return decode(Os[1],j)
def budget(decode,j,O,e):
 while True:
  try:
   z=decode(O,j)
   if e==0 or all(check(O,z)for _ in range(e+1)):return z
  except ValueError:pass
  if e==0:return None
  e-=1
def channel(y,mode):
 if mode==0:return simulated(y&(y-1))
 if mode==1:return simulated(0)
 if mode==2:return simulated((1<<128)-1)
 return simulated(y)
def random_reader(y,rng,repeat):
 physical=[0]
 def read(a,k,w):
  v=simulated(y)(a,k,w)
  lo=-sum(t<0 for t in w) if k==3 else 0
  hi=1 if k==0 else len(a) if k==1 else sum(t for t in w if t>0)
  rs=[]
  for _ in range(repeat):
   physical[0]+=1
   t=v
   if rng.random()<.01:t=v+1 if v<hi else v-1
   rs.append(t)
   if len(rs)==2 and rs[0]==rs[1]:return rs[0]
  return sorted(rs)[len(rs)//2]
 return Oracle(read),physical
def main():
 import pandas as pd
 sel=pd.read_csv('selected.csv');sel=sel[(sel.scope=='all')&(sel.tariff==0)]
 selected={(r.base,int(r.b)):int(r.method) for r in sel.itertuples()}
 rng=random.Random(3101)
 with open('robust.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','pos','method','clean','countverify','signedverify','unsigned','signed','commonlost','noisy_trials','noisy_fn','noisy_fp','noisy_fail','noisy_calls']+['f'+str(i)+str(m)for i in range(3)for m in range(3)])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   pos=np.ones(8);total=np.ones(8)*2
   for b,x,y in blocks(f):
    s=np.argsort(x,kind='stable').tolist();rank={i:j//16 for j,i in enumerate(s)};prob=[pos[rank[i]]/total[rank[i]] for i in range(128)]
    j=selected[f.stem,b];dec=methods(x,prob,b,f.stem)
    O=Oracle(simulated(y));z=dec(O,j);assert z==y
    U=Oracle(simulated(y));S=Oracle(simulated(y));assert check_count(U,z,128) and check(S,z)
    Os=[Oracle(simulated(y))for _ in range(3)];assert recover3(dec,j,Os)==y
    clean=sum(o.calls for o in Os)
    faults=[]
    for i in range(3):
     for mode in range(3):
      Os=[Oracle(channel(y,mode)if k==i else simulated(y))for k in range(3)]
      assert recover3(dec,j,Os)==y,(f,b,i,mode)
      faults.append(sum(o.calls for o in Os))
    blind=y&(y-1);Os=[Oracle(simulated(blind if i<2 else y))for i in range(3)]
    stuck=recover3(dec,j,Os);assert stuck==blind
    fn=fp=fail=physical=0
    for _ in range(10):
     N,c=random_reader(y,rng,3);v=budget(dec,j,N,2);physical+=c[0]
     if v is None:fail+=1;continue
     fn+=(y&~v).bit_count();fp+=(v&~y).bit_count()
    wr.writerow([f.stem,b,y.bit_count(),j,O.calls,U.calls,S.calls,O.calls+U.calls,clean,(y&~stuck).bit_count(),10,fn,fp,fail,physical,*faults])
    for i in range(128):pos[rank[i]]+=int(y>>i&1);total[rank[i]]+=1
   stream.flush();print(f.stem,flush=True)
if __name__=='__main__':main()
