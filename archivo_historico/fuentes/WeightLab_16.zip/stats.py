import numpy as np,json
r=json.load(open('results16.json'));sizes=json.load(open('bits.json'))
s=np.load('scores16.npz');old=np.load('reference15.npz')
assert np.array_equal(old['ids'][-6:],s['ids'][-6:])
assert np.isfinite(s['loss']).all()
ref=old['loss'][0].mean()
best=min([k for k in r if k not in ('bf16','constant','q4')],key=lambda k:r[k]['devKL'])
print('Selected on dev',best)
print('GPTQ',np.exp(ref),'threshold',1.02*np.exp(ref),'4-bit local threshold',1.02*r['q4']['ppl'])
for i,k in enumerate(s['names']):
 l=s['loss'][s['choice'][i],i,48:].reshape(6,24).mean(1)
 assert np.allclose(l,r[k]['windows'])
 print(k, 'bpw %.6f raw %.3f tuned %.3f change GPTQ %+.2f%% correct %d KL %.4f'%(sizes[k],r[k]['raw'],np.exp(l.mean()),100*np.expm1(l.mean()-ref),r[k]['correct'],r[k]['KL']))
print('direct comparison of first four blocks: unscaled losses per window')
for k in ('low','protected'):
 print(k,np.round(s['loss'][3,list(s['names']).index(k),48:].reshape(6,24).mean(1),4))
