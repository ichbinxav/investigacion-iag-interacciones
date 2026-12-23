import hashlib,json,numpy as np,sys
from pathlib import Path
from codec import encode,decode
root=Path(sys.argv[1]);targets={'lm_head':('H17.alt','4bfc2a89cb870c497c140565ab84ff1ca0caade2180efc98daadce79a3a806bb',0,8192*3584),'q_proj':('L27_4_7','cc49644bda2a063f91caa7db9049f9ca7d36b704c71323203111acf1721ad25e',3527009352-3510254920,3584*3584),'v_proj':('L27_4_7','cc49644bda2a063f91caa7db9049f9ca7d36b704c71323203111acf1721ad25e',3552700488-3510254920,512*3584)}
rng=np.random.default_rng(22);result=[]
for name,(path,sha,off,n) in targets.items():
 p=root/path;assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==sha
 a=np.memmap(p,dtype='<u2',mode='r',offset=off,shape=(n//128,128)); idx=rng.choice(len(a),min(4096,len(a)),replace=False);x=(a[idx].astype('u4')<<16).view('f');
 for b in (2,3,4):
  for trellis in (False,True):
   for ref in (0,3):
    y,o=encode(x,b,trellis,ref);d=decode(o,b,trellis);assert np.max(np.abs(d-y))<2e-6
    result.append(dict(tensor=name,groups=len(x),bits=b,codec='trellis' if trellis else 'scalar',refine=ref,bpw=o.nbytes*8/x.size,relative_mse=float(np.mean((x-y)**2)/np.mean(x*x)),bytes=o.nbytes))
 print(name,'complete',flush=True)
Path('local_probe.json').write_text(json.dumps(result,indent=2))
