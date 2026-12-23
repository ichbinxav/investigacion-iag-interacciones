"""Recompute the supplementary test without weights."""
import numpy as np,json,csv
def run():
 rows=list(csv.DictReader(open('wide12.csv')))
 assert len(rows)==360
 a=np.array([[float(r[k]) for k in ('layer','stripe','nominal','bytes','parameters','measured','energy')] for r in rows]).reshape(-1,8,7)
 assert np.allclose(a[:,:,2],np.arange(1.75,5.26,.5))
 assert np.allclose(a[:,:,3]*8/a[:,:,4],a[:,:,5])
 assert len(set((r['matrix'],r['stripe']) for r in rows))==45
 assert all(int(r['layer'])==int(r['matrix'].split('.')[2]) for r in rows)
 for j in range(45):
  assert len(set((r['matrix'],r['stripe']) for r in rows[j*8:j*8+8]))==1
 h=a[:,1:,5]-a[:,0:1,5]
 val=a[:,1:,6]/a[:,0:1,6]
 assert np.all(h>0) and np.all(val>0)
 q=2**(-2*h)
 l=a[:,0,0];assert sorted(set(l))==[0,7,14,21,27]
 const=np.array([np.median(val[l!=i]) for i in l])[:,None]
 matched=np.stack([np.median(val[l!=i],axis=0) for i in l])
 def summary(z):
  x=np.abs(z/val-1)*100
  return dict(median=float(np.median(x)),mean=float(np.mean(x)),p90=float(np.quantile(x,.9)),log_mae=float(np.mean(abs(np.log2(z/val)))))
 def fit(x,z):return float((x.ravel()@(-np.log2(z)).ravel())/np.sum(x**2))
 out=dict(n=int(h.size),improved=int((val<1).sum()),step_decreases=int((np.diff(a[:,:,6],axis=1)<0).sum()),
  exponent=fit(h,val),dR=[float(h.min()),float(h.max())],law=summary(q),constant=summary(const),by_step=summary(matched),bands=[])
 for j in range(7):
  out['bands'].append(dict(nominal=float(a[0,j+1,2]),dR=float(np.median(h[:,j])),predicted=float(np.median(q[:,j])),observed=float(np.median(val[:,j])),exponent=fit(h[:,j],val[:,j]),medape=float(np.median(abs(q[:,j]/val[:,j]-1))*100),baseline=float(np.median(abs(matched[:,j]/val[:,j]-1))*100)))
 json.dump(out,open('wide12.json','w'),allow_nan=False,indent=2)
 print({k:v for k,v in out.items() if k!='bands'})
if __name__=='__main__':run()
