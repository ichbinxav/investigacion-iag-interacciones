from pathlib import Path
import numpy as np,sys,json,struct,hashlib,os,zipfile
from paths import out
N=7615616512
CAP=N*5//16
def common():
 return sorted([p for p in out.glob('*.e8') if not p.name.startswith('model.')])+[out/n for n in ('config.json','tokenizer_config.json','tokenizer.json','generation_config.json','tiny.npz','format.json')]
def body():
 a=sorted(out.glob('model.layers.*.e8'));assert len(a)==196
 return a
def extra(mode):
 if mode=='none':return []
 return [out/f'c{3 if mode=="local" else 2}_{l}.npy' for l in range(28)]+([out/'output.npz'] if mode=='patch' else ([out/'direct.npz'] if mode=='direct' else []))
def size(files):return sum(f.stat().st_size for f in files)
def modelsize(mode):return size(common()+body()+extra(mode))
def meta():
 r=dict(format='OR10',params=N,source='Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4',source_config='config.json',codec='E8 512, rANS, little endian',default_policy='acc',alpha=.5,rank=24,groups=28,embedding='E0..E18.e8',lm_head='H0..H18.e8',matrices='model.layers.*.e8',correction='c2_{i}.npy acc OR c3_{i}.npy local',optional='output.npz for patch',control='GPTQ implicit g_idx=input//128 and qzeros=7. For each matrix <II: rows/8,cols> + uint32 qweight and fp16 scales. Vocab E8.',entrypoint='infer.py')
 (out/'format.json').write_text(json.dumps(r,indent=2))
def report():
 meta()
 sizes={}
 items=common()+body()+extra('patch')+extra('local')+[out/'direct.npz']
 assert len(common())==44 and len(items)==298
 for tag in ('none','acc','local','patch','direct'):sizes[tag]=modelsize(tag)
 sizes['all_variants']=size(items)
 weights=json.load(open('matched_sizes.json'))
 assert len(weights)==196
 sizes['matched']=sum(n for n,sha in weights.values())+size(common())
 tok=size([out/n for n in ('config.json','tokenizer_config.json','tokenizer.json','generation_config.json')])
 sizes['official_checkpoint']=5575381144
 sizes['official_plus_common_json']=5575381144+tok
 print(sizes,{k:v*8/N for k,v in sizes.items()})
 rec={f.name:[f.stat().st_size,hashlib.file_digest(f.open('rb'),'sha256').hexdigest()] for f in items}
 json.dump(dict(files=rec,totals=sizes,params=N,tokenizer_config_bytes=tok,limit=CAP),open('manifest.json','w'),indent=2)
 return items,rec
def bundle():
 items,rec=report()
 # Five independent archives, one model after unpacking into the same folder.
 dest=Path(os.environ.get('WLDEST','distribution'))
 dest.mkdir(exist_ok=True,parents=True)
 bins=[[] for _ in range(5)]
 for p in sorted(items,key=lambda q:-q.stat().st_size):
  min(bins,key=size).append(p)
 manifest=[]
 for i,group in enumerate(bins,1):
  zpath=dest/f'WeightLab_10_Orbitas_7B_{i}de5.zip'
  assert not zpath.exists()
  with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_STORED) as z:
   for p in group:z.write(p,'packed/'+p.name)
   for p in ('LICENSE-QWEN','NOTICE','manifest.json'):z.write(p)
  assert zpath.stat().st_size<510000000
  with zipfile.ZipFile(zpath) as z:
   assert z.testzip() is None
   for p in group:
    with z.open('packed/'+p.name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==rec[p.name][1]
  manifest.append([zpath.name,zpath.stat().st_size,hashlib.file_digest(zpath.open('rb'),'sha256').hexdigest()])
  print(manifest[-1],flush=True)
  if os.environ.get('WLMOVE')=='1':
   for p in group:p.unlink()
 json.dump(manifest,open('archives.json','w'),indent=2)
if __name__=='__main__':
 if '--bundle' in sys.argv:bundle()
 elif '--meta' in sys.argv:meta()
 else:report()
