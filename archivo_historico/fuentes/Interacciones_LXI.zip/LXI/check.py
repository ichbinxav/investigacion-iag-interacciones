import pandas as pd,numpy as np
x=pd.read_csv('pairs.csv');a=pd.read_csv('audit.csv')
assert len(a)==1205 and a.p995.sum()==1200 and a.p995_t.sum()==774661
assert (a.p995.to_numpy()==x[x.method=='p995'].evidence.to_numpy()).all()
c=pd.read_csv('controller.csv');assert len(c)==1205 and c.matches.all()
e=pd.read_csv('extended.csv');assert len(e)==600 and not e.wrong.sum() and not e.abstain.sum()
r=np.load('wl12/result.npz');assert r['loss'].shape==(4,144) and np.isfinite(r['loss']).all()
print('PPL',np.exp(r['loss'].mean(1)),'top1',(r['target']==r['pred']).sum(1))
print('OK')
