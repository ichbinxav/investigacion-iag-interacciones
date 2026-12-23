import pandas as pd,numpy as np
from pathlib import Path
a=pd.read_csv('audit.csv')
assert len(a)==6413*4
for k,f in a.groupby('variant'):assert len(f)==6413 and f.positives.sum()==23654
assert a[a.variant=='actual'].binary.sum()==59975
assert a[a.variant=='shuffle_y'].binary.sum()==97035
u=pd.read_csv('uniform.csv');assert len(u)==3 and (u.binary>154658).all()
r=pd.read_csv('residual.csv');assert len(r)==6413 and r.calls.sum()==17530 and r.residual.sum()==17870
s=pd.read_csv('stress.csv');assert s.scenarios.sum()==19320 and s.errors.sum()==0 and s.common_loss.sum()==93
g=pd.read_csv('gate.csv');assert g[(g.tariff==0)&(g.type=='discount')].calls.sum()==16333
h=pd.read_csv('hybrid.csv');assert len(h)==6413*3
p=pd.read_csv('holdout32.csv');assert len(p)==512 and p.pos.sum()==8159 and p.residual_verified.sum()==2428
print('PASS')
