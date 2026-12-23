"""Re-create the complete sweep in a fresh directory, without fragile polling."""
from pathlib import Path
import os,json,shutil,hashlib,sys
import fetch11
from common import R,out,src,inputs
import fit11
import numpy as np
from head import build
from evaluate import evaluate
from score import score
from analyze11 import decision
from autovalidate import chosen,confirm
from exact11 import study
def rebuild():
 assert not (R/'indexed').exists() and not any(src.iterdir()) and not any(out.iterdir()),'Choose fresh R11'
 ref=json.load(open('index.json'))
 shutil.copyfile('index.json',R/'index_prior.json')
 for f in ('config.json','tokenizer_config.json','tokenizer.json','generation_config.json'):
  p=Path('static')/f if f!='config.json' else Path(f)
  assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()==ref['common'][f][1]
  shutil.copyfile(p,out/f)
 fetch11.known={v[1]:v[2] for line in open('fetch.log') if (v:=line.split())[0]=='verified'}
 assert len(fetch11.known)==264
 fetch11.process(-1);inputs()
 x=np.load(R/'input.npz')['x']
 for l in range(28):
  fetch11.process(l)
  fit11.tick=fit11.time.monotonic()
  x=fit11.forward(x,l)
  assert np.isfinite(x).all()
  if l==27:np.save(R/'bf27.npy',x)
  for *_,p in fetch11.spans(l):(src/p).unlink()
  (src/f'done{l}').touch()
 fetch11.process(28);build()
 if '--encode-only' in sys.argv:return
 evaluate();score('main')
 decision();study()
 evaluate('extra',chosen());score('extra')
 confirm()
 from pooled11 import measure as pooled
 pooled()
 from contrast11 import run
 from contrast_check import summarize
 run()
 summarize()
 from extra_run import targeted,plans
 from refine_summary import summarize as summaries
 json.dump(plans(),open("extra_plan.json","w"),indent=1)
 targeted("main")
 targeted("extra")
 summaries()
if __name__=='__main__':rebuild()
