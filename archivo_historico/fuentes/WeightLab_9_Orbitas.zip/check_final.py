import numpy as np, json, hashlib, csv
from statistics9 import *
def verify():
  assert Path('fetch9.log').read_bytes()==Path('ranges9first.log').read_bytes()
  assert len(Path('fetch9.log').read_text().splitlines())==28
  def grams(t):
    return {tuple(row[j:j+24]) for row in t for j in range(len(row)-23)}
  data={n:grams(np.load(n+'.npy')) for n in ('extra','test','test7','cal7')}
  for n in ['cal7','test','test7']:assert not data[n]&data['extra']
  for n in ['test','test7']:assert not data[n]&data['cal7']
  print('overlap between sizes',len(data['test']&data['test7']))
  for num in ['s','b']:
    assert all(x>0 for x in [load(num+'_head9')['total'],load(num+'_head9')['targets']])
    for p in list(Path('.').glob(num+'_*_wiki.json'))+list(Path('.').glob(num+'_*_ud.json'))+list(Path('.').glob(num+'_*_extra.json')):
        r=load(p.stem)
        sample=r[p.stem.split('_')[-1]]
        ar=np.array(sample['samples'])
        assert abs(np.log(sample['ppl'])-ar[:,0].mean())<1.e-6
        assert abs(sample['acc']-ar[:,1].mean())<1.e-6
        if not p.stem.startswith('s_ref'):
            assert 0<r['bpw']<=2.5
            assert np.isclose(8*r['bytes']/r['params'],r['bpw'])
  h=load('crosscheck')
  assert len(h)==5
  assert max(abs(j[-1][0]) for j in h)<.0005
  assert max(abs(j[-1][1]) for j in h)<.01
  print('Reader single sample deltas',[(j[:2],j[-1]) for j in h])
  for x in ['s','b']:
    a=load(x+'pooled')
    assert all(u['n']<=u['max'] for u in a)
    assert len(a)==(24 if x=='s' else 28)
  print('Validated all counts, samples, rates, overlaps, ranges and stored reader cross-checks.')
def export():
  r=stats()
  fields=['trial','control','n','units','bpw','bytes','ppl','reference','pct','q025','upper95','q975','accuracy','dpp','wins']
  with open('comparison.csv','w') as f:
    w=csv.writer(f);w.writerow(fields)
    for k,data in r.items():
        for label in ('vs4','vsref','vsbase','vspick','vsall','direct'):
            if label=='direct' and k in ('extra','direct_poolutf','direct_pickutf','direct_ud'):
                z=data
            elif label not in data:continue
            else:z=data[label]
            w.writerow([k,label,z['n'],z['units'],data.get('bpw',''),data.get('size',''),z['ppl'],z['reference'],z['pct'],*z['pct_q025_950_975'],z['accuracy'],z['dpp'],z['wins']])
  with open('layers.csv','w') as f:
    w=csv.writer(f);w.writerow(['model','layer','a','b','b/a','improves','old_bytes','new_bytes'])
    for num in ['s','b']:
        for rec in load(num+'pooled'):
            w.writerow([num,rec['i'],rec['old'],rec['check'],rec['check']/rec['old'],rec['check']<rec['old'],rec['original'],rec['n']])
if __name__=='__main__':export();verify()
