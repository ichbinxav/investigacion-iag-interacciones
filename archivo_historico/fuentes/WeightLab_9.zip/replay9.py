"""Reproduce the selected WeightLab9 Pythia candidate on the first two test windows.
Use setup.sh, the specified base weights, and the supplied selected corrections."""
import json,numpy as np
from pcore import Pythia,objective
from globalfit import apply,readcs
s=Pythia(1000,'mix');ids=np.load('1b_split.npz')['test'][:2];c=readcs('1b_selected.npz',s.L)
s.m.adjust=lambda x,l:apply(x,c[l]);h=s.m.hidden(ids).reshape(len(ids),ids.shape[1]-1,s.d)
loss,acc=objective(s,h,ids)
target=np.array(json.load(open('1b_result.json'))['test']['selected']['loss'][:2]);err=np.max(abs(loss.mean(1)-target))
print('max error in nats',err);assert err<1e-4
