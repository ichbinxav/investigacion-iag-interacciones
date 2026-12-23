from report19 import *
for j,k in enumerate(tags):
 d=clean[j]-clean[2]
 print(k,'vs fixed % and CI',100*np.expm1(d.mean()),100*np.expm1(np.quantile(d[idx].mean(1),[.025,.975])))
p=int(a['winner'])-4
trace=[]
for l in reversed(range(28)):
 trace.append(p);p=int(np.load(f'learn19_{l}.npz')['parent'+str(p)])
print('gain trace',trace[::-1])
print('accuracy',np.mean(a['pred'][:,192:].reshape(8,24,24)[:,ok]==seq[17:,1:][ok],axis=(1,2)))
print('adjusted loss excess vs TC4',clean[win].mean()-clean[1].mean(),np.log(1.02))
