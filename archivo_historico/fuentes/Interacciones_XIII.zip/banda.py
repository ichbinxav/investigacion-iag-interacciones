import numpy as np
a=np.load('suelo.npy').astype(int)
sel=a[:,0]<=2020
x=(a[:,2]+a[:,3])/2
y=a[:,1]
r=max(abs(y[sel]-x[sel]))
print('training max test max',r,max(abs(y[~sel]-x[~sel])))
for t in [0,2000,2500]:
 for k in (1,1.5,2):
  lo=x-r*k;hi=x+r*k
  yes=lo>=t if t else hi<=0
  no=hi<t if t else lo>0
  target=y>=t if t else y<=0
  print(t,k,int(sum(~sel&~yes&~no)),int(sum(~sel&yes&~target)),int(sum(~sel&no&target)))
