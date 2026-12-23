"""Create an explicit task manifest, then submit it with campaign_submit.sh."""
import argparse,csv,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('model_root');p.add_argument('--stage',choices=['pilot','full'],default='pilot');p.add_argument('--models',choices=['7b','two','three'],default='two');p.add_argument('--competitors',action='store_true');p.add_argument('--profile',action='store_true');p.add_argument('--smoke',action='store_true');p.add_argument('--extra',action='store_true');p.add_argument('--output',default='campaign.tsv');a=p.parse_args()
root=Path(a.model_root).expanduser().resolve()
models=['Qwen2.5-7B-Instruct']
if a.models in ('two','three'):models+=['Mistral-7B-Instruct-v0.3']
if a.models=='three':models+=['Qwen2.5-14B-Instruct']
for m in models:
 assert (root/m/'config.json').is_file(),f'Missing {m}'
methods=['full','A','B','C','D','prior','crossfit','bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf']
if a.stage=='pilot':methods=['full','A','B','C','D','prior','bm25_docs','B_tfidf']
if a.smoke:methods=['full']
n=64 if a.stage=='pilot' else 3205
rows=[]
for m in models:
 dest=f'results/{a.stage}/{m}'
 for method in methods:rows.append([str(root/m),method,method,n,dest,'-',0.4])
 if a.competitors:
  ll=root/'llmlingua-2-bert-base-multilingual-cased-meetingbank'
  assert (ll/'config.json').is_file() and (root/'tiktoken_cache').is_dir()
  for k in [.35,.50,.65]:rows.append([str(root/m),'llmlingua2',f'llmlingua2_{int(k*100)}',n,dest,str(ll),k])
  pr=root/'provence-reranker-debertav3-v1'
  if (pr/'config.json').is_file():
   for k in [.10,.50]:rows.append([str(root/m),'provence',f'provence_{int(k*100)}',n,dest,str(pr),k])
 if a.profile:rows.append([str(root/m),'profile','profile',64,dest+'/profile','-',0.4])
 if a.extra and m=='Qwen2.5-7B-Instruct':
  for for_mode in ['nearest2','nearest3','nearest4','balanced2','balanced3','balanced4']:
   for context in ['full','B']:rows.append([str(root/m),context,'quant_'+for_mode+'_'+context,n,dest,'quant:'+for_mode,0.4])
  rows.append([str(root/m),'compute','compute',0,dest+'/compute','-',0.4])
with open(a.output,'x',newline='') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
print('jobs',len(rows),'questions per generation job',n,'manifest',a.output)
