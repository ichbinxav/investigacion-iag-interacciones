from estudio import *
import pandas as pd
def retrain():
 table=pd.read_csv('prueba.csv')
 data={}
 for name,A,L,raw,ts in datasets():
  for t in ts:
   y=(raw>=t).astype('i1');a=len(y)//5;b=2*a;n=len(y)-b
   tag=table.query('data==@name and threshold==@t and fee==64').chosen.item()
   for k,s in scores(A,L,y,a,b):
    if k==tag:
     test=y[b:][np.argsort(-s[a:],kind='stable')];break
   assert k==tag
   v=y[a:b][np.argsort(-s[:a],kind='stable')]
   data[name+str(t)]=np.stack([y[b:],test])
   data['v'+name+str(t)]=v
   np.savez_compressed('ordenes.npz',**data)
   print(name,t,tag,flush=True)
if __name__=='__main__':retrain()

