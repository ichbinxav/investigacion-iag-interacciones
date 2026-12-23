"""Sensitivity to an extra in-house 4.0 effective-bit reference. No refitting."""
import numpy as np,csv,json
from statistics12 import CODES,getcontrols,boot
def run():
 x=np.load('scores12.npz');assert list(x['names'])==CODES
 rg=list(csv.DictReader(open('reference/grid.csv')))[-1]
 b=float(list(rg.values())[1]);assert 3.99<b<=4.
 labels=['GPTQ','AWQ','GPTQ-E8','WL11']
 refs=[];desc={'bpw':b,'info':{},'models':{}}
 for k,s in enumerate(('main','extra')):
  y=x['labels'][k*1024:(k+1)*1024]
  z=np.load('reference/sweep_'+s+'.npz');j=z['candidates'].tolist().index(15)
  assert np.array_equal(z['labels'].reshape(-1),y)
  v=z['loss'][j].reshape(-1)
  refs.append(np.vstack([getcontrols(s,y)[0],v]))
  desc['info'][s]=dict(wl11=float(np.exp(v.mean())),top1=float(z['acc'][j].mean()))
 Y=np.stack(refs).reshape(2,4,8,128).mean(-1)
 X=x['loss'].reshape(5,2,8,128).mean(-1).transpose(1,0,2)
 crit,hi=boot(X,Y);desc['crit40']=crit
 e=np.arange(8);avg=Y.mean(-1)
 for k,s in enumerate(('main','extra')):
  desc['info'][s].update(winner=labels[int(np.argmin(avg[k]))],winning_ppl=float(np.exp(avg[k].min())),best_under_cap=labels[int(np.argmin(avg[k,2:])+2)],ppl_under_cap=float(np.exp(avg[k,2:].min())))
 for i,c in enumerate(CODES):
  desc['models'][c]={}
  for k,s in enumerate(('main','extra')):
   L=X[k,i].mean()
   gaps=np.array([X[k,i,e!=j].mean()-Y[k][:,e!=j].mean(-1).min() for j in e])
   desc['models'][c][s]=dict(all=float(100*np.expm1(L-avg[k].min())),limit=float(100*np.expm1(hi[k,i])),effective=float(100*np.expm1(L-avg[k,2:].min())),leave_out_pass=int((gaps<np.log(1.02)).sum()))
 json.dump(desc,open('effective12.json','w'),allow_nan=False,indent=2)
 print(desc['info'])
if __name__=='__main__':run()
