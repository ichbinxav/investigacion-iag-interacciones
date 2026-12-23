from experiment import *
# A fixed symmetric per-group INT4 codec: compare only representations of exactly the same quantized model.
def quant(raw,dtype,sh):
 x=np.frombuffer(raw, '<f4' if dtype=='F32' else '<f2').astype(np.float32).reshape(sh)
 # both tested architectures have widths divisible by 128.
 if x.shape[1]%128:return None
 g=x.reshape(-1,128);scale=(np.max(np.abs(g),axis=1)/7).astype(np.float16)
 scale=np.maximum(scale,np.float16(2**-24))
 q=(np.clip(np.rint(g/scale[:,None].astype(np.float32)),-7,7).astype(np.int8)+7).astype(np.uint8)
 N=q.size; e=q.ravel(); sb=scale.tobytes()
 # use float16 scale bits; rank classes can be derived solely from stored scales.
 scalez=z(sb); sb=b'\1'+scalez if len(scalez)<len(sb) else b'\0'+sb
 sf=np.frombuffer(D.decompress(sb[1:]) if sb[0] else sb[1:],np.float16)
 assert np.array_equal(scale,sf)
 packed=(e[::2]|(e[1::2]<<4)).tobytes(); assert np.array_equal(e,np.stack([np.frombuffer(packed,np.uint8)&15,np.frombuffer(packed,np.uint8)>>4],1).ravel())
 # code symbol order is fixed across all entropy coders
 zero=np.zeros(N,np.uint8);base=encode(e,zero,hist(e,zero,1))
 best=b'\0'+base;chosen=1
 for k in [2,4,8,16]:
  c=np.repeat(labels(sf.astype(np.float32),k),128); b=bytes([k])+encode(e,c,hist(e,c,k))
  if len(b)<len(best):best=b;chosen=k
 if best[0]:
  k=best[0];c=np.repeat(labels(sf.astype(np.float32),k),128)
  restored=decode(best[1:],c,k)
 else:restored=decode(best[1:],zero,1)
 assert np.array_equal(restored,e)
 approx=(q.astype(np.float32)-7)*sf[:,None].astype(np.float32)
 err=float(np.sum((g-approx)**2,dtype=np.float64));norm=float(np.sum(g*g,dtype=np.float64))
 # scale is stored verbatim (or zstd losslessly), framed with 4 bytes in every representation
 return dict(n=N,raw_fp=len(raw),packed=len(packed)+len(sb)+4,packed_zstd=len(z(packed))+len(sb)+4,
      rans=len(base)+len(sb)+5,proposed=len(best)+len(sb)+4,k=chosen,error=err,norm=norm)
results=[]
for model,filters in [('gpt2',['h.0.','h.5.','h.11.']),('pythia',['layers.0.','layers.2.','layers.5.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if len(sh)!=2 or sh[0]<16:continue
  rowbytes=len(raw)//sh[0]; nbytes=4 if dtype=='F32' else 2
  rows=min(sh[0],max(1,100000//(rowbytes//nbytes)))
  for start in range(0,sh[0],rows):
   stop=min(start+rows,sh[0]); block=raw[start*rowbytes:stop*rowbytes]
   r=quant(block,dtype,[stop-start,sh[1]])
   if r:results.append(dict(model=model,tensor=name,start=start,**r))
pathlib.Path(ROOT/'quant.json').write_text(json.dumps(results,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in results if r['model']==m];print(m,len(q),{k:sum(r[k] for r in q) for k in ['n','raw_fp','packed','packed_zstd','rans','proposed','error','norm']})
