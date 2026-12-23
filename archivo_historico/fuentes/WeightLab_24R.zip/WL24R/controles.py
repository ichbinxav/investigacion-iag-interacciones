from run import data
from codec import encode,decode
import numpy as np
from scipy.special import log_softmax
import json
W,A,T=data()
sd=A.std(0)
sc=np.exp2(np.clip(np.rint(np.log2(np.clip(np.sqrt(sd/np.median(sd)),.25,4))*16),-32,31)/16)
ref=T@W.T;lp=log_softmax(ref,axis=1);p=np.exp(lp);top=ref.argmax(1)
for b in (2,3,4):
 pred=[]
 for w in np.split(W,80):
  _,o=encode(w*sc,b);z=decode(o,b).reshape(w.shape)/sc
  pred.append(T@z.T+((w-z)@A.mean(0)).astype('<f2'))
 y=np.hstack(pred);mse=np.mean((y-ref)**2)
 assert abs(mse-json.load(open('results.json'))['0_fixed'+str(b)][2])<2e-6
 print(b,mse,np.sum(p*(lp-log_softmax(y,axis=1)))/len(p),sum(top==y.argmax(1)),flush=True)
