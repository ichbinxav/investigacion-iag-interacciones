import os,json,numpy as np
from pathlib import Path
assert Path('run.log').read_text().split()[-1]=='960'
for name in ['16','32','64','128','256']:
 for tail in ('greedy','swap0.5','log'):
  assert Path(name+'_'+tail+'.bin').stat().st_size==2704+1024*(5+56+18*32+10*48)
x=json.load(open('audit.json'));assert all(v[-1]<=2.5 for v in x.values())
for k in ('negative','joint'):
 y=json.load(open('p/'+k+'_bridge.json'))
 assert abs(y['hold_ppl'][0]-json.load(open('p/compare.json'))[k]['ppl'])<.01
 assert y['bpw']<=2.5
assert len(Path('remote_test.log').read_text().strip().splitlines())==21
print('OK')
