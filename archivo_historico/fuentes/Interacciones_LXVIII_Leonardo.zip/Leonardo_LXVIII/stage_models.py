"""Explicit network preparation step, run only where downloads are permitted."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('destination');p.add_argument('--with-provence',action='store_true');p.add_argument('--base-only',action='store_true');p.add_argument('--all-models',action='store_true');a=p.parse_args()
from huggingface_hub import snapshot_download,model_info
root=Path(a.destination).expanduser().resolve();root.mkdir(parents=True,exist_ok=True)
repos=['Qwen/Qwen2.5-7B-Instruct']
if a.all_models:repos+=['mistralai/Mistral-7B-Instruct-v0.3','Qwen/Qwen2.5-14B-Instruct']
if not a.base_only:repos+=['microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank']
if a.with_provence:repos+=['naver/provence-reranker-debertav3-v1']
for repo in repos:
 rev=model_info(repo).sha
 dst=root/repo.split('/')[-1]
 path=snapshot_download(repo,revision=rev,local_dir=dst,allow_patterns=['*.json','*.safetensors','*.txt','*.model','tokenizer*','*.jinja','*.md','LICENSE*','*LICENSE*','*.py'])
 (dst/'SOURCE_REVISION.json').write_text(json.dumps({'repository':repo,'revision':rev},indent=2))
 print(repo,rev,path,flush=True)

if not a.base_only:
 import os
 os.environ['TIKTOKEN_CACHE_DIR']=str(root/'tiktoken_cache')
 import tiktoken
 tiktoken.get_encoding('cl100k_base')
 print('Tokenizer cache prepared',root/'tiktoken_cache')

if a.with_provence:
 import nltk
 nltk.download('punkt',download_dir=str(root/'nltk_data'),raise_on_error=True)
 nltk.download('punkt_tab',download_dir=str(root/'nltk_data'),raise_on_error=True)
