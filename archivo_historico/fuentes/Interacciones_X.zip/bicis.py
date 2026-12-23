from datos import bike
import numpy as np,csv,itertools
h,d=bike()
d=d.set_index('dteday')
cols=[c for c in h if c not in ('dteday','registered','casual')]
# The hourly complementary count is unavailable. The daily file is available.
train=h.yr==0
a=h.loc[train];z=h.loc[~train]
agg=a.groupby('dteday').registered.sum()
dc=d.loc[agg.index]
accepted=[k for k in dc if (dc[k]==agg).all()]
caps=[k for k in cols if (a[k]>=a.registered).all()]
print('hourly',len(h),len(a),len(z),'day columns',len(dc.columns),'hour columns',len(cols),'sum',accepted,'upper',caps)
assert set(accepted)=={'registered'}
u=min(caps,key=lambda k:a[k].sum())
print('tightest',u)
assert u=='cnt'
def run(t,mode):
 reads,fp,fn=0,0,0
 for date,block in z.groupby('dteday'):
  x=block.registered.to_numpy()
  M=int(d.loc[date,accepted[0]])
  U=block[u].to_numpy(dtype=int) if mode!='sum' else np.full(len(x),M)
  assert M==sum(x) and np.all(x<=U)
  S=M;B=sum(U);out=np.full(len(x),-1)
  for i in np.argsort(-U,kind='stable'):
   lo=max(0,S-B+U[i]) if mode!='cap' else 0
   hi=min(S,U[i]) if mode!='cap' else U[i]
   if hi<t:out[i]=0;continue
   if lo>=t:out[i]=1;continue
   v=x[i];S-=v;B-=U[i];out[i]=int(v>=t);reads+=1
  fp+=sum((out==1)&(x<t));fn+=sum((out==0)&(x>=t))
 assert fp==fn==0
 return [reads,fp,fn]
with open('bicis.csv','w') as f:
 w=csv.writer(f);w.writerow('threshold seen2011 cases2012 mode reads fp fn'.split())
 for t in (400,500,600,700):
  for m in ['sum','cap','both']:
   row=[t,sum(a.registered>=t),sum(z.registered>=t),m]+run(t,m)
   print(row);w.writerow(row)
# Count training violations in an empirical relationship
for k in caps:
 print(k,'cap failures test',int((z[k]<z.registered).sum()))
print('highest observed',a.registered.max(),z.registered.max())

