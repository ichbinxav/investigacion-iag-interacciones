import numpy as np,json
rng=np.random.default_rng(20261220);idx=rng.integers(16,size=(20000,16))
m=np.load('freq.npy')[np.load('new.npy')[:,1:].ravel()]<=5
rows={}
for t in ['fp','safe','a3','b3','v4c','b25','repair']:
 a=np.load(t+'_data.npy');d=a[:,0]-np.load('safe_data.npy')[:,0]
 ci=np.percentile(np.expm1(d.reshape(16,-1).mean(1)[idx].mean(1))*100,[2.5,97.5])
 x=np.load(t+'_ext.npy');y=np.load('safe_ext.npy')
 z=np.bincount(np.arange(16).repeat(128),weights=d*m)
 rows[t]=[100*np.expm1(d.mean()),*ci,100*np.expm1(d[m].mean()),100*np.expm1(d[~m].mean()),np.exp(x[:,0].mean()),x[:,1].sum(),100*np.expm1((x-y)[:,0].mean()),float(d[m].sum()/2048)]
 print(t,np.round(rows[t],4))
json.dump(rows,open('stats5.json','w'))
