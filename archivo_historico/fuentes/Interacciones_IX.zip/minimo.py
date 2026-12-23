"""Smallest retrospective certificate. The verifier ignores the selection policy."""
from pathlib import Path
import numpy as np, itertools, csv
def classify(m,s,q,H):
 if not m:return -1
 d=(m-1)*(m*q-s*s);u=m*H-s
 if u>0 and u*u>d:return 0
 if u<=0 and u*u>=d:return 1
 return 2
def shortest(seq,H):
 # seq includes valid values only. Output indices to reveal.
 best=([],0,0)
 for side in (0,1):
  a=sorted((abs(z-H),i) for i,z in enumerate(seq) if (z>=H)==side)
  s=q=l=0
  for r,(v,i) in enumerate(a):
   s+=v;q+=v*v
   while s*s<(r-l)*q or (not side and s*s==(r-l)*q):
    z=a[l][0];s-=z;q-=z*z;l+=1
   if r+1-l>best[2]-best[1]:best=(a,l,r+1)
 a,l,r=best
 keep=[i for v,i in a[l:r]]
 return sorted(set(range(len(seq)))-set(keep))
def exhaustive(x,h):
 n=len(x)
 for r in range(n,0,-1):
  for a in itertools.combinations(x,r):
   if classify(r,sum(a),sum(v*v for v in a),h)!=2:return n-r
 return n
def test():
 rng=np.random.default_rng(3492);cases=0
 for n in range(1,11):
  for a in itertools.combinations_with_replacement(range(6),n):
   for h in (1,3,5):
    assert len(shortest(a,h))==exhaustive(a,h)
    cases+=1
 for n in range(2,15):
  for j in range(40):
   a=rng.integers(0,200,n).tolist();h=int(rng.integers(1,220))
   assert len(shortest(a,h))==exhaustive(a,h);cases+=1
 print('Exhaustive controls',cases,flush=True)
def process(x,w,H):
 rows=np.pad(x,(0,(-len(x))%w),constant_values=-1).reshape(-1,w)
 n=(rows>=0).sum(1);pos=rows.clip(0)
 S=pos.sum(1);Q=(pos**2).sum(1)
 d=(n-1)*(n*Q-S*S);u=n*H-S
 clear=((u>0)&(u*u>d))|((u<=0)&(u*u>=d))
 show=[]
 for i in np.flatnonzero(~clear):
  ids=np.flatnonzero(rows[i]>=0)
  a=rows[i,ids].tolist()
  for j in shortest(a,H):show.append((int(i)*w+int(ids[j]),a[j]))
 idx=np.array([i for i,v in show],dtype='i8')
 vals=np.array([v for i,v in show],dtype='i8')
 if w==15 and H==8000:
  np.savez_compressed('certificado.npz',n=n,s=S,q=Q,idx=idx,values=vals,gaps=np.flatnonzero(x<0),size=len(x),w=w,H=H)
 # independent verification of every decision by moments
 np.add.at(n,idx//w,-1);np.add.at(S,idx//w,-vals);np.add.at(Q,idx//w,-vals**2)
 d=(n-1)*(n*Q-S*S);u=n*H-S
 hi=(u<=0)&(u*u>=d);lo=(u>0)&(u*u>d)
 assert ((n==0)|hi|lo).all()
 ans=np.repeat(hi,w)[:len(x)];ans[idx]=vals>=H
 assert (ans[x>=0]==(x[x>=0]>=H)).all()
 return (w,H,int((~clear).sum()),len(idx),int((vals>=H).sum()))
if __name__=='__main__':
 x=np.load('potencia.npy').astype('i8')
 with open('minimos.csv','w') as f:
  wr=csv.writer(f);wr.writerow('block threshold ambiguous revealed revealed_positive'.split())
  for w in (5,15,60):
   for h in (7000,8000,9000,10000):
    r=process(x,w,h);print(r,flush=True);wr.writerow(r)
 test()

