"""Audit headers, data ranges, token identities, and compact selection records."""
from pathlib import Path
import numpy as np,sys,json,hashlib
from source16 import info,spans,emb
from analyze11 import sizes
dig=lambda p: hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def check_source(log):
 sizes_by_file=[]
 for i in range(1,5):
  head=open('b'+str(i),'rb').read()
  n=8+int.from_bytes(head[:8],'little')
  p=n
  for a,b,v in sorted([(a,b,shape) for j,a,b,shape in info.values() if j==i]):
   assert a==p and b-a==int(np.prod(v))*2
   p=b
  sizes_by_file.append(p)
 print('Headers',len(info),'bytes',sizes_by_file,sum(sizes_by_file),'parameters',sum((v[2]-v[1])//2 for v in info.values()))
 lines=[i.split() for i in open(log)]
 t=[emb(j,k) for k in (False,True) for j in range(19)]+[p for i in range(28) for p in spans(i)]
 assert len(set(q[-1] for q in t))==len(t)
 exp={s[3]:s[:3] for s in t}
 checked={}
 for row in lines:
  if len(row)!=5:continue
  name=Path(row[0]).name
  assert tuple(map(int,row[1:4]))==exp[name]
  assert name not in checked or row[-1]==checked[name]
  assert len(bytes.fromhex(row[-1]))==32
  checked[name]=row[-1]
 assert set(checked)==set(exp)
 assert sum(b-a for i,a,b in exp.values())==7615616512*2
 old={t[0]:t[-1] for l in open('download.log') if len(t:=l.split())==5}
 assert all(checked[n]==v for n,v in old.items())
 print('Fetched and verified',len(checked),'including',len(old),'identical prior SHA-256 values.')
def check_ids():
 arrays=[np.load(f+'.npy') for f in ('cal7','test7','extra')]
 assert [z.shape for z in arrays]==[(6,129),(24,129),(16,129)]
 for z in arrays:assert z.max()<152064 and z.min()>=0
 def grams(z,n):
  return {r[i:i+n].astype('<i4').tobytes() for r in z for i in range(130-n)}
 for i,j in [(0,1),(0,2),(1,2)]:
  for n in range(1,25):
   if not grams(arrays[i],n)&grams(arrays[j],n):break
  assert n<=24 and not grams(arrays[i],n)&grams(arrays[j],n)
  print('Splits',i,j,'maximum overlapping n-gram',n-1)
 assert dig('GPTQ.npz')=='2adcf18386fd2305fd037de466f80359283c01c2f198f3f7499c122e0d8443cb'
 assert dig('test7.npy')=='d266685b70eebcebf1fb7b9ee5e2aff551d9759b8c6bef6b8963d80c52995376'
 assert dig('extra.npy')=='a2476acf3940c8900077a4aefe962105e334bf29b7543cc1f320828fda4df0f6'
 for line in open('protocol.sha256'):
  h,f=line.split();assert dig(f)==h
 print('Protocol hash, calibration, evaluation and prior arrays OK')
def audit_grid():
 t=json.load(open('index.json'));cost=sizes()
 # Recreate the schedule from stripe lengths without accessing a single weight.
 budget=np.arange(25,41,dtype=np.int64)*7615616512//80
 low=sum(v[0] for v in t['common'].values())+sum(t0['low'] for t0 in t['projections'].values())
 paid=np.full(16,low,dtype=np.int64)
 for l in [*range(24),27,24,25,26]:
  for proj in ['self_attn.'+p+'_proj' for p in 'kvoq']+['mlp.'+p+'_proj' for p in ['down','gate','up']]:
   data=t['projections'][f'model.layers.{l}.'+proj]
   cap=budget if l>=24 else budget-budget[0]+low
   for col,price in enumerate(data['delta']):
    prev=True
    for i in range(15,-1,-1):
     pick=bool(price and prev and paid[i]+price<=cap[i])
     assert pick==(data['which'][i][col]=='1')
     if pick:paid[i]+=price
     prev=pick
 assert np.array_equal(cost,paid)
 print('Independent replay of all 16 selections OK. Maximum gap in bpw',np.max((budget-cost)*8/7615616512))
if __name__=='__main__':
 check_ids()
 if '--initial' not in sys.argv:
  check_source('fetch.log')
  audit_grid()
