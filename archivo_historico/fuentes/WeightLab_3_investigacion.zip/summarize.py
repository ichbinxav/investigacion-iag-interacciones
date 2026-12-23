import os,json,numpy as np,glob,hashlib
def load(a):return json.load(open(a))
rows=[]
for name in sorted(glob.glob('*_test.json')):
 r=load(name)
 ref=load(str(r['model'])+'_g4_test.json')
 d=np.subtract(r['loss'],ref['loss'])
 lo,hi=np.percentile(np.expm1(np.random.default_rng(42).choice(d,(10000,len(d))).mean(1))*100,[2.5,97.5])
 rel=np.expm1(d.mean())*100
 assert np.isclose(np.exp(np.mean(r['loss'])),r['ppl']) and len(d)*128==r['count']
 fn=name.replace('_test.json','.bin')
 if os.path.exists(fn):assert os.stat(fn).st_size==r['bytes']
 rows.append([r['model'],r['mode'],r['bytes'],r['bpw'],r['ppl'],r['accuracy']*100,rel,lo,hi])
print('modelo  modo    bytes   bits/peso    PPL    acierto%   vs_GPTQ%   IC95')
for r in rows: print('%d %-11s %9d %.6f %8.3f %6.2f %+7.2f [%+.2f,%+.2f]'%tuple(r))
