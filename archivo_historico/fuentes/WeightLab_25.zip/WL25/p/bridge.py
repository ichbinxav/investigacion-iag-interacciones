from all import Full,Chosen,np,json
from model import Model
from scipy.special import logsumexp
from pathlib import Path
import sys
def hidden(m,key):
 return np.vstack([m.hidden(x) for x in np.array_split(np.load(key+'.npy'),{'cal':2,'dev':2,'hold':9}[key])])
def fit(x,y,r):
 x=x.astype(float);y=y.astype(float)
 H=x.T@x
 L=np.linalg.cholesky(H+np.eye(512)*H.trace()/512*.3)
 Z=np.linalg.solve(L,x.T@(y-x))
 U,S,V=np.linalg.svd(Z,full_matrices=False)
 return np.linalg.solve(L.T,U[:,:r]*S[:r]).astype('<f2'),V[:r].astype('<f2')
def test(m,split,x,head,variants):
 labels=m.mapping[np.load(split+'.npy')[:,1:].ravel()]
 rows=[]
 for t in range(0,len(x),256):
  sl=slice(t,t+256);y=labels[sl];z=x[sl];raw=z@head.T
  diffs={}
  block=[]
  for r,c,temp in variants:
   if r not in diffs:diffs[r]=((z@A[:,:r].astype('f'))@B[:r].astype('f'))@head.T
   out=(raw+c*diffs[r])*temp
   block.append(logsumexp(out,1)-out[np.arange(len(y)),y])
  rows.append(np.array(block))
 return np.hstack(rows).reshape(len(variants),-1,128).mean(2)
source=Model(70,'safe')
teacher=hidden(source,'cal')
for name in ['negative','joint']:
 m=Chosen('negative') if name=='negative' else Full('joint')
 A,B=fit(hidden(m,'cal'),teacher,24)
 head=np.vstack([w for i,w in m.stream('embed_out.weight')])
 variants=[(0,0.,1.),(0,0.,.95)]+[(r,c,t) for r in (4,24) for c in (.25,.5,1.) for t in (.95,1.)]
 dev=test(m,'dev',hidden(m,'dev'),head,variants)
 i=int(dev.mean(1).argmin());r,c,t=variants[i]
 data=np.array([r,c,t],'<f4').tobytes()+A[:,:r].tobytes()+B[:r].tobytes()
 path=Path(name+'.correction');path.write_bytes(data);d=path.read_bytes()
 r,c,t=np.frombuffer(d,'<f4',3);r=int(r);A=np.frombuffer(d,'<f2',512*r,12).reshape(512,r);B=np.frombuffer(d,'<f2',512*r,12+1024*r).reshape(r,512)
 b=test(m,'hold',hidden(m,'hold'),head,[(0,0.,1.),(r,c,t)])
 res=dict(mode=name,variants=variants,dev=np.exp(dev.mean(1)).tolist(),best=variants[i],bpw=8*(m.bytes+len(d))/m.total,hold_ppl=np.exp(b.mean(1)).tolist(),window_loss=b.tolist())
 print(name,res['best'],res['bpw'],res['hold_ppl'],flush=True)
 json.dump(res,open(name+'_bridge.json','w'),indent=2)
