import os,json,numpy as np
a=np.load('study13/test.npz');b=np.load('study13/protected.npz')
assert np.array_equal(a['y'],b['y'])
loss={str(k):l for z in [a,b] for k,l in zip(z['names'],z['loss'])}
assert np.allclose(loss['base'],np.load('scores.npz')['loss'][6,2:].ravel(),atol=.0002)
for k in loss:
 l=loss[k];print(k,round(np.exp(l.mean()),3), 'windows',np.round(np.exp(l.reshape(4,24).mean(1)),1))
for k in ['multi','protected_multi','protected_learn1','protected_learn4','protected_learn16','protected_base']:
 extra=0 if k=='protected_base' else os.stat('study13/multi.npz').st_size
 if k.startswith('protected'):extra+=144*152064*2+os.stat('study13/keep.npy').st_size
 if 'learn' in k:extra+=int(k.split('learn')[1])*3584*2
 print(k,'bits',8*(2322762752+extra)/7615616512)
