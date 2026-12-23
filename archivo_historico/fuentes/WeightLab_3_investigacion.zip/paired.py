import json,numpy as np
def compare(n,m,r,ds):
 def read(mode):return np.concatenate([json.load(open(f'{n}_{mode}_{s}.json'))['loss'] for s in ds])
 a,b=read(m),read(r);d=a-b
 ci=np.percentile(np.expm1(np.random.default_rng(42).choice(d,(10000,len(d))).mean(1))*100,[2.5,97.5])
 print(n,m,r,ds,len(a)*128,'PPL', np.exp(a.mean()), np.exp(b.mean()),'delta %',np.expm1(d.mean())*100,'95%',ci)
compare(70,'opt','optindex',['test'])
compare(160,'tail','tailindex',['test'])
for sam in [['test'],['extra'],['test','extra']]:compare(160,'relaxed','g4',sam)
for n,m in [(70,'opt'),(160,'tail')]:
 compare(n,m+'_bias',m+'_original',['extra'])
 compare(n,m+'_bias','g4_original',['extra'])
