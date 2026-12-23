import pandas as pd,numpy as np
from bench import tariffs
from pathlib import Path
src=Path('xxxi')
# Every allowed strategy starts with a count query to the whole block.
allowed=[1,2,3,5,6,7,8,9,10,14,*range(15,25),27,*range(28,40)]
# bins conditional on current count (observed by the first real measurement)
def context(c):
 t=min(c,128-c);return min(8,t) if t<=8 else min(12,9+(t-9)//16)
def gate(A,C,alpha=.95,contextual=True):
 g=np.zeros(A.shape[1]);h=np.zeros((13,A.shape[1]));mass=np.zeros(13);rows=[];selected=[]
 for a,c in zip(A,C):
  k=context(c) if contextual else 0
  # prior ties to plan 18 when no previous observations.
  score=(h[k]+.5*g)/(mass[k]+.5) 
  j=min(range(len(allowed)),key=lambda i:(score[i],allowed[i]!=18,i))
  rows.append(a[j]);selected.append(allowed[j])
  g=alpha*g+(1-alpha)*a if alpha<1 else (g+a)
  if alpha<1:h*=alpha;mass*=alpha
  h[k]+=a;mass[k]+=1
 return np.array(rows),selected
def main():
 a=pd.concat([pd.read_csv(src/(x+'.csv')) for x in ('bench','extra','bayes','dynamic')],ignore_index=True)
 a=a.sort_values(['base','b','method']);out=[]
 for k,t in enumerate(tariffs):
  a['cost']=sum(a[x]*y for x,y in zip(['or','count','weighted','bits','volume'],t))
  for base,f in a.groupby('base'):
   g=f[f.method.isin(allowed)];A=g.cost.to_numpy().reshape(-1,len(allowed));C=g.pos.values[::len(allowed)]
   for typ,alp,cx in [('accum',1,True),('discount',.95,True),('window',.8,True),('global',.95,False)]:
    v,j=gate(A,C,alp,cx);ix=np.arange(len(j))*len(allowed)+np.searchsorted(allowed,j)
    p=g.iloc[ix].copy();p['type']=typ;p['tariff']=k;out.append(p)
 o=pd.concat(out);o.to_csv('gate.csv',index=False)
 print(o.groupby(['tariff','type'])[['calls','cost']].sum())
if __name__=='__main__':main()
