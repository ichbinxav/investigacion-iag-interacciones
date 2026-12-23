from fit import *
from scipy.special import log_softmax
A=logits();par=np.load(prefix+'fit.npz')
scales=json.load(open(prefix+'scales.json'))
Y=ids[1:,1:].ravel()
out={}
for k,s in scales.items():
 m=par[k].mean(0)@A[240:288]
 lp=log_softmax(s*m)
 out[k]=dict(ppl=float(np.exp(-lp[Y].mean())),correct=int(sum(lp.argmax()==Y)))
print(out);json.dump(out,open(prefix+'controls.json','w'))
inp=np.stack([features(old(i)[1,:M]).astype('f2') for i in range(28)])
np.save(prefix+'keys.npy',inp)
size=2322762752+sum(os.stat(prefix+k).st_size for k in ['keys.npy','fit.npz','scales.json','V.npy'])
print('bytes, bpw',size,size*8/7615616512)
assert size<7615616512*2.5/8
oldset=oldids()
grams=lambda rows:{tuple(row[i:i+8]) for row in rows for i in range(18)}
print('common 8-grams',len(grams(oldset)&grams(ids[1:])))
