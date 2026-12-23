from run25 import data
from codec import encode,decode
import numpy as np
from scipy.special import log_softmax
import json
W,A,T=data();sd=A.std(0)
sc=np.exp2(np.clip(np.rint(np.log2(np.clip(np.sqrt(sd/np.median(sd)),.25,4))*16),-32,31)/16)
ref=T@W.T;lp=log_softmax(ref,axis=1);p=np.exp(lp);top=ref.argmax(1)
controls={}
for b in (2,3,4):
 pred=[]
 for w in np.split(W,16):
  _,o=encode(w*sc,b);z=decode(o,b).reshape(w.shape)/sc
  pred.append(T@z.T+((w-z)@A.mean(0)).astype('<f2'))
 y=np.hstack(pred)
 controls[str(b)]=dict(mse=float(np.mean((y-ref)**2)),kl=float(np.sum(p*(lp-log_softmax(y,axis=1)))/len(p)),top=int(sum(top==y.argmax(1))),bpw=b+2/16+(2704+2048)*8/W.size)
 print(b,controls[str(b)],flush=True)
json.dump(controls,open('controls.json','w'),indent=2)
