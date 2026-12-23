"""Parameter fit on QKV only. Report errors on new projections."""
import numpy as np,csv,json
def load(fn,n):
 rows=list(csv.DictReader(open(fn+'.csv')))
 assert len(rows)==n*8
 a=np.array([[float(r[k]) for k in ('layer','stripe','nominal','bytes','parameters','measured','energy')] for r in rows]).reshape(-1,8,7)
 assert np.allclose(a[:,:,2],np.arange(1.75,5.26,.5)) and np.allclose(a[:,:,3]*8/a[:,:,4],a[:,:,5])
 assert len(set((r['matrix'],r['stripe']) for r in rows))==n
 return a[:,:,5],a[:,:,6],np.array([r['matrix'].rsplit('.',1)[-1] for r in rows[::8]])
def estimate():
 r,d,roles=load('wide12',45)
 z=2**(2*r)
 u=d[:,1:]/d[:,:1]
 k=(z[:,:1]-u*z[:,1:])/(1-u)
 slope=-np.log2(u);h=r[:,1:]-r[:,:1]
 exp=float((slope*h).sum()/(h*h).sum())
 return float(np.median(k)),exp,r,d
def run():
 k,exp,r0,d0=estimate()
 r,d,roles=load('transferlaw',36)
 assert (2**(2*r)>k).all()
 ans=dict(kappa=k,p=exp)
 for name,base in [('anchored',slice(None,1)),('adjacent',slice(None,-1))]:
  z=2**(2*r);h=r[:,1:]-r[:,base]
  truth=d[:,1:]/d[:,base]
  models={'classic':2**(-2*h),'finite':(z[:,base]-k)/(z[:,1:]-k),'empirical':np.median(d0[:,1:]/d0[:,base],axis=0)[None,:],'free_exponent':2**(-exp*h)}
  out={'n':int(truth.size),'models':{}}
  for label,model in models.items():
   e=np.abs(model/truth-1)*100
   out['models'][label]=dict(medape=float(np.median(e)),mape=float(e.mean()),p90=float(np.quantile(e,.9)),strata={i:float(np.median(e[roles==i])) for i in sorted(set(roles))},by_step=np.median(e,axis=0).tolist())
  ans[name]=out
  print(k,exp,name,{m:round(v['medape'],3) for m,v in out['models'].items()})
 json.dump(ans,open('transferlaw.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':run()
