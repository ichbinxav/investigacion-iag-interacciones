"""Only retrospectively. Verify classifications with side features and a short list of labels.
No hidden labels or event counts enter verificar()."""
from datos import data
from leyes import *
import csv,sys
def verificar(a,r,mult,idx,values):
 n=len(a)
 assert len(idx)==len(np.unique(idx)) and min(idx)>=0 and max(idx)<n
 assert np.isin(values,[0,1]).all()
 known=np.zeros(n,bool);known[idx]=True;ref=None
 for name,x,d in formulas(a,r):
  for sign in [1,-1]:
   R=int(d*mult);q,p=limits(sign*x[idx],values)
   if q-p>=2*R:continue
   z=sign*x
   assert not ((~known)&(z>q-2*R)&(z<p+2*R)).any()
   ans=(z>=p+2*R).astype('i1');ans[idx]=values
   if ref is None:ref=ans
   else:assert np.array_equal(ref,ans)
 assert ref is not None
 return ref
def minimum(a,r,y,mult,mandatory):
 # For these files, either the mandatory labels suffice or one extra label refutes all residual wrong scores.
 idx=np.flatnonzero(mandatory);rest=~mandatory.copy()
 need=False
 for name,x,d in formulas(a,r):
  R=int(d*mult)
  for sign in [1,-1]:
   q,p=limits(sign*x[idx],y[idx])
   if q-p>=2*R:continue
   z=sign*x
   if feasible(z,y,R):continue
   need=True
   rest&=np.where(y==0,z>=p+2*R,z<=q-2*R)
 if need:
  if not rest.any():raise RuntimeError('more witnesses required')
  idx=np.append(idx,np.flatnonzero(rest)[0])
 return idx
if __name__=='__main__':
 with open('minimos.csv','w') as f:
  w=csv.writer(f);w.writerow('data threshold factor mandatory certificate positives'.split())
  for tag,m in [('Jena',1),('Chicago',1),('Energia',10)]:
   a,raw,r,ts=data(tag)
   for t in ts:
    file=tag+'_'+str(t)+'_'+str(m)+'.npz'
    y=(raw>=t).astype('i1')
    M=np.zeros(len(y),bool);M[np.load(file)['unavoidable']]=True
    idx=minimum(a,r,y,m,M)
    v=verificar(a,r,m,idx,y[idx])
    assert np.array_equal(v,y)
    np.savez_compressed('cert_'+file,idx=idx,values=y[idx])
    row=[tag,t,m,int(M.sum()),len(idx),int(v.sum())]
    print(row,flush=True);w.writerow(row);f.flush()

