from experiment import *
rng=np.random.default_rng(20261220); results=[]
for model,filters in [('gpt2',['h.0.','h.5.','h.11.']),('pythia',['layers.0.','layers.2.','layers.5.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if len(sh)!=2 or sh[0]<16:continue
  rowbytes=len(raw)//sh[0]; nbytes=4 if dtype=='F32' else 2
  rows=min(sh[0],max(1,100000//(rowbytes//nbytes)))
  if rows<8:continue
  raw=raw[:rows*rowbytes]; sh=[rows,sh[1]]
  a=np.frombuffer(raw,np.dtype('<u4' if nbytes==4 else '<u2'))
  actual=test(name,dtype,sh,raw)
  for rep in range(3):
   control=test(name,dtype,sh,rng.permutation(a).tobytes())
   results.append(dict(model=model,tensor=name,repeat=rep,actual_gain=actual['rans']-actual['proposed'],control_gain=control['rans']-control['proposed'],n=actual['n']))
pathlib.Path(ROOT/'controls.json').write_text(json.dumps(results,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in results if r['model']==m];print(m,len(q),sum(r['actual_gain'] for r in q)/3,sum(r['control_gain'] for r in q)/3)
