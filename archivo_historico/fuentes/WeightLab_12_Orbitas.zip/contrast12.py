"""Sensitivity of the local power-law test to near-constant rate changes."""
from choose12 import *
from scipy.stats import spearmanr
def assess():
 d=np.load('features12.npz');x=d['stats'];n=d['n']
 r=8*(x[:,1,0]-x[:,0,0])/n
 ok=(r>.05)&np.all(x[:,:,2:4]>0,axis=(1,2))
 l=d['layer'][ok];r=r[ok]
 a=x[ok,1,3]/x[ok,0,3]
 y=-np.log2(a)
 def metrics(pred):
  err=abs(pred/a-1)
  return dict(mape=float(err.mean()*100),medape=float(np.median(err)*100),within_20pct=int((err<=.20).sum()),log2_MAE=float(np.mean(abs(np.log2(pred/a)))))
 const=np.zeros_like(a);est=np.zeros_like(a);sl=[];blocks=[]
 for j in range(28):
  train=(l!=j)
  cc=(y[train]@r[train])/(r[train]@r[train]);sl.append(float(cc))
  const[~train]=np.median(a[train])
  est[~train]=2**(-cc*r[~train])
  blocks.append([j,int(sum(~train)),float(np.median(y[~train]/r[~train])),float(np.median(a[~train])),float(np.median(abs(2**(-2*r[~train])/a[~train]-1)))*100])
 main=2**(-2*r)
 res=dict(n=int(a.size),exponent_ls=float((y@r)/(r@r)),loo_min=min(sl),loo_max=max(sl),min_dR=float(r.min()),max_dR=float(r.max()),pct_between_090_098=float(100*np.mean((r>=.9)&(r<=.98))),
          fixed_exponent=metrics(main),flat_quarter=metrics(.25),empirical_constant_loo=metrics(const),fitted_exponent_loo=metrics(est),
          corr_rate_log_ratio=float(spearmanr(r,y).statistic),blocks=blocks)
 json.dump(res,open('contrast12.json','w'),allow_nan=False,indent=2)
 print({k:v for k,v in res.items() if k!='blocks'})
if __name__=='__main__':assess()
