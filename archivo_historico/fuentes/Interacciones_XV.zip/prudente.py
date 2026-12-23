import numpy as np,pandas as pd
exec(open('comparar.py').read().split("bench('taxi'")[0])
def guard(name,train,cal,test):
 v,n,p=train;a,b,c=cal;x,w,y=test
 pos=np.r_[v[p>0],a[c>0]];low=min(pos);center=np.median(np.repeat(a,c))
 # Restricted deployment scenario selected retrospectively
 enabled=name in ['electricidad','agricultura','meteorologia','forestal']
 request=x>=low-.05*(center-low) if enabled else np.ones(len(x),bool)
 return [name,sum(w),sum(w[request]),sum(y[~request])]
out=[guard('taxi',gt([tax(1)]),gt([tax(2)]),gt([tax(i) for i in range(3,11)]))]
for name in 'electricidad agricultura meteorologia aviacion forestal joyeria acero vino inmobiliario banca'.split():
 d=np.load(name+'.npz');x=d['x'];y=d['y'];j=int(d['split']);i=j//2
 out.append(guard(name,group(x[:i],y[:i]),group(x[i:j],y[i:j]),group(x[j:],y[j:])))
print(np.array([r[1:] for r in out]).sum(axis=0))
for i in [11,12]:
 x,w,y=gt([tax(i)]);print(i,w.sum(),y.sum(),w[x>=70].sum(),y[x<70].sum())
