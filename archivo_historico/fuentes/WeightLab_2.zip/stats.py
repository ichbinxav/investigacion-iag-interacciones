import os,json,numpy as np,glob
for sample in ['hold','alice']:
 ref=json.load(open(sample+'_pnf.json'))
 for f in sorted(glob.glob(sample+'_*.json')):
  d=json.load(open(f));m=d['mode'];size=json.load(open('sizes.json'))[m+'.bin'] if m!='fp' else 140853248
  delta=np.array(d['loss'])-ref['loss'];rng=np.random.default_rng(42)
  ci=np.percentile(np.exp(rng.choice(delta,(10000,len(delta))).mean(1))-1,[2.5,97.5])*100
  print(sample,m,size,round(size/8803328,4),round(d['ppl'],3),round(100*d['accuracy'],3),round((d['ppl']/ref['ppl']-1)*100,2),ci)
