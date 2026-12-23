"""Familywise bootstrap with paired text windows, 30 contrasts. The pooled
numbers are secondary only. No independence of adjacent words is assumed."""
import numpy as np,json,hashlib,csv,math
from pathlib import Path
from scipy.stats import spearmanr
from choose12 import CODES
def getcontrols(s,y):
 ref=[];acc=[]
 for code in ('gptq','awq'):
  q=np.load('reference/'+code+'/score_'+s+'.npz')
  assert np.array_equal(q['labels'].reshape(-1),y)
  ref.append(q['loss'].ravel().astype('d'));acc.append(q['acc'].mean())
 z=np.load('GPTQ.npz' if s=='main' else 'reference/score_extra.npz')
 ix=z['names'].tolist().index('matched')
 assert np.array_equal(z['labels'].ravel(),y)
 ref.append(z['loss'][ix].ravel().astype('d'));acc.append(z['acc'][ix].mean())
 if s=='main':
  assert np.array_equal(z['loss'][z['names'].tolist().index('nominal')],ref[0])
 return np.stack(ref),np.array(acc)
def boot(X,Y):
 # Two matrices of 8 window means in each lot, aligned within lot.
 diff=X[:,:,None,:]-Y[:,None,:,:]
 mean=diff.mean(-1);se=diff.std(-1,ddof=1)/np.sqrt(diff.shape[-1])
 rng=np.random.default_rng(20261221)
 errs=[]
 for k in range(X.shape[0]):
  counts=rng.multinomial(8,[1/8]*8,100000)
  d=diff[k].reshape(-1,8)
  std=se[k].reshape(-1);assert (std>0).all()
  e=((d.mean(1)-counts@d.T/8)/std)
  errs.append(e.max(1))
 crit=float(np.quantile(np.max(errs,axis=0),.95,method='higher'))
 return crit,np.max(mean+crit*se,axis=-1)
def analyze():
 a=np.load('scores12.npz');assert list(a['names'])==CODES
 y=np.concatenate([np.load(t+'.npy')[:8,1:].ravel() for t in ('test7','extra')])
 assert np.array_equal(a['labels'],y)
 assert np.array_equal(a['pred']==y,a['acc']) and np.isfinite(a['loss']).all()
 assert (a['loss']>=0).all() and (a['conf']>0).all() and (a['conf']<=1).all()
 plan=json.load(open('plans12.json'))
 X=a['loss'].reshape(len(CODES),2,8,128).mean(-1).transpose(1,0,2)
 acc=a['acc'].reshape(len(CODES),2,1024).mean(-1).T
 split=['main','extra']
 controls=['GPTQ','AWQ','GPTQ-E8']
 refs=[getcontrols(s,y[k*1024:(k+1)*1024]) for k,s in enumerate(split)]
 Y=np.stack([q[0] for q in refs]).reshape(2,3,8,128).mean(-1)
 winners=Y.mean(-1).argmin(1)
 best=np.take_along_axis(Y,winners[:,None,None],axis=1)[:,0]
 base=best.mean(1)
 crit,upper=boot(X,Y)
 ans=dict(bootstrap_critical=crit,n_windows=8,each_window=128,replicates=100000,
  controls={s:{n:dict(ppl=float(np.exp(Y[k,i].mean())),top1=float(refs[k][1][i])) for i,n in enumerate(controls)} for k,s in enumerate(split)},
  main_best=controls[winners[0]],extra_best=controls[winners[1]],
  models={},ranking={})
 for i,c in enumerate(CODES):
  model=plan['models'][c];tot=model['bytes']
  assert tot<=3331832224
  delta=X[:,i,:]-best
  item=dict(bytes=tot,bpw=tot*8/7615616512,pooled_pct=float(100*np.expm1(delta.mean())),
     pooled_ppl=float(np.exp(X[:,i].mean())),both=bool(np.all(delta.mean(1)<math.log(1.02))),
     supported=bool(np.all(upper[:,i]<math.log(1.02))))
  for k,s in enumerate(split):
   item[s]=dict(ppl=float(np.exp(X[k,i].mean())),pct=float(100*np.expm1(delta[k].mean())),
      upper=float(100*np.expm1(upper[k,i])),top1=float(acc[k,i]),wins=int((delta[k]<0).sum()),
      by_control={v:float(100*np.expm1(X[k,i].mean()-Y[k,j].mean())) for j,v in enumerate(controls)})
  ans['models'][c]=item
 for pred in CODES:
  u=[plan['models'][c]['objective'][pred] for c in CODES]
  ans['ranking'][pred]=dict(pick=CODES[int(np.argmin(u))],**{k:float(spearmanr(u,loss).statistic) for k,loss in [('main',X[0].mean(1)),('extra',X[1].mean(1)),('pooled',X.mean((0,2)))]})
 for k,loss in [('main',X[0].mean(1)),('extra',X[1].mean(1)),('pooled',X.mean((0,2)))]:
  ans['winner_'+k]=CODES[int(np.argmin(loss))]
 with open('results12.json','w') as f:json.dump(ans,f,allow_nan=False,indent=2)
 with open('comparacion12.csv','w') as f:
  w=csv.writer(f);w.writerow(['code','bytes','bits_per_parameter','sample','PPL','vs_best_pct','upper95_pct','top1','vs_GPTQ_pct','vs_AWQ_pct','vs_GPTQE8_pct'])
  for code,v in ans['models'].items():
   for s in split:
    z=v[s];w.writerow([code,v['bytes'],v['bpw'],s,z['ppl'],z['pct'],z['upper'],z['top1'],*z['by_control'].values()])
 with open('windows12.csv','w') as f:
  w=csv.writer(f);w.writerow(['sample','index',*controls,*CODES])
  for k,s in enumerate(split):
   for j in range(8):w.writerow([s,j,*Y[k,:,j],*X[k,:,j]])
 for c,r in ans['models'].items():print(c,r['bpw'],r['main']['pct'],r['extra']['pct'],r['pooled_pct'],r['both'],r['supported'])
 return ans
if __name__=='__main__':analyze()
