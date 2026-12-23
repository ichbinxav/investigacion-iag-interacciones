import os,json,numpy as np
z=json.load(open('results17.json'));r=z['results']
a=np.load('reference15.npz')
q=np.load('scores16.npz')
assert np.array_equal(a['ids'][-6:],q['ids'][-6:])
ref=a['loss'][0].mean()
wl16=q['loss'][q['choice'][-1],-1,48:].mean()
print('PPL GPTQ',np.exp(ref),'limit',np.exp(ref)*1.02,'WL16',np.exp(wl16))
print('Selected on dev',z['chosen'],'bytes of full neural variant',z['bytes'],'bpw',8*z['bytes']/7615616512)
for k,v in r.items():
 l=np.array(v['window'])
 assert np.isclose(np.exp(l.mean()),v['test'])
 print(k,'dev %.2f test %.2f change GPTQ %+.2f%% WL16 %+.2f%%'%(v['dev'],v['test'],100*np.expm1(l.mean()-ref),100*np.expm1(l.mean()-wl16)))
print('gate mean',np.load('weights_neural.npy')[264:].mean(0))
