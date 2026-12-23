"""Los controles pueden estar tan rotos como el candidato: ve el resumen que ambos estan un 25-26 % por encima de BF16? Datos sinteticos."""
import sys,json,subprocess,tempfile,numpy as np
from pathlib import Path
r=np.random.default_rng(0);b=r.normal(2.5,.3,128)
with tempfile.TemporaryDirectory() as t:
 F=Path(t)/'test/fam'
 for tag,g,bits in(('BF16',0,None),('control4-m15',.25,4.),('x-AWQ',.25,None),('b2.5-m15',.255,2.5)):
  (F/tag).mkdir(parents=True);n=b+np.log1p(g)+r.normal(0,.01,128);(F/tag/'result.json').write_text(json.dumps(dict(window_nll=n.tolist(),effective_bits=bits,ppl=float(np.exp(n.mean())),test_sha256='a')))
 q=subprocess.run([sys.executable,sys.argv[1],t],capture_output=True,text=True);z=json.loads(q.stdout)[0];print({k:v for k,v in z.items() if k not in('controls','full_target_blockers')})
