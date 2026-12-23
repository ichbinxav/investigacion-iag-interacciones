"""Diagnostic 2x2 experiment. Run in a separate process after the primary evaluation."""
from eval12 import *
from choose12 import features
from score12 import assess
import reader11,io
def map_mask(record,meta):
 p=0;ans={}
 for l in range(28):
  for k in names(l):
   n=meta['body'][k]['d']//512
   ans[k]=tuple(record[p:p+n]);p+=n
 assert p==len(record)
 return ans
def read(k,bits):
 h,o,m,streams=packed(k)
 data=b''.join(serialize(h,streams,bits))
 return reader11.decode(io.BytesIO(data)),[len(data),hashlib.sha256(data).hexdigest()]
def evaluate_tail():
 d,meta,floor,budget,c,ss,t,v=features()
 plan=json.load(open('plans12.json'))['models']['G']
 bits=np.array([int(a) for a in plan['mask']])
 amounts={j:int(c[(bits==1)&(d['layer']==j)].sum()) for j in (24,25,26,27)}
 assert amounts[25]==0 and max(amounts,key=amounts.get)==27
 labels=['00','10','01','11']
 upgrades=[(bits==1)&(d['layer']==l) for l in (23,27)]
 assert all(c[b].sum()>0 for b in upgrades)
 old=json.load(open('manifest12.json'))['G']
 info={'A':23,'B':27,'size':{},'units':{},'G':{},'G_per_MB':{},'bytes':{},'manifest':{}}
 for key,m in zip(['A','B'],upgrades):
  info['size'][key]=int(c[m].sum());info['units'][key]=int(m.sum())
  info['G'][key]=float((ss['G'][m,0]-ss['G'][m,1]).sum())
  info['G_per_MB'][key]=info['G'][key]*1e6/info['size'][key]
 z=[]
 for code in labels:
  b=bits.copy()
  for i,q in enumerate(code):
   if q=='0':b[upgrades[i]]=0
  info['bytes'][code]=int(floor+c@b)
  masks=map_mask(b,meta)
  x=np.load(R/'state23.npy')
  assert x.shape==(2048,D)
  log={}
  def get(k):
   w,count=read(k,masks[k]);log[k]=count
   l=int(k.split('.')[2])
   if l not in (23,27) or code[(l-23)//4]=='1':assert old[k]==count
   return w
  for l in range(23,28):
   x=reader11.block(x,l,T,read_tiny(out,l),cfg,get)
   print(code,l,flush=True)
  assert len(log)==35 and sum(old[k][0]-q[0] for k,q in log.items())==plan['bytes']-info['bytes'][code]
  info['manifest'][code]=log
  z.append(x)
 y=np.load('scores12.npz')['labels']
 loss,pred,conf=assess(np.stack(z),y)
 np.savez('factorial12.npz',names=labels,labels=y,loss=loss,pred=pred,conf=conf)
 base=np.load('scores12.npz')
 diff=abs(loss[-1]-base['loss'][CODES.index('G')])
 info['replay_abs_max']=float(diff.max())
 info['replay_same_tokens']=int((pred[-1]==base['pred'][CODES.index('G')]).sum())
 assert info['replay_abs_max']<1e-3
 json.dump(info,open('factorial12.json','w'),allow_nan=False,indent=1)
if __name__=='__main__':evaluate_tail()
