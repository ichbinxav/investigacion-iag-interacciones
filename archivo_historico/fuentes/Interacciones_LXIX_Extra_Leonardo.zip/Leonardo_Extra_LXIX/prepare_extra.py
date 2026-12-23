"""Add frozen LXIX plans to a NEW directory; preserve LXVIII inputs and results."""
import argparse,csv,gzip,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(path):
 with gzip.open(path,'rt') as f:return [json.loads(l) for l in f]
def main():
 p=argparse.ArgumentParser();p.add_argument('original');p.add_argument('new');p.add_argument('--models');p.add_argument('--stage',choices=['pilot','full'],default='full');a=p.parse_args()
 src=Path(a.original).resolve();dest=Path(a.new).resolve()
 assert not dest.exists(),'Use a new empty directory; existing results must remain intact.'
 config=json.loads((ROOT/'extra_config.json').read_text())
 assert sha(src/'questions.jsonl.gz')==config['base_sha256'],'Incorrect LXVIII dataset revision'
 assert sha(src/'evaluate.py')==config['evaluator_sha256'],'Incorrect LXVIII evaluator revision'
 base=load(src/'questions.jsonl.gz');extra={v['id']:v['plans'] for v in load(ROOT/'extra_plans.jsonl.gz')}
 assert len(base)==len(extra)==3205 and set(extra)=={s['id'] for s in base}
 methods=config['methods'];dest.mkdir(parents=True)
 for s in base:
  plans=extra[s['id']];assert sorted(plans)==sorted(methods)
  assert not (set(plans)&set(s['plans']))
  assert all(set(map(tuple,v))<=set(map(tuple,s['plans']['full'])) for v in plans.values());s['plans'].update(plans)
 with gzip.open(dest/'questions.jsonl.gz','wt',encoding='utf-8') as f:
  for s in base:f.write(json.dumps(s,ensure_ascii=False)+'\n')
 code=(src/'evaluate.py').read_text()
 needle="METHODS=('full','A','B','C','D','prior','crossfit','bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf')"
 assert code.count(needle)==1
 (dest/'evaluate.py').write_text(code.replace(needle,needle+' + '+repr(tuple(methods))))
 for fn in ['campaign_job.sh','campaign_submit.sh','requirements-gpu.txt','report_campaign.py','quantization.py','optimize_gpu.py']:
  shutil.copy2(src/fn,dest/fn)
 subprocess.run([sys.executable,str(dest/'evaluate.py'),'check'],check=True,cwd=dest)
 if a.models:
  models=Path(a.models).expanduser().resolve()
  names=['Qwen2.5-7B-Instruct','Mistral-7B-Instruct-v0.3','Qwen2.5-14B-Instruct'];n=64 if a.stage=='pilot' else 3205
  rows=[]
  for name in names:
   model=models/name;assert (model/'config.json').is_file(),name
   for m in ['full']+methods:
    rows.append([str(model),m,m,n,'results/'+a.stage+'/'+name,'-',.4])
  with open(dest/'campaign.tsv','x',newline='') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
  print('Extra generation jobs:',len(rows),'expected answers',len(rows)*n)
 print('New directory',dest,'Original unchanged')
if __name__=='__main__':main()
