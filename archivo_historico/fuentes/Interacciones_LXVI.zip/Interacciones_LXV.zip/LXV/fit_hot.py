from retrieval import parts,features,pq
from select62 import model
from controller import save
import numpy as np,os
X=[];Y=[]
for i,s in enumerate(pq.read_table('/mnt/data/hp4.parquet').slice(0,3200).to_pylist()):
 q,t,d=parts(s);X.append(features(q,t,d)[0]);Y.append(np.isin(t,s['supporting_facts']['title']))
 if i%500==0:print(i,flush=True)
M=model(X,Y,.08)
os.makedirs('fit',exist_ok=True);os.chdir('fit');save(M)
