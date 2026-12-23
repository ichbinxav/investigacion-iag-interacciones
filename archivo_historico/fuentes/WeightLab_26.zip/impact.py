from core26 import *
from scipy.special import softmax
def start():
 fp=cache(Model(70,'fp'))
 ms={a:Fresh('wl%d'%a) for a in (250,275,300,325,350,400)}
 ids=np.load('cal.npy');order=np.argsort(ms[300].mapping)
 head=np.vstack([w for _,w in fp.stream('embed_out.weight')]);tiny=ids[:4,:33]
 def hidden():return fp.hidden(tiny)
 X=hidden()
 ref=X@head.T;P=softmax(ref,1)
 def KL(x):
  y=x@head.T
  return max(0.,float(np.mean(logsumexp(y,1)-logsumexp(ref,1)+np.sum(P*(ref-y),1))))
 items=[]
 for k,arr in ms[300].idx.items():
  if len(arr[0][1])!=2:continue
  if 'embed' in k:
   w=np.vstack([w for _,w in fp.stream(k)])[order]
  else:w=fp.weight(k)
  for j,(i,sh,_,_) in enumerate(arr):
   costs={};truth=w[i:i+sh[0]]
   for a,m in ms.items():
    _,s,o,n=m.idx[k][j];m.file.seek(o)
    v=recover(m.file.read(n),s);err=v-truth
    if 'layers' in k:
     orig=fp.weight(k);orig[:]=v
     # The cached array must be restored after every intervention.
     try:val=KL(hidden())
     finally:orig[:]=backup[k]
    elif k=='embed_out.weight':
     r=X@err.T;val=float(np.mean(np.sum(P[:,order[i:i+sh[0]]]*(np.exp(np.clip(r,-10,10))-1-r),axis=1)))
    else:
     val=float(np.mean(err**2)/np.mean(truth**2))*(.5+j)**(-1.1)
    costs[a]=[int(n),val]
   items.append([k,j,int(np.prod(sh)),costs])
  print(k,len(items),flush=True)
 Path('importance.json').write_text(json.dumps(items))
def allocate():
 items=json.load(open('importance.json'))
 ms={a:Fresh('wl%d'%a) for a in (250,275,300,325,350,400)}
 bytype=lambda k:k if 'embed' in k else 'layers'
 for k,j,size,c in items:
  for a in list(c):c[int(a)]=c.pop(a)
 for typ in ['layers','embed_out.weight','gpt_neox.embed_in.weight']:
  subset=[z for z in items if bytype(z[0])==typ]
  scale=sum(z[3][300][1] for z in subset)
  factor={'layers':.45,'embed_out.weight':.35,'gpt_neox.embed_in.weight':.20}[typ]/scale
  for _,_,_,c in subset:
   for a in c:c[a][1]*=factor
 target=int(ms[300].total*3/8)-ms[300].bytes-5000
 def choose(lam):
  picks={};cost=0
  for k,j,s,c in items:
   v=min(c,key=lambda t:c[t][1]+lam*c[t][0])
   picks[(k,j)]=v;cost+=c[v][0]-c[300][0]
  return cost,picks
 lo,hi=0,1
 for _ in range(60):
  mid=(lo+hi)/2
  if choose(mid)[0]<=target:hi=mid
  else:lo=mid
 delta,picks=choose(hi)
 out=Writer(70,'impact')
 out.add('_order',0,[0],z(np.argsort(ms[300].mapping).astype('<u2').tobytes()))
 for k,arr in ms[300].idx.items():
  for j,(i,sh,_,_) in enumerate(arr):
   v=picks.get((k,j),300);m=ms[v];_,s,o,n=m.idx[k][j];m.file.seek(o)
   out.add(k,i,sh,m.file.read(n))
 out.finish()
 print('high share',sum(s for k,j,s,c in items if picks[k,j]==400)/out.n)
 assert os.stat(out.name).st_size*8/out.n<=3
 m=cache(Fresh('impact'))
 for ds in ('dev','hold'):score(m,'impact',ds)
if __name__=='__main__':
 orig=Model(70,'fp');backup={k:orig.weight(k).copy() for k in orig.idx if 'layers' in k and len(orig.idx[k][0][1])==2}
 start();allocate()
