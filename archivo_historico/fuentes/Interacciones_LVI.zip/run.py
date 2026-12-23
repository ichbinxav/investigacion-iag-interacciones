import numpy as np, math, csv
from sklearn.datasets import load_digits
from collections import defaultdict
# likelihood ratio against conditional probability of a nonzero >= 1/2.
# alternative nonzero probability .1. Worst correction of up to four zeros to ones.
def cert(m,t): return (m-t)*math.log(1.8)+t*math.log(.2)-4*math.log(9)>=math.log(2000)
def trial(x,seed,mode,block,seq):
 rng=np.random.default_rng(seed); bad=set(rng.choice(np.arange(1,71),4,False)); calls=multi=f=spent=0; found=set(); cache={}; n=len(x)
 def read(s,phase):
  nonlocal calls,multi,f
  if calls>=256: raise TimeoutError
  calls+=1; multi+=len(s)>1; y=x[s].sum()+rng.uniform(-1,1)
  if f<4 and ((mode==1 and calls in bad) or (mode==2 and phase=='search' and abs(y)>1) or (mode==3 and phase=='check' and abs(y)>1) or (mode==4 and phase=='vote')):
   f+=1; return 0 if abs(y)>1 else 100
  return y
 def search(s,y,e):
  if abs(y)<=e or not len(s):return
  if len(s)==1:
   if abs(y)>40:found.add(int(s[0]))
   return
  l,h=np.array_split(s,2); z=read(l,'search');search(l,z,1);search(h,y-z,e+1)
 def vote(i):
  nonlocal spent
  a=b=0; limit=5-spent
  while max(a,b)<limit:
   if abs(read([i],'vote'))>40:a+=1
   else:b+=1
  spent+=min(a,b);return a>b
 try:
  for s in np.array_split(np.arange(n),n//block):search(s,read(s,'search'),1)
  for stage in range(2):
   for _ in range(8):
    s=np.array(sorted(set(range(n))-found),int);s=s[rng.random(len(s))<.5];search(s,read(s,'search'),1)
   for i in sorted(found):
    if i not in cache:cache[i]=vote(i)
   found={i for i in cache if cache[i]}
   if len(found)==15:return calls,multi,0,int(found!=set(np.flatnonzero(x)))
   s=np.array(sorted(set(range(n))-found),int);t=0
   for m in range(1,81 if seq else 38):
    mask=s[rng.random(len(s))<.5];t+=abs(read(mask,'check'))>1
    if t>4:break
    if (seq and cert(m,t)) or (not seq and m==37):return calls,multi,0,int(found!=set(np.flatnonzero(x)))
  return calls,multi,1,0
 except TimeoutError:return calls,multi,1,0

def main():
 digits=load_digits().images.reshape(-1,64); rows=[]
 for dataset,N in [('synthetic',240),('digits',120)]:
  for i in range(N):
   seed=81000+i; rng=np.random.default_rng(seed);x=np.zeros(256)
   if dataset=='synthetic':
    j=rng.choice(256,seed%16,False);x[j]=rng.choice([-1,1],len(j))*rng.uniform(80,120,len(j))
   else:
    d=(digits[2*i]-digits[2*i+1]); j=np.argsort(abs(d))[-15:];j=j[d[j]!=0];x[j]=np.sign(d[j])*(80+40*abs(d[j])/16)
   for mode in range(5):
    for block in (16,32,256):
     for seq in (False,True):rows.append([dataset,seed,mode,block,int(seq),*trial(x,seed,mode,block,seq)])
 with open('results.csv','w') as f:
  w=csv.writer(f);w.writerow('dataset seed mode block sequential calls collective abstain error'.split());w.writerows(rows)
if __name__=='__main__':main()
