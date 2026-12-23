from all import Chosen, np,json
from model import Model
from scipy.special import softmax,logsumexp
from pathlib import Path
import struct
def load(m):
 cache={k:list(m.stream(k)) for k in m.idx}
 m.stream=lambda k:iter(cache[k])
 head=np.vstack([w for i,w in cache['embed_out.weight']])
 return head[m.mapping] if hasattr(m,'mapping') else head
def features(m,head,ids):
 for s in np.array_split(ids,max(1,(len(ids)+2)//3)):
  yield m.hidden(s)@head.T,s[:,1:].ravel()
def train(m,H):
 ids=np.load('cal.npy')
 z=[x for x,y in features(m,H,ids)]
 a=np.zeros(50304);b=a.copy()
 for x in z:
  a+=softmax(x,axis=1).sum(0)
  b+=(x-x.mean(1,keepdims=True)).sum(0)
 return a/ids[:,:-1].size,b/ids[:,:-1].size
def evaluate(m,H,ds,choices):
 arr=[]
 for z,y in features(m,H,np.load(ds+'.npy')):
  scores=[]
  for t,b in choices:
   x=z*t+b
   scores.append((logsumexp(x,1)-x[np.arange(len(y)),y]).reshape(-1,128).mean(1))
  arr.append(scores)
 return np.concatenate(arr,axis=1)
teacher=Model(70,'safe');m=Chosen('negative');H=load(m)
a,b=train(m,H);ta,tb=train(teacher,load(teacher))
opts=[];names=[]
for name,base in [('none',np.zeros_like(a)),('logmass',np.log((ta+1e-8)/(a+1e-8))),('shift',tb-b)]:
 for factor in ([0] if name=='none' else [.25,.5,1.]):
  for t in (1.,.95):
   v=np.rint(base*factor*32).clip(-127,127).astype('i1')
   opts.append((t,v.astype('f')/32));names.append((name,factor,t))
v=evaluate(m,H,'dev',opts);i=int(v.mean(1).argmin())
print(names[i],np.exp(v.mean(1)),flush=True)
t,b=opts[i];path=Path('bias25.bin')
path.write_bytes(struct.pack('<ff',t,32)+(b*32).astype('i1').tobytes())
d=path.read_bytes();t,s=struct.unpack('<ff',d[:8]);b=np.frombuffer(d,'i1',offset=8).astype('f')/s
w=evaluate(m,H,'hold',[(1.,np.zeros_like(b)),(t,b)])
res=dict(options=names,dev=np.exp(v.mean(1)).tolist(),best=names[i],hold=np.exp(w.mean(1)).tolist(),bpw=(m.bytes+len(d))*8/m.total,loss=w.tolist())
print(res['hold'],res['bpw']);assert res['bpw']<=2.5
json.dump(res,open('bias25.json','w'),indent=2)
