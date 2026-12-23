import csv,math,numpy as np
from pathlib import Path
from experiment import blocks,plans,search
from engine import Oracle,indices,recover,simulated
# Strict oracle callback, only allowed read signature. Ground truth stays in closure.
def choose_or(O,p):
 cache={}
 def read(q):
  if q not in cache:cache[q]=O.query(list(indices(q)),0)
  return cache[q]
 return search(read,p)
def gbs(O,order,prevalence):
 # Adaptive search with learned prevalence, no true count provided.
 a=order[:];out=0
 h=max(1,min(128,2**int(max(0,math.floor(math.log2(.7/max(prevalence,1/128)))))))
 while a:
  q=a[:h]
  if not O.query(q,0):a=a[len(q):];continue
  # identify one positive, keeping untested halves in the queue
  while len(q)>1:
   j=len(q)//2;l=q[:j]
   if O.query(l,0):q=l
   else:
    a=a[j:];q=q[j:]
  out|=1<<q[0];a=a[1:]
 return out
def combbits(n,k):return (math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1))/math.log(2)
def run():
 rng=np.random.default_rng(3200)
 with open('audit.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','variant','positives','conditional_bits','binary','binary_bits','a_or','gbs','count','weighted','weighted_bits','weighted_volume'])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   scores={v:np.zeros(27) for v in ['actual','noaux','shuffle_aux','shuffle_y']}
   p={v:[1,128] for v in scores}
   for b,x,y in blocks(f):
    r=list(range(128));perm=rng.permutation(128)
    yy=sum(1<<int(perm[i])for i in indices(y))
    for variant,xx,z in [('actual',x,y),('noaux',np.zeros(128),y),('shuffle_aux',x[perm],y),('shuffle_y',x,yy)]:
     ps=plans(xx);j=min(range(27),key=lambda j:(scores[variant][j],j!=14,j));O=Oracle(simulated(z))
     out=choose_or(O,ps[j]);assert out==z
     # scores of unchosen plans replayed ONLY from recovered output
     costs=[]
     for pp in ps:
      R=Oracle(simulated(out));assert choose_or(R,pp)==out;costs.append(R.calls)
     scores[variant]+=costs
     s=np.argsort(xx,kind='stable').tolist();G=Oracle(simulated(z))
     a_or=Oracle(simulated(z));assert choose_or(a_or,(r,128,0))==z
     assert gbs(G,s,p[variant][0]/p[variant][1])==z
     p[variant][0]+=out.bit_count();p[variant][1]+=128
     C=Oracle(simulated(z));W=Oracle(simulated(z))
     assert recover(C,s,'count')==z and recover(W,s,'moment6')==z
     wr.writerow([f.stem,b,variant,out.bit_count(),combbits(128,out.bit_count()),O.calls,O.bits,a_or.calls,G.calls,C.calls,W.calls,W.bits,W.volume])
   stream.flush();print(f.stem,flush=True)
if __name__=='__main__':run()
