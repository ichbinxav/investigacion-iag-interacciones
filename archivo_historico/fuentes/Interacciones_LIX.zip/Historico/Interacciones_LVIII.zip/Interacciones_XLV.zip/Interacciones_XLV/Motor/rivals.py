import pandas as pd
a=pd.read_csv('rivals.csv')
a['source']=[open('names.txt').readlines()[i].split()[0] for i in a.source]
g=a.drop(columns='block').groupby('source').sum()
g.loc['total']=g.sum()
f=g.iloc[:,2:]
print(pd.DataFrame(dict(T=g.Turbo,D=g.Deep,best=f.min(axis=1),mode=f.idxmin(axis=1),pct=(100*(1-g.Turbo/f.min(axis=1))).round(3))))
