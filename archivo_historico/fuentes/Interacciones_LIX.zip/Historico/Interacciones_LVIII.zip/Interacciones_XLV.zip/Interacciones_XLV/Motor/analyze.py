import pandas as pd,numpy as np
x=pd.read_csv('timings.csv')
assert not x.errors.any() and x.blocks.eq(6413).all() and not x[x['mode']=='balanced'].diff32.any()
x=x[x.rep>0]
assert x.groupby(['mode','threads']).size().eq(15).all()
def med(s):
 q=s.iloc[0];rng=np.random.default_rng(430)
 lo,hi=np.quantile(np.median(rng.choice(s.wall,(10000,len(s))),axis=1),[.025,.975])
 return pd.Series(dict(calls=q.calls,bits=q.bits,participations=q.volume,signed=q.signed,weighted=q.weighted,wall=s.wall.median(),cpu=s.cpu.median(),lo=lo,hi=hi,p05=s.wall.quantile(.05),p95=s.wall.quantile(.95),rss=s.peak_kib.max()))
d=x.groupby(['threads','mode']).apply(med,include_groups=False)
print(d.to_string());d.to_csv('summary.csv')
orig=pd.read_csv('original.log',sep=' ',header=None,names='mode wall cpu calls bits errors memory'.split())
print(orig.groupby('mode').median().to_string())
print('speedup balanced',orig[orig['mode']=='residual'].wall.median()/d.loc[1,'balanced'].wall)
print('threshold microseconds for turbo against moment',1e6*(d.loc[1,'turbo'].wall-d.loc[1,'moment6'].wall)/(18136-16243))
print('threshold microseconds for deep against turbo',1e6*(d.loc[1,'deep'].wall-d.loc[1,'turbo'].wall)/(16243-16229))
a=pd.read_csv('by_source.csv').pivot(index='source',columns='mode',values='calls')
print(a.to_string())
