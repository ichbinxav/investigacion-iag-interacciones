"""Resumable offline GPU comparison. Nothing is downloaded by this script."""
import argparse,csv,gzip,hashlib,json,math,os,random,re,string,time
from pathlib import Path
from collections import Counter
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'questions.jsonl.gz'
METHODS=('full','A','B','C','D','prior','crossfit','bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def load():
 with gzip.open(DATA,'rt',encoding='utf-8') as f:r=[json.loads(l) for l in f]
 assert len(r)==len(set(s['id'] for s in r))==3205
 return r
def choose(r,limit):
 return sorted(r,key=lambda s:hashlib.sha256(('LXVIII-20261222-'+s['id']).encode()).hexdigest())[:limit]
def norm(a):
 a=a.lower().translate(str.maketrans('','',string.punctuation))
 return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
def metrics(v,g):
 a,b=norm(v).split(),norm(g).split()
 common=sum((Counter(a)&Counter(b)).values())
 return int(a==b),2*common/(len(a)+len(b)) if a or b else 1.0
def render(s,name):
 t,b=s['titles'],s['sentences'];p=sorted(set(map(tuple,s['plans'][name])))
 return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted(set(a for a,l in p)))
def text(s,c):
 return 'Answer the question with the shortest correct answer only.\nQuestion: '+s['question']+'\nContext: '+c
def read_lines(path,repair=False):
 if not path.exists():return {}
 raw=path.read_bytes()
 if raw and not raw.endswith(b'\n'):
  # Only an incomplete trailing record is truncated, keeping a lossless backup.
  if repair:
   backup=path.with_name(path.name+'.partial.'+str(time.time_ns()));backup.write_bytes(raw)
  raw=raw[:raw.rfind(b'\n')+1]
  if repair:path.write_bytes(raw)
 r={}
 for l in raw.splitlines():
  s=json.loads(l)
  if s['id'] in r:raise ValueError('Duplicate ID '+s['id'])
  r[s['id']]=s
 return r
def batch_results(model,tok,torch,records,args):
 enc=tok([x[1] for x in records],add_special_tokens=False,return_tensors='pt',padding=True).to('cuda')
 assert enc.input_ids.shape[1]+args.max_new<=model.config.max_position_embeddings
 lengths=enc.attention_mask.sum(1).tolist();pad=enc.input_ids.shape[1]
 torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats()
 start=time.perf_counter()
 o=model.generate(**enc,do_sample=False,num_beams=1,max_new_tokens=args.max_new,return_dict_in_generate=True,output_scores=True,pad_token_id=tok.pad_token_id)
 torch.cuda.synchronize();elapsed=time.perf_counter()-start;peak=torch.cuda.max_memory_allocated()
 eos=model.generation_config.eos_token_id
 eos=set(eos if isinstance(eos,list) else [eos])
 logits=[]
 for sc in o.scores:
  # For greedy generation, exact probability of the chosen token.
  v=sc.float();logits.append((v.max(-1).values-v.logsumexp(-1)).tolist())
 for j,(s,txt,select_s) in enumerate(records):
  ids=o.sequences[j,pad:].tolist()
  n=len(ids)
  for k,v in enumerate(ids):
   if v in eos:n=k+1;break
  answer=tok.decode(ids[:n],skip_special_tokens=True).strip()
  em,f1=metrics(answer,s['gold']);probs=[logits[k][j] for k in range(n)]
  yield dict(id=s['id'],domain=s['domain'],answer=answer,em=em,f1=f1,input=lengths[j],output=n,mean_logp=sum(probs)/max(1,n),min_logp=min(probs,default=-100.),selection_s=select_s,batch_s=elapsed,batch_n=len(records),amortized_s=elapsed/len(records),peak_bytes=peak,padded_input=pad,prompt_sha256=hashlib.sha256(txt.encode()).hexdigest())
def prepare_compressor(args):
 if args.method=='llmlingua2':
  import torch
  from llmlingua import PromptCompressor
  if not args.compressor:raise ValueError('Use --compressor with official local LLMLingua-2 BERT model')
  c=PromptCompressor(model_name=str(Path(args.compressor).resolve()),device_map='cuda',use_llmlingua2=True,model_config={'trust_remote_code':False,'torch_dtype':torch.float32})
  def plan(s):
   docs=[t+'\n'+''.join(b) for t,b in zip(s['titles'],s['sentences'])]
   return c.compress_prompt(docs,rate=args.rate,force_tokens=['\n','?'])['compressed_prompt']
  return plan
 if args.method=='provence':
  from transformers import AutoModel
  if not args.compressor or not args.reviewed_provence:raise ValueError('Use local official Provence files and --reviewed-provence only after reviewing their Python source')
  c=AutoModel.from_pretrained(args.compressor,local_files_only=True,trust_remote_code=True).eval().to('cuda')
  def plan(s):
   docs=[t+'. '+''.join(b) for t,b in zip(s['titles'],s['sentences'])]
   ret=c.process([s['question']],[docs],always_select_title=True,threshold=args.rate)['pruned_context'][0]
   if not isinstance(ret,list) or len(ret)!=len(docs):raise ValueError('Unexpected Provence result shape; inspect upstream model interface.')
   return '\n'.join(ret)
  return plan
 return lambda s:render(s,args.method)
def run(args):
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 import transformers
 assert torch.cuda.is_available(),'GPU not available. Run as a Slurm compute job.'
 modeldir=Path(args.model).resolve();assert modeldir.is_dir()
 # The weights must be staged in a local directory with no remote code.
 config=json.loads((modeldir/'config.json').read_text())
 assert (config.get('model_type'),config.get('num_hidden_layers'),config.get('hidden_size')) in [('qwen2',28,3584),('qwen2',48,5120),('mistral',32,4096)],'Expected Qwen2.5-7B, Qwen2.5-14B or Mistral-7B'
 tok=AutoTokenizer.from_pretrained(modeldir,local_files_only=True,trust_remote_code=False)
 tok.padding_side='left'
 if tok.pad_token_id is None:tok.pad_token=tok.eos_token
 model=AutoModelForCausalLM.from_pretrained(modeldir,torch_dtype=torch.bfloat16,local_files_only=True,trust_remote_code=False,device_map={'':0},low_cpu_mem_usage=True).eval()
 assert sum(p.numel() for p in model.parameters())>=7_000_000_000
 model.generation_config.do_sample=False
 quantization=None
 if args.quantize:
  from quantization import apply
  quantization=apply(model,args.quantize)
  print('simulated quantization',quantization,flush=True)
 out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
 variant=args.variant or args.method
 assert re.fullmatch(r'[A-Za-z0-9_-]+',variant)
 path=out/(variant+'.jsonl')
 meta=dict(data=sha(DATA),script=sha(__file__),model=str(modeldir),model_config=sha(modeldir/'config.json'),weight_files={p.name:[p.stat().st_size,p.stat().st_mtime_ns] for p in sorted(modeldir.glob('*.safetensors'))},torch=str(torch.__version__),transformers=str(transformers.__version__),gpu=torch.cuda.get_device_name(0),batch=args.batch,max_new=args.max_new,rate=args.rate,quantization=args.quantize,source_revision=(modeldir/'SOURCE_REVISION.json').read_text() if (modeldir/'SOURCE_REVISION.json').is_file() else None,compressor=str(args.compressor),method=args.method,limit=args.limit)
 mf=out/(variant+'.config.json')
 if mf.exists():assert json.loads(mf.read_text())==meta,'Run configuration changed. Use a new output directory.'
 else:assert not path.exists();mf.write_text(json.dumps(meta,indent=2,sort_keys=True))
 done=read_lines(path,repair=True);plan=prepare_compressor(args)
 remaining=[]
 planned_path=out/(variant+'.contexts.jsonl')
 planned=read_lines(planned_path,repair=True) if args.method in ('llmlingua2','provence') else {}
 for s in choose(load(),args.limit):
  if s['id'] in done:continue
  # Only question and original context go to the model. Selection plans are frozen.
  if s['id'] in planned:
   context=planned[s['id']]['context'];elapsed=planned[s['id']]['seconds']
  else:
   torch.cuda.synchronize();t=time.perf_counter()
   with torch.inference_mode():context=plan(s)
   torch.cuda.synchronize();elapsed=time.perf_counter()-t
   if args.method in ('llmlingua2','provence'):
    with open(planned_path,'a') as pf:pf.write(json.dumps(dict(id=s['id'],context=context,seconds=elapsed))+'\n')
  txt=tok.apply_chat_template([dict(role='user',content=text(s,context))],tokenize=False,add_generation_prompt=True)
  remaining.append((s,txt,elapsed))
 # Sort by exact token length to reduce padding, consistently per method.
 remaining.sort(key=lambda x:(len(tok(x[1],add_special_tokens=False).input_ids),x[0]['id']))
 with open(path,'a',encoding='utf-8') as f,torch.inference_mode():
  for i in range(0,len(remaining),args.batch):
   for r in batch_results(model,tok,torch,remaining[i:i+args.batch],args):f.write(json.dumps(r,ensure_ascii=False)+'\n')
   f.flush();os.fsync(f.fileno())
   if i%(args.batch*10)==0:print(args.method,i+len(done),args.limit,flush=True)
 print('completed',args.method,len(read_lines(path)),flush=True)
def score(args):
 out=Path(args.out);full=read_lines(out/'full.jsonl')
 print('Baseline rows',len(full))
 for path in sorted(out.glob('*.jsonl')):
  if path.name.endswith('.contexts.jsonl'):continue
  rows=read_lines(path);common=sorted(set(rows)&set(full))
  if not common:continue
  a=[full[k] for k in common];b=[rows[k] for k in common]
  n=len(a);lost=sum(x['em'] and not y['em'] for x,y in zip(a,b));won=sum(not x['em'] and y['em'] for x,y in zip(a,b))
  total=lambda r,k:sum(x[k] for x in r)
  ac=total(a,'input');bc=total(b,'input')
  at=ac+total(a,'output');bt=bc+total(b,'output')
  s=lambda r:sum(x['amortized_s']+x['selection_s'] for x in r)
  print(json.dumps(dict(method=path.stem,n=n,baseline_em=total(a,'em'),em=total(b,'em'),lost=lost,won=won,f1=total(b,'f1')/n,input_saving=1-bc/ac,total_token_saving=1-bt/at,time_saving=1-s(b)/s(a),peak_gb=max(x['peak_bytes'] for x in b)/1e9,zero_loss_upper95=1-.05**(1/n) if lost==0 else None)))
def check():
 r=load();assert len(choose(r,64))==64
 for s in r:
  for m in METHODS:
   c=render(s,m);assert isinstance(c,str)
  assert all(set(map(tuple,s['plans'][m]))<=set(map(tuple,s['plans']['full'])) for m in METHODS)
 assert metrics('The Paris!','paris')==(1,1.0)
 assert metrics('Paris France','Paris')==(0,2/3)
 print(len(r),'validated input rows;',len(METHODS),'methods; deterministic 64-question pilot.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['run','score','check']);p.add_argument('--model');p.add_argument('--method',choices=METHODS+('llmlingua2','provence'),default='full');p.add_argument('--out',default='results');p.add_argument('--batch',type=int,default=8);p.add_argument('--limit',type=int,default=3205);p.add_argument('--max-new',type=int,default=32);p.add_argument('--variant');p.add_argument('--quantize',choices=['nearest2','nearest3','nearest4','balanced2','balanced3','balanced4']);p.add_argument('--compressor');p.add_argument('--rate',type=float,default=.4);p.add_argument('--reviewed-provence',action='store_true');a=p.parse_args()
 assert 1<=a.limit<=3205 and a.batch>0 and a.max_new>0
 {'run':run,'score':score,'check':lambda _:check()}[a.action](a)
