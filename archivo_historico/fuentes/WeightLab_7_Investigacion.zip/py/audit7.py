import os,json,hashlib,zipfile,sys
from pathlib import Path
import numpy as np
def checksha(file):
 with open(file,'rb') as p:return hashlib.file_digest(p,'sha256').hexdigest()
for p in Path('.').glob('*_fresh7.json'):
 r=json.load(p.open());assert 128*len(r['loss'])==r['count']
 assert abs(np.exp(np.mean(r['loss']))-r['ppl'])<1e-8
 if 'ext_hits' in r:assert np.mean(r['ext_hits'])==r['ext_acc'] and len(r['ext_hits'])==512
for k in ('wl7','ref','fit','bf16'):
 r=json.load(open('../big/'+k+'_score.json'));x,y=np.array(r['samples']).T
 assert len(x)==24 and abs(np.exp(x.mean())-r['ppl'])<1.e-8 and abs(y.mean()-r['acc'])<1.e-12
 if k!='bf16':
    d=json.load(open('../big/'+k+'_size.json'))
    assert d['bytes']*8/d['params']==d['bpw'] and d['bpw']<=(4 if k=='ref' else 2.5)
r=json.load(open('portable7.json'))
for tag in r:
 d=r[tag];s=json.load(open(tag+'_fresh7.json'))
 assert d['sha256_weights']==s['sha256'] and d['bytes']>s['bytes']
 assert d['bpw']==d['bytes']*8/s['params']
a=np.load('fresh7.npy')
for name in ['cal','dev','test','extra','new','hold','repeat']:
 b=np.load(name+'.npy')
 assert not any(row.tobytes() in b.tobytes() for row in a)
p=np.load('mass_pkg25_joint.npz');d=json.load(open('head_pkg25_joint.json'))
i=np.arange(50);j=np.array(d['choices'])
assert abs((np.log(p['Z'][i,j].sum(0))-p['H'][i,j].sum(0)).mean()-d['upper'])<1e-12
assert sum(q['removed'] for q in json.load(open('certificate.json')))==350
assert json.load(open('speed7_check.json'))['direct']['top1_agreement']==16
assert [j['tokens'] for j in json.load(open('roll_direct.json'))['results']]==[j['tokens'] for j in json.load(open('roll_dense.json'))['results']]
print('OK. Counts, losses, bpw, link between weights and runs, output menu, splits, direct decoder.')
