from run import data
from codec import decode
from pathlib import Path
import numpy as np,math,struct,json
from scipy.special import log_softmax
W,A,T=data();report=json.load(open('results.json'));losses=np.load('losses.npz')
from multi import unpack
report.update(json.load(open('multi.json')));losses={**dict(losses),**dict(np.load('multi.npz'))}
from wide import unpack as wide_unpack
report.update(json.load(open('wide.json')));losses.update(dict(np.load('wide.npz')))
ref=T@W.T;lp=log_softmax(ref,axis=1);p=np.exp(lp);top=ref.argmax(1)
matches={}
for key in ['0_greedy','0_swap0.5','1_swap0.5','2_swap0.5','3_swap0.5','multi_greedy','multi_swap0.5','wide_greedy','wide_swap0.5']:
 if key not in report:continue
 f=Path(key+'.bin');assert f.stat().st_size==report[key][0]
 with f.open('rb') as h:
  assert struct.unpack('<4sIII',h.read(16))==((b'WW24' if key.startswith('wide') else b'WM24' if key.startswith('multi') else b'WL24'),5120,3584,64)
  sc=np.exp2(((np.unpackbits(np.frombuffer(h.read(2688),'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32).astype('f')/16)
  order=np.frombuffer(h.read(7168),'<u2');assert np.array_equal(np.sort(order),np.arange(3584))
  pred=[]
  for _ in range(80):
   m=np.zeros((64,28),bool)
   for i in range(64):
    x=int.from_bytes(h.read(3),'little');assert x<math.comb(28,10)
    for k in range(10,0,-1):
     j=max(j for j in range(28) if math.comb(j,k)<=x);m[i,j]=True;x-=math.comb(j,k)
   bias=np.frombuffer(h.read(128),'<f2');z=np.empty((64,28,128),'f')
   for k,b in [(~m,2),(m,3)]:
    w=16*b+2;z[k]=(wide_unpack if key.startswith('wide') else unpack if key.startswith('multi') else decode)(np.frombuffer(h.read(w*k.sum()),'u1').reshape(-1,w),b)
   pred.append(T[:,order]@(z.reshape(64,3584)/sc).T+bias)
  assert not h.read()
  pred=np.hstack(pred);mse=np.mean((pred-ref)**2);print(key,mse,f.stat().st_size,'KL',np.sum(p*(lp-log_softmax(pred,axis=1)))/len(p),'match',sum(top==pred.argmax(1)),flush=True)
  assert abs(mse-report[key][2])<2e-6
  if key=='0_greedy':old=pred.argmax(1)==top
  new=pred.argmax(1)==top;matches[key]=new;print('won',sum(~old&new),'lost',sum(old&~new))
np.savez('matches.npz',**matches)
for k in losses:
 x=losses['0_greedy'];y=losses[k];j=np.random.default_rng(24).integers(21,size=(10000,21));print(k,report[k],1-y.sum()/x.sum(),np.quantile(1-y[j].sum(1)/x[j].sum(1),[.025,.975]),sum(y<x))
seq=np.load('data/fair20.npz')['seq']
def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
cal=set.union(*(grams(r) for r in seq[:20]))
keep=[]
for r in seq[20:]:
 keep.append(not bool(cal & grams(r)))
 cal.update(grams(r))
keep=np.array(keep)
print('drop',np.where(~keep)[0])
for k in matches:
 x=losses['0_greedy'][keep];y=losses[k][keep]
 print('clean',k,y.mean(),1-y.sum()/x.sum(),sum(y<x),matches[k].reshape(21,24)[keep].sum())
