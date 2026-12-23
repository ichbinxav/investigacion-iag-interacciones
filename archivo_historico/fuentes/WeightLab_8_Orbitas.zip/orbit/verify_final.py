from pathlib import Path
import math,json,csv,hashlib
import numpy as np
p=Path('.')
read=lambda f:json.loads(Path(f).read_text())
for corpus in ['ud','transfer']:
 for n,ctrl,base in [(70,'safe','pkg25'),(1000,'ref','mix')]:
    records=[read(f'{n}_{s}_{corpus}.json') for s in ('straight',base,ctrl)]
    assert len(set(tuple(x['num']) for x in records))==1
    for v in records:
        assert v['tokens']==(4096 if n==70 else 1024)
        assert abs(np.exp(sum(v['nll'])/v['tokens'])/v['ppl']-1)<1e-8
        assert abs(sum(v['hits'])/v['tokens']-v['acc'])<1e-8
        assert read(f"{n}_{v['tag']}_new8.json")['sha256']==v['sha256']
    assert records[2]['ppl']<records[0]['ppl']<records[1]['ppl']
for n in [70,1000]:
 for s in ['new8',f'last{n}']:
    v=read(f'{n}_straight_{s}.json');assert v['count']==128*len(v['loss'])
    assert abs(np.exp(np.mean(v['loss']))-v['ppl'])<1e-8
    assert v['bpw']<=2.5
    assert v['sha256']==read(f'{n}_straight_size.json')['sha256']
assert len(read('1000_fp_new8.json')['ranges'])==19
for k,h in read('rows1.json').items():assert read('1000_fp_new8.json')['ranges'][k]==h
for s in ('first_plain2.5','first_pooled2.5','first_plain4'):
 assert read('larger/'+s+'.json')['sha256']==read('larger/hold/'+s+'.json')['sha256']
allids=set()
for k in ('cal','dev','fresh7','new8','last70'):
 t=np.load(k+'.npy');r={tuple(v) for v in t};assert len(r)==len(t) and not (r & allids);allids.update(r)
assert np.all(np.load('last1000.npy')==np.load('last70.npy')[::4])
print('All comparisons, repeated model hashes, token counts, distinct sequences and source range checks passed.')
