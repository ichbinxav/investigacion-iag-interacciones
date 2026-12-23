import pandas as pd,numpy as np
from pathlib import Path
from bench import tariffs
a=pd.concat([pd.read_csv(x+'.csv') for x in ('bench','extra','bayes','dynamic')],ignore_index=True)
assert len(a)==6413*40
assert a.groupby(['base','b']).size().eq(40).all()
s=pd.read_csv('selected.csv')
assert len(s)==6413*9
for k,t in enumerate(tariffs):
 for scope in ['all','count','binary']:
  q=s[(s.tariff==k)&(s.scope==scope)]
  assert len(q)==6413 and q.pos.sum()==23654
  assert np.allclose(q.cost,sum(q[x]*y for x,y in zip(['or','count','weighted','bits','volume'],t)))
r=pd.read_csv('robust.csv');q=s[(s.tariff==0)&(s.scope=='all')]
j=q.merge(r,on=['base','b'])
assert len(j)==6413 and (j.calls==j.clean).all()
assert r.clean.sum()==17644 and r.signed.sum()==24057
assert r.countverify.sum()==8082 and r.signedverify.sum()==6413
assert r.noisy_trials.sum()==64130 and r.noisy_calls.sum()==746541
assert r[['noisy_fn','noisy_fp','noisy_fail']].sum().eq(0).all()
assert r.commonlost.sum()==1673
h=pd.read_csv('holdout.csv')
assert len(h)==2425 and h.weighted.sum()==9350 and h.verified.sum()==11775
from csv import reader
cy=[]
for row in reader(open('cycle11.csv')):
 if row[0]=='cycle':cy.append(tuple(map(int,row[1:4])))
 else:assert row[3]==row[4]
assert set(cy)=={(68,11,k)for k in range(2,7)}
print('PASS: tables, costs, selection, certificates, noise, holdout and periodicity.')
