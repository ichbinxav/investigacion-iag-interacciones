"""No outcome-based tuning. Primary statistics are generated separately."""
import numpy as np, json, hashlib, csv
from statistics12 import CODES,getcontrols
from pathlib import Path
def run():
 b=np.load('scores12.npz');u=np.load('factorial12.npz');v=np.load('cv12.npz')
 assert np.array_equal(u['labels'],b['labels']) and np.array_equal(v['labels'],b['labels'])
 assert u['names'].tolist()==['00','10','01','11'] and v['names'].tolist()==['CV','unadjusted']
 pl=json.load(open('plans12.json'))['models']
 fac=json.load(open('factorial12.json'));corr=json.load(open('cv12.json'))
 assert hashlib.sha256(Path('delta12.bin').read_bytes()).hexdigest()==corr['checksum']
 assert corr['total']==corr['unadjusted']+corr['extra']<=3331832224
 assert fac['bytes']['11']==pl['G']['bytes']
 assert all(x<=3331832224 for x in fac['bytes'].values())
 assert abs(b['loss'][CODES.index('G')]-u['loss'][-1]).max()==fac['replay_abs_max']
 assert (b['pred'][CODES.index('G')]==u['pred'][-1]).sum()==fac['replay_same_tokens']
 out={'factorial':{},'CV':{},'scores':{},'pred_order_A_first':bool(fac['G_per_MB']['A']>fac['G_per_MB']['B'])}
 scores=np.vstack([u['loss'],v['loss']]);names=list(u['names'])+list(v['names'])
 acc=np.vstack([u['pred'],v['pred']])==b['labels']
 assert np.isfinite(scores).all() and scores.min()>=0
 f=1000000
 for n,key in enumerate(('main','extra')):
  ix=slice(n*1024,(n+1)*1024)
  ref=getcontrols(key,b['labels'][ix])[0].mean(-1).min()
  L=scores[:,ix].reshape(6,8,128).mean(-1)
  a,z,w,d,x,y=L
  t=d-z-w+a
  def rec(val):
   return dict(mean=float(val.mean()),se=float(val.std(ddof=1)/np.sqrt(8)),positive=int((val>0).sum()))
  A=(a-z)*f/fac['size']['A'];B=(a-w)*f/fac['size']['B']
  AB=(w-d)*f/fac['size']['A'];BA=(z-d)*f/fac['size']['B']
  out['factorial'][key]=dict(A_if_no_B=rec(A),A_if_B=rec(AB),B_if_no_A=rec(B),B_if_A=rec(BA),
    interaction=rec(t),A_first=bool(A.mean()>B.mean()),A_first_conditional=bool(AB.mean()>BA.mean()))
  out['CV'][key]=dict(vs_base_pct=float(100*np.expm1((x-y).mean())),wins=int((x<y).sum()),vs_G_pct=float(100*np.expm1((x-b['loss'][CODES.index('G'),ix].mean()).mean())))
  out['scores'][key]={str(s):dict(PPL=float(np.exp(L[i].mean())),delta_pct=float(100*np.expm1(L[i].mean()-ref)),top1=float(acc[i,ix].mean())) for i,s in enumerate(names)}
 json.dump(out,open('more12.json','w'),indent=2,allow_nan=False)
 print('Interaction',[(k,v['interaction']) for k,v in out['factorial'].items()]);print(out['CV'])
if __name__=='__main__':run()
