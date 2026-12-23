import pandas as pd,numpy as np
x=pd.read_csv('routes.csv');assert len(x)==3205
stats=[];cost=[]
for domain,d in [('both',x),('wiki',x[x.domain==0]),('hotpot',x[x.domain==1])]:
 print(domain,'origin accuracy',((d.p_hot>=.5)==d.domain).mean())
 for name,j in [('wiki',0),('hot',1),('source',d.domain),('auto',(d.p_hot>=.5).astype(int)),('guard',np.where(d.p_hot>=.9,1,np.where(d.p_hot<=.1,0,2)))]:
  t=np.where(j==2,d.full,np.where(j==1,d.hot,d.wiki))
  h=np.where(j==2,1,np.where(j==1,d.hot_ok,d.wiki_ok))
  cpu=np.where(j==2,0,np.where(j==1,d.cpu_hot,d.cpu_wiki))+(d.cpu_route if name in ['auto','guard'] else 0)
  stats.append([domain,name,len(d),int(h.sum()),int(t.sum()),int(d.full.sum()),1-t.sum()/d.full.sum(),cpu.sum()])
  for cache in [0,.5,.8]:
   ref=d.full*2e-6*(1-.9*cache);small=t*2e-6+cpu/3600
   # early decision via known quote, exact sizes, sunk selector
   gate=np.minimum(t*2e-6,ref)+cpu/3600
   cost.append([domain,name,cache,ref.sum(),small.sum(),gate.sum(),1-small.sum()/ref.sum(),1-gate.sum()/ref.sum(),np.where(t*2e-6<ref,h,1).sum()])
s=pd.DataFrame(stats,columns='domain policy n hit tokens full saving cpu'.split());s.to_csv('summary.csv',index=False);print(s.to_string(index=False))
c=pd.DataFrame(cost,columns='domain policy cache base reduced gate saving gate_saving gate_hit'.split());c.to_csv('costs.csv',index=False);print(c[c.domain=='both'].to_string(index=False))
