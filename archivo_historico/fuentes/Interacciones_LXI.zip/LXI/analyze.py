import pandas as pd,numpy as np
from scipy.stats import beta
def analyze(f,ref):
 d=pd.read_csv(f+'.csv');a=d.pivot(index='i',columns='method',values='evidence')
 for k,g in d.groupby('method'):
    r=1-g.tokens.sum()/g.full.sum();s=g.evidence.sum()
    print(f,k,len(g),round(100*r,3),s,'lower95',round(beta.ppf(.05,s,len(g)-s+1),5),'wins losses',int((a[k]>a[ref]).sum()),int((a[k]<a[ref]).sum()))
    if 'unseen' in g:
        z=g[g.unseen==1];print('fresh',len(z),z.evidence.sum(),1-z.tokens.sum()/z.full.sum())
analyze('test','lx')
analyze('pairs','top3')
x=pd.read_csv('extended.csv');print(x.groupby('k')[['m','abstain','wrong','ms']].mean(),len(x),x.m.mean(),x.abstain.sum(),x.wrong.sum())
