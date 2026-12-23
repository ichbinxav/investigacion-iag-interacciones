"""Audit decision and price decomposition, independently of LII/verificar.py."""
import sys,hashlib,zipfile,os,csv
from pathlib import Path
import pandas as pd,numpy as np
root=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/LII')
a=pd.read_csv(root/'core/recycled.csv.gz').query('tol==.05 and method=="recycle"')
b=pd.read_csv(root/'core/peak.csv.gz').query("dataset!='spike'")
c=pd.read_csv(root/'core/contrast.csv.gz')
s=pd.read_csv(root/'core/simple.csv.gz').query('factor==4')
m=a.merge(b,on=['dataset','i'],validate='one_to_one').merge(c[['dataset','i','no_reuse']],on=['dataset','i'],validate='one_to_one')
assert len(m)==len(a)==len(b)==len(c)==len(s) and (m.signed==m.cost).all()
assert (m.rmse_x<=m.upper).all() and (m.upper<=.05).all() and not m.after_miss.any() and not m.after_spurious.any()
v=m.signed.sum();n=1024*len(m);p=m.extra.sum()
print('images, reference, signed, diff, peak extras',len(m),n,v,n-v,p)
print('saving, vs discard, vs 4x, joint',1-v/n,1-v/m.no_reuse.sum(),1-v/s.cost.sum(),1-(v+p)/n)
print('break even no overhead',n/v,(n-p)/v)
print('per-case excess > total',sum(m.total>1024))
print('missing, spurious',m.missed.sum(),m.spurious.sum())
assert np.allclose(m.rmse_x,m.rmse_y)
f=pd.read_csv(root/'localizar/code/confirmation.csv')
print('support',f.groupby('fault')[['accepted','wrong']].sum())
print('per attempt bound',sum(__import__('math').comb(9,j)*6**j for j in range(5))/7**9)
print('upper conditional rate one sided under iid',1-.05**(1/f.accepted.sum()))
