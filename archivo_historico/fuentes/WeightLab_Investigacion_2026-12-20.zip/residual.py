from experiment import *
def shift_test(e,shape):
 m,n=shape[0], e.size//shape[0]
 if min(m,n)<8:return 0,0,(0,0)
 M=e.reshape(m,n);mean=M.mean()
 r=np.rint(M.mean(1)-mean).astype(np.int8);c=np.rint(M.mean(0)-mean).astype(np.int8)
 zero=np.zeros(e.size,np.uint8);base=encode(e,zero,hist(e,zero,1))
 best=len(base)+1;bestmode=(0,0)
 for rr,cc in [(1,0),(0,1),(1,1)]:
  R=r if rr else np.zeros(m,np.int8); C=c if cc else np.zeros(n,np.int8)
  shift=(R[:,None]+C[None,:]).astype(np.uint8).ravel()
  residual=(e-shift).astype(np.uint8)
  payload=bytes([rr,cc])+frame(z(R.tobytes()) if rr else b'')+frame(z(C.tobytes()) if cc else b'')+encode(residual,zero,hist(residual,zero,1))
  if len(payload)+1<best:
   best=len(payload)+1;bestmode=(rr,cc)
   a,b=unframe(payload[2:]);cl,b=unframe(b)
   a=np.frombuffer(D.decompress(a),np.int8) if rr else np.zeros(m,np.int8)
   cl=np.frombuffer(D.decompress(cl),np.int8) if cc else np.zeros(n,np.int8)
   res=decode(b,zero,1);rec=(res+(a[:,None]+cl[None,:]).astype(np.uint8).ravel()).astype(np.uint8)
   assert np.array_equal(e,rec)
 return len(base)+1,best,bestmode
results=[]
for model,filters in [('gpt2',['h.0.','h.5.','h.11.']),('pythia',['layers.0.','layers.2.','layers.5.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if len(sh)!=2 or sh[0]<16:continue
  rowbytes=len(raw)//sh[0]; nbytes=4 if dtype=='F32' else 2
  rows=min(sh[0],max(1,100000//(rowbytes//nbytes)))
  if rows<8:continue
  for start in range(0,sh[0],rows):
   stop=min(start+rows,sh[0]); block=raw[start*rowbytes:stop*rowbytes]
   if stop-start<8:continue
   e,r=split(np.frombuffer(block,np.uint8),dtype)
   a,b,mode=shift_test(e,[stop-start,sh[1]])
   prior=test(name,dtype,[stop-start,sh[1]],block)
   delta=prior['rans']-prior['proposed']
   # a common one-byte selector, extra one byte conservatively charged when choosing between families
   results.append(dict(model=model,tensor=name,start=start,n=len(e),base=a,shift=b,prior_gain=delta,residual_gain=a-b,combined_gain=max(0,delta,a-b)-1,mode=mode))
pathlib.Path(ROOT/'residual.json').write_text(json.dumps(results,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in results if r['model']==m];print(m,len(q),sum(r['prior_gain'] for r in q),sum(r['residual_gain'] for r in q),sum(r['combined_gain'] for r in q))
