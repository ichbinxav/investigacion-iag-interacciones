"""Adaptive ranking and uncertainty from 1,024 individual numeric observations.
No event counts. All other queries are binary and are charged one per record."""
from datos import data
from leyes import *
import csv,sys
def invert(z,v):
 # largest reversal of score over strictly increasing response, nonnegative
 o=np.argsort(v,kind='stable')
 x=z[o];values=v[o]
 m=np.r_[0,np.flatnonzero(values[1:]>values[:-1])+1]
 hi=np.maximum.accumulate(np.maximum.reduceat(x,m))
 lo=np.minimum.reduceat(x,m)
 return int((hi[:-1]-lo[1:]).max(initial=0))
def learn(a,r,ids,observed):
 opts=[]
 for name,x,d in formulas(a,r):
  if " + " in name or " - " in name:continue
  for sign in [1,-1]:
   u=sign*x[ids];span=int(np.ptp(u))
   if span==0:continue
   gap=invert(u,observed)
   R=max(d,gap+1)
   opts.append((R/span,('+' if sign==1 else '-')+'('+name+')',R,d,gap,sign,name))
 return min(opts)
def infer(z,R,S,answer,guard):
 n=len(z);labels=np.full(n,-1,dtype='i1')
 def ask(ix):
  ix=np.asarray(ix,dtype=int);fresh=ix[labels[ix]<0]
  labels[fresh]=answer(fresh)
  return labels[ix]
 ask(S)
 if guard:
  order=np.argsort(z,kind='stable')
  lo=-1;hi=n
  while hi-lo>1:
   j=(lo+hi)//2
   if ask([order[j]])[0]:hi=j
   else:lo=j
  seen=labels>=0
  q,p=limits(z[seen],labels[seen])
  if q-p<2*R:
   ask(np.flatnonzero((z>q-2*R)&(z<p+2*R)))
   seen=labels>=0
   q,p=limits(z[seen],labels[seen])
   if q-p<2*R:
    pred=np.where(seen,labels,z>=p+2*R)
    return pred,np.flatnonzero(seen),'accepted'
 ask(np.flatnonzero(labels<0))
 return labels,np.arange(n),'conflict' if guard else 'weak'
def run(tag,out,seeds):
 a,raw,r,ts=data(tag)
 for seed in seeds:
  S=np.random.default_rng(seed).choice(len(a),1024,replace=False)
  score,nm,R,d,gap,s,name=learn(a,r,S,raw[S])
  z=next(s*x for nm0,x,_ in formulas(a,r) if nm0==name)
  for t in ts:
   y=(raw>=t).astype('i1')
   pred,ids,status=infer(z,R,S,lambda i:y[i],score<=0.10)
   neg=(pred==0);pos=~neg
   fp=int((pos&(y==0)).sum());fn=int((neg&(y==1)).sum())
   valid=feasible(z,y,R)
   if valid:assert fp==fn==0
   if status=='accepted' and not valid:assert fp+fn>0
   if seed==413 and len(ids)<len(y):
    f=neg.copy();f[ids]=False
    j=int(np.flatnonzero(f)[0])
    # Explicit replay with a previously unmeasured positive at position j.
    new=y.copy();new[j]=1
    pr2,sel2,st=infer(z,R,S,lambda i:new[i],score<=0.10)
    assert np.array_equal(ids,sel2) and np.array_equal(pr2,pred) and not pr2[j]
    np.savez_compressed('unidad_'+tag+str(t)+'.npz',pilot=S,pilot_values=raw[S],idx=ids,obs=y[ids],predicted_pos=np.flatnonzero(pred),injected=j)
   row=[tag,t,seed,len(y),int(y.sum()),nm,R,d,gap,score,status,len(ids),int(valid),fp,fn]
   out.writerow(row)
   if seed==413:print(row,flush=True)
if __name__=='__main__':
 tags=sys.argv[1:] or ['Energia']
 for name in tags:
  with open('unidades_'+name+'.csv','w') as f:
   w=csv.writer(f);w.writerow('data threshold seed n pos formula radius base inversion ratio status reads valid fp fn'.split())
   run(name,w,list(range(413,423)))

