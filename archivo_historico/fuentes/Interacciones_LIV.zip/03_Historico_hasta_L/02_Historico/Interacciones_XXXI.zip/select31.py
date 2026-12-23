import pandas as pd,numpy as np
from bench import tariffs
def main():
 a=pd.concat([pd.read_csv(x+'.csv') for x in ('bench','extra','bayes','dynamic')],ignore_index=True)
 a=a.sort_values(['base','b','method']).reset_index(drop=True)
 assert len(a)==6413*40
 assert a.groupby(['base','b']).size().eq(40).all()
 records=[]
 for k,t in enumerate(tariffs):
  a['cost']=sum(a[x]*y for x,y in zip(['or','count','weighted','bits','volume'],t))
  for scope,allowed in [('all',list(range(40))),('count',[0,1,2,3,4,27,30,31,34,35,38,39]),('binary',[0])]:
   for base,f in a.groupby('base',sort=False):
    arr=f.cost.to_numpy().reshape(-1,40)
    prev=np.cumsum(arr,axis=0)-arr
    ix=np.asarray(allowed)[np.argmin(prev[:,allowed],axis=1)]
    z=f.iloc[np.arange(len(ix))*40+ix].copy()
    z['tariff']=k;z['scope']=scope;z['oracle']=arr[:,allowed].min(axis=1)
    records.append(z)
 out=pd.concat(records);out.to_csv('selected.csv',index=False)
 print(out.groupby(['tariff','scope'])[['calls','bits','volume','cost','oracle']].sum().round(2).to_string())
 print('FIXED',a.groupby('method').calls.sum().sort_values().head(10))
if __name__=='__main__':main()
