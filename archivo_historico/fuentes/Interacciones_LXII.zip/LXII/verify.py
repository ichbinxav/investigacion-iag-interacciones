from report import read,json
import math
d=read('test');assert len(d)==12000
r=read('sdk');assert len(r)==2000 and all(x['hit']=='1' for x in r)
sets=dict(json.loads(l) for l in open('sets.jsonl'))
for i,v in sets.items():assert set(v['top'])<=set(v['mix'])<=set(v['full'])
a={int(r['i']):int(r['tokens']) for r in d if r['method']=='mix'}
b={int(r['i']):int(r['tokens']) for r in d if r['method']=='matched'}
assert all(b[i]<=a[i] for i in a)
g=list(map(json.loads,open('gen.jsonl')));ll=list(map(json.loads,open('official.jsonl')))
for j,(i,ans,res) in enumerate(g):
 assert i==5500+j and len(res)==4 and res['mix'][1]==a[i]
 if j<len(ll):assert ll[j][:2]==[i,ans]
assert len(g)>=len(ll)>0
assert len(read('quality'))==len(g)*4+len(ll)
assert len(read('aps'))==1076*7 and len(read('frontier'))==2000*6
assert len(read('replay'))==2000
ds={}
for name in ['test','aps']:
 for m in ['full','mix']:
    rows=[r for r in read(name) if r['method']==m]
    for v in rows:
        rec=ds.setdefault(int(v['i']),{});rec[m]=int(v['tokens'])
        if m=='mix':rec['hit']=int(v['hit'])
for v in read('replay'):
 i=int(v['i']);assert i not in ds;ds[i]={'full':int(v['full']),'mix':int(v['tokens']),'hit':int(v['hit'])}
assert sorted(ds)==list(range(5500,10576))
print('Same policy',len(ds),{m:sum(r[m] for r in ds.values()) for m in ['full','mix','hit']},'over half',sum(r['mix']*2>r['full'] for r in ds.values()))
print('QA',len(g),'LL2',len(ll),'OK')
