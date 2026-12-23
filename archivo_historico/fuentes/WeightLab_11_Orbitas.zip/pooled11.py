"""Secondary pooled summary, conditional on the three repeated configurations."""
import numpy as np,json
from uncertainty import analyze
from analyze11 import get,sizes,P,labels
from autovalidate import chosen
def measure():
 keep=chosen()
 def st(s):
  x,controls,_,_=get(s)
  ref=[np.load('gptq/score_'+s+'.npz')['loss'][0].ravel(),controls['AWQ'],controls['GPTQ-E8']]
  return x['loss'][[list(x['candidates']).index(i) for i in keep]],np.stack(ref)
 a,b=(np.hstack(i).reshape(len(i[0]),16,128).mean(2) for i in zip(st('main'),st('extra')))
 z=analyze(a,b,sizes()[keep]*8/P,model_names=[labels[j] for j in keep],control_names=['GPTQ','AWQ','GPTQ-E8'])
 q=z['candidates'][-1]
 assert abs(q['ppl']-np.exp(np.mean(a[-1])))<1e-8
 assert abs(q['vs_all']['pct']-100*np.expm1(np.mean(a[-1])-np.min(b.mean(1))))<1e-8
 with open('pooled.json','w') as f:json.dump(z,f,allow_nan=False,indent=2)
 for rec in z['candidates']:print(rec['name'],rec['ppl'],rec['vs_all']['pct'],rec['vs_all']['upper_pct'])
if __name__=='__main__':measure()
