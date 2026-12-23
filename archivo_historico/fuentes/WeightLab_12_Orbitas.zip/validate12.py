"""Audit archival evidence without a model download or compiled dependencies."""
import numpy as np,sys,json,hashlib,math
from pathlib import Path
from source16 import info,spans,emb
from choose12 import CODES,features,certify
from statistics12 import getcontrols
def load(name):return json.load(open(name+'.json'))
def digest(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def audit_data():
 for fn in ('methods.sha256','protocolo12.sha256'):
  for l in open(fn):
   h,n=l.split();assert digest(n)==h,n
 for i in range(1,5):
  h=Path('b'+str(i)).read_bytes()
  pos=8+int.from_bytes(h[:8],'little')
  for a,b,v in sorted([(a,b,s) for j,a,b,s in info.values() if j==i]):
   assert a==pos and b-a==int(np.prod(v))*2
   pos=b
 ts=[emb(j,k) for k in (False,True) for j in range(19)]+[p for i in range(28) for p in spans(i)]
 exp={p:(i,a,b) for i,a,b,p in ts}
 assert len(info)==339 and len(exp)==len(ts)==264 and sum(b-a for i,a,b in exp.values())==7615616512*2
 old={t[0]:t[-1] for l in open('download.log') if len(t:=l.split())==5}
 old2={t[1]:t[2] for l in open('fetch.log') if (t:=l.split())[0]=='verified'}
 assert old==old2
 seen=set()
 for line in open('ranges12.tsv'):
  p,i,a,b,h=line.split()
  assert exp[p]==tuple(map(int,(i,a,b))) and len(bytes.fromhex(h))==32 and h==old[p] and p not in seen
  seen.add(p)
 assert seen==set(exp)==set(old)
 print('BF16: 339 tensors, 264 disjoint spans, 15,231,233,024 payload bytes. Hash ledgers agree.')
 data=[np.load(f+'.npy') for f in ('cal7','test7','extra','hold12')]
 assert [z.shape for z in data]==[(6,129),(24,129),(16,129),(4,33)]
 def grams(x,n):
  return {r[i:i+n].astype('<i4').tobytes() for r in x for i in range(len(r)-n+1)}
 for i,z in enumerate(data):
  assert z.min()>=0 and z.max()<152064
  for j in range(i):
   n=8 if i==3 else 24
   assert not grams(z,n)&grams(data[j],n)
 for code in ('awq','gptq'):
  h=load('reference/'+code+'/summary')['inputs_sha256']
  for n in ('test7.npy','extra.npy','model.py'):
   assert digest(n)==h[n]==digest('reference/'+n)
 for fn in ('bf16','sweep_main'):
  assert np.array_equal(np.load('reference/'+fn+'.npz')['labels'].ravel(),data[1][:8,1:].ravel())
 assert digest('GPTQ.npz')==digest('reference/GPTQ.npz')
 print('Data splits and hashes of comparison inputs validated.')
def audit_models():
 data,m,floor,budget,c,ss,t,v=features()
 manifest=load('manifest12');plan=load('plans12');result=load('results12')
 common=m['common'];base=sum(u[0] for u in common.values())
 assert len(common)==71 and m['max_bytes']==3331832224
 keys=[f'model.layers.{i}.'+q+'_proj' for i in range(28) for q in ['self_attn.q','self_attn.k','self_attn.v','self_attn.o','mlp.gate','mlp.up','mlp.down']]
 ref=[]
 for k in keys:
  item=m['body'][k];h,d=info[k+'.weight'][3];a=d//512
  assert [h,d]==[item['m'],item['d']] and item['fixed']==8+d*2+4*a
  ref.extend([(k,int(k.split('.')[2]),j,h*512) for j in range(a)])
 assert ref==list(zip(data['key'],data['layer'],data['stripe'],data['n'])) and len(ref)==2212
 seen={}
 for code in CODES:
  u=plan['models'][code];mask=list(map(int,u['mask']))
  pos=0;total=base
  for k in keys:
   item=m['body'][k];n=len(item['sizes'])
   part=tuple(mask[pos:pos+n]);pos+=n
   count=item['fixed']+sum(x[b] for x,b in zip(item['sizes'],part,strict=True))
   b,h=manifest[code][k]
   assert b==count and len(bytes.fromhex(h))==32
   assert seen.setdefault((k,part),h)==h
   total+=b
  assert pos==len(mask) and len(manifest[code])==196
  assert total==u['bytes']==result['models'][code]['bytes']==floor+c@mask<=m['max_bytes']
  assert 8*total/7615616512==result['models'][code]['bpw']
  j=np.arange(len(mask))
  for s,a in ss.items():
   assert np.isclose(a[j,mask].sum(),u['objective'][s],rtol=1.e-12)
  cross=t[j,mask].sum(0)
  assert np.isclose(.075*(cross@cross)+ss['G'][j,mask].sum(),u['objective']['C'],rtol=1.e-12)
  cert=u['certificate_separable'];q=ss['G' if code=='C' else code];p=cert['lambda_bytes']
  assert abs(cert['lower']-(np.minimum(q[:,0],q[:,1]+c*p).sum()-p*budget))<1e-4
  assert cert['value']>=cert['lower']-1e-4
 print('All masks, headers, byte budgets, 980 projection records and separable bounds validated.')
 b=np.load('scores12.npz')
 assert b['loss'].shape==(5,2048) and np.isfinite(b['loss']).all()
 for i,name in enumerate(('main','extra')):
  z=slice(i*1024,(i+1)*1024);ref=getcontrols(name,b['labels'][z])[0]
  best=min(math.fsum(row)/1024 for row in ref)
  for j,code in enumerate(CODES):
   L=math.fsum(b['loss'][j,z])/1024; item=result['models'][code][name]
   assert math.isclose(math.exp(L),item['ppl'],rel_tol=1.e-12)
   assert abs(100*math.expm1(L-best)-item['pct'])<1.e-10
   assert np.mean(b['pred'][j,z]==b['labels'][z])==item['top1']
 print('Individual NLL, PPL and top-1 verified from both sets of 1,024 labels.')
if __name__=='__main__':
 assert __debug__
 audit_data()
 audit_models()
