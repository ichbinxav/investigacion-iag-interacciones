"""Offline cross-checks. Doesn't claim independent external validation."""
import pandas as pd
import numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
def read(s):return pd.read_csv(s)
x=read('core/recycled.csv.gz').query('tol==.05 and method=="recycle"')
assert len(x)==45032 and not x.duplicated(['dataset','i']).any()
assert (x.rmse<=x.upper).all() and (x.upper<=.05).all()
assert x.cost.sum()==21146432 and (x.cost<1024).sum()==43635
p=read('core/peak.csv.gz')
assert p.after_miss.sum()==p.after_spurious.sum()==0
z=p[p.dataset!='spike'].merge(x,on=['dataset','i'],validate='one_to_one')
assert len(z)==45032 and (z.cost==z.signed).all() and np.allclose(z.rmse_x,z.rmse_y)
assert (z.extra.sum(),z.missed.sum(),z.spurious.sum())==(17377018,284,461)
assert p[p.dataset=='spike'].extra.sum()==1024
assert (z.total>1024).sum()==14319
s=read('core/simple.csv.gz');assert list(s.groupby('factor').bad.sum())==[61,1,0]
a=read('core/contrast.csv.gz')
assert not (a.no_reuse_error>.05).any()
b=read('glasgow/summary.csv').query("split=='main'")
assert b[(b.design=='low2')&(b.method=='band')].net_s.item()==37760
b=b[b.design.str.match(r'^LI(0[1-9]|1[0-2])$')].groupby('method')[['stops','failures']].sum()
assert list(b.loc['LI'])==[429,227] and list(b.loc['band'])==[130,56] and list(b.loc['band32'])==[80,32]
c=read('externo/reconstruction.csv').query("method=='audit'")
assert [len(c),c.cost.sum(),c.bad_band.sum(),c.bad_cube.sum()]==[29,729,12,0]
f=read('datos/front.csv').query('pilot==.75 and block==128')
assert len(f)==5 and (f['rounds']==5).all() and f.diff_usd.mean()==235.5
assert read('otra/summary.csv').different.sum()==0
w=read('localizar/code/confirmation.csv')
assert len(w)==2500 and w.accepted.sum()==1238 and w.wrong.sum()==0
o=read('localizar/code/summary.csv').query("k==15 and method=='LII' and mode!='spike_val'")
assert o.correct_accept.sum()==372 and o.wrong_accept.sum()==0
print("OK · 45.032 imágenes, alarma de pico, comparadores, Glasgow, CAVE, compras, mayorías y mapas")
