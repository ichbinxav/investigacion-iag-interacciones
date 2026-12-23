from report19 import *
aw=np.load('awloss.npz')
assert np.array_equal(aw['seq'],seq) and np.array_equal(aw['factor'],F)
A=aw['loss'];ia=A[:,:48].mean(1).argmin()
def vals(v):
 return np.array([v[48:192].mean(),v[192:].reshape(24,24)[ok].mean()])
print('AWQ raw/adjusted',np.exp(vals(A[4])),np.exp(vals(A[ia])),F[ia])
for adj in (False,True):
 v=cal if adj else L[:,4]
 m=vals(A[ia if adj else 4]);r=np.minimum(m,vals(v[1]));r[0]=min(r[0],np.log(gptq))
 print('adjusted',adj,'reference',np.exp(r),'limits',1.02*np.exp(r),'choice PPL',np.exp(vals(v[win])),'pct',100*np.expm1(vals(v[win])-r))
 d=(v[win,192:]-A[ia if adj else 4,192:]).reshape(24,24)[ok].mean(1)
 print('vs AWQ relative %, CI',100*np.expm1(d.mean()),100*np.expm1(np.quantile(d[idx].mean(1),[.025,.975])))
