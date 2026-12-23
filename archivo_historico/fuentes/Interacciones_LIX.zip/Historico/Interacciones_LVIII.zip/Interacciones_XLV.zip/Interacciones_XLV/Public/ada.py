import json
s=[x for x in json.load(open('notebooks/demo_inferece.ipynb'))['cells'] if x['cell_type']=='code']
for cell in s[2:6]:
 code=''.join(cell['source']).replace('ada_hsi.train import','ada_hsi.run45 import').replace('map_location=DEVICE','map_location=DEVICE, weights_only=True')
 exec(code)
print('published demo RMSE',np.mean((fake_rgb_est-fake_rgb)**2)**.5)
# Explicitly use the same effective labels as spc_estimation
lab=(torch.tensor(superpixels).float()/superpixels.max()*399).long().numpy().ravel()
_,idx=np.unique(lab,return_inverse=True)
def means(y):
 return np.stack([np.bincount(idx,weights=v)/np.bincount(idx) for v in y.T],axis=1)
x=grayscale.reshape(-1,1).astype(float);u=means(x)
for name,Y in [('demo',fake_rgb),('all',infrared)]:
 y=Y.reshape(len(x),-1).astype(float)
 v=means(y);base=v[idx]
 if name=='demo': assert np.max(abs(base-fake_rgb_est.reshape(len(x),-1)))<1e-5
 beta=np.linalg.lstsq(np.c_[u,np.ones(len(u))],v,rcond=None)[0][:1]
 new=base+(x-u[idx])@beta
 assert abs(means(new)-v).max()<1e-6
 a,b=[np.mean((z-y)**2)**.5 for z in (base,new)]
 print(name,len(u),a,b,1-b/a,20*np.log10(a/b),np.sum(np.mean((new-y)**2,axis=0)<np.mean((base-y)**2,axis=0)))
# Additional side information baseline: ratio modulation. No extra measurements.
mult=base*x/np.maximum(u[idx],1e-10)
print('ratio modulation all',np.mean((mult-y)**2)**.5)
print('mean residual',abs(means(new)-v).max())
np.savez_compressed('../summary.npz',labels=idx,rmse=np.sqrt(np.mean((base-y)**2,axis=0)),ours=np.sqrt(np.mean((new-y)**2,axis=0)))
