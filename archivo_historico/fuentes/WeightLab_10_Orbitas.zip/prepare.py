"""Clean reproduction in a dedicated directory. No attachment credentials."""
import os,hashlib,json,shutil,subprocess
from pathlib import Path
from paths import src,out
from source import spans,emb,small,fetch
base=Path.cwd()
if __name__=='__main__':
 expected={a[0]:a[-1] for l in open('source_hashes.txt') if len(a:=l.split())==5}
 jobs=[small(1),small(2)]+[emb(i,head) for head in (False,True) for i in range(19)]+[t for l in range(28) for t in spans(l)]
 assert len(jobs)==len(expected)
 manifest=json.load(open('manifest.json'))
 url='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/main/'
 for name in ('config.json','tokenizer_config.json','tokenizer.json','generation_config.json'):
  f=out/name
  if not f.exists():subprocess.run(['curl','-fsSL','--retry','4',url+name,'-o',str(f)],check=True)
  assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==manifest['files'][name][1],name
 os.chdir(src)
 (src/'for4').mkdir(exist_ok=True)
 for t in jobs:
  _,_,_,p=t
  fetch(t)
  assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()==expected[p],p
  if p.startswith('L') and not (src/'for4'/p).exists():os.link(src/p,src/'for4'/p)
