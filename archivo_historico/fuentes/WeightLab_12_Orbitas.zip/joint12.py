"""Exploratory simultaneous check for all five primary models and two controls in the CV ablation."""
from statistics12 import *
def run():
 x=np.load('scores12.npz');v=np.load('cv12.npz')
 assert np.array_equal(x['labels'],v['labels'])
 names=CODES+v['names'].tolist()
 X=np.vstack([x['loss'],v['loss']]).reshape(7,2,8,128).mean(-1).transpose(1,0,2)
 refs=[]
 for k,s in enumerate(('main','extra')):
  y=x['labels'][k*1024:(k+1)*1024]
  z=np.load('reference/sweep_'+s+'.npz');i=z['candidates'].tolist().index(15)
  assert np.array_equal(z['labels'].reshape(-1),y)
  refs.append(np.vstack([getcontrols(s,y)[0],z['loss'][i].reshape(-1)]))
 Y=np.stack(refs).reshape(2,4,8,128).mean(-1)
 crit,hi=boot(X,Y)
 avg=Y.mean(-1)
 res=dict(crit=crit,models={})
 for i,c in enumerate(names):
  item=dict(pass_both=bool(np.all(X[:,i].mean(-1)-avg.min(-1)<math.log(1.02))),support=bool(np.all(hi[:,i]<math.log(1.02))))
  for k,s in enumerate(('main','extra')):
   L=X[k,i].mean();d=L-avg[k].min()
   item[s]=dict(ppl=float(np.exp(L)),vs_gptq=float(100*np.expm1(L-avg[k,0])),vs_wl11=float(100*np.expm1(L-avg[k,-1])),vs_best=float(100*np.expm1(d)),upper=float(100*np.expm1(hi[k,i])))
  res['models'][c]=item
  print(c,'both',item['pass_both'],'supports',item['support'],*(round(item[k]['vs_best'],3) for k in ('main','extra')))
 json.dump(res,open('joint12.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':run()
