"""Reproduce two held Qwen windows with the selected trust-region correction."""
import json,numpy as np
from qcore import Qwen
from globalfit import readcs,forward
from common import objective
s=Qwen();ids=np.load('q_split.npz')['test'][:2];c=readcs('q_trust.npz',s.L);h=forward(s,ids,c)
loss,acc=objective(s,h,ids);target=np.array(json.load(open('q_trust_result.json'))['test']['trust_selected']['loss'][:2]);err=np.max(abs(loss.mean(1)-target));print('max error in nats',err);assert err<1e-3
