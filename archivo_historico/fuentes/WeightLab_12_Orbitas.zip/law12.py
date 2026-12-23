"""Finite tests, independent of the model quality estimates."""
from choose12 import *
from scipy.stats import spearmanr
def summary(a):
 return dict(zip(('p10','median','p90'),map(float,np.quantile(a,[.1,.5,.9]))))
def dot2(a,b):return np.sum(a*b,axis=-1)
def study():
 d,meta,floor,budget,c,ss,t,v=features()
 plan=json.load(open('plans12.json'))
 stats=d['stats'];n=d['n']
 r=8*c/n
 eligible=(r>.05)&np.all(stats[:,:,2:4]>0,axis=(1,2))
 # Local, measured on reserved contexts. Discrepancy relative to observed energy.
 def energy(mask):
  q=stats[mask,:,3]
  ratio=q[:,1]/q[:,0]
  estimate=2**(-2*r[mask])
  return dict(n=int(mask.sum()),rate_change=summary(r[mask]),measured=summary(ratio),
   predicted=summary(estimate),empirical_exponent=summary(-np.log2(ratio)/r[mask]),
   relative_error_pct=summary(100*abs(estimate/ratio-1)),within20=int(np.sum(abs(estimate/ratio-1)<=.2)),
   better=int(np.sum(ratio<1)))
 ans=dict(total=len(c),fit=energy(eligible))
 # Cross term, using coordinates excluded from allocation. One stripe is changed
 # from the all-low baseline in this surrogate, no new model forwards are implied.
 def direction(v):
  a=v[:,0,:];b=v[:,1,:];G=a.sum(0)
  gamma=2**(-r);q=dot2(a,a);cross=a@G
  predicted=2*(1-gamma)*cross-(1-gamma)**2*q
  delta=a-b;actual=2*(delta@G)-dot2(delta,delta)
  err=b-gamma[:,None]*a
  bound=2*np.linalg.norm(G-(1-gamma[:,None])*a,axis=1)*np.linalg.norm(err,axis=1)+dot2(err,err)
  assert np.all(abs(actual-predicted)<=bound+1e-8*np.maximum(1,abs(actual)))
  cos=dot2(a,b)/np.sqrt((q*dot2(b,b)).clip(1.e-64))
  k=eligible&(q>0)&(dot2(b,b)>0)
  sign=(predicted[k]>0)==(actual[k]>0)
  cert=k&(abs(predicted)>bound)
  assert np.all((predicted[cert]>0)==(actual[cert]>0))
  return dict(n=int(k.sum()),cosine=summary(cos[k]),above_095=int((cos[k]>.95).sum()),
   directional_relative_error=summary(np.linalg.norm(err[k],axis=1)/np.linalg.norm(b[k],axis=1)),
   signs_correct=int(sign.sum()),always_improve=int((actual[k]>0).sum()),improve_forecast=int((predicted[k]>0).sum()),sign_certificates=int(cert.sum()),
   rho_gain=float(spearmanr(predicted[k],actual[k]).statistic))
 ans['direction_hold']=direction(v);ans['direction_fit']=direction(t)
 normalized=stats[:,:,3].copy()
 for name in meta['body']:
  m=d['key']==name
  normalized[m]/=np.mean(d['prior'][m]**2)
 ans['local']={}
 for code in CODES:
  a=np.array([int(u) for u in plan['models'][code]['mask']])
  gains=ss['G' if code=='C' else code][:,0]-ss['G' if code=='C' else code][:,1]
  realized=normalized[:,0]-normalized[:,1]
  s=eligible
  ans['local'][code]=dict(reserved_error=float(normalized[np.arange(len(c)),a].sum()),
     rank_vs_local_energy=float(spearmanr(gains[s]/c[s],realized[s]/c[s]).statistic))
 # Check stability when the correlation term is used. Values are comparable
 # between allocations in the same split, not between the two data subsets.
 for label in ('cross_train','cross_hold'):
  w=plan['models']
  ans[label+'_C_vs_G_pct']=100*(w['C']['objective'][label]/w['G']['objective'][label]-1)
 json.dump(ans,open('law12.json','w'),allow_nan=False,indent=2)
 print(json.dumps(ans,indent=1))
if __name__=='__main__':study()
