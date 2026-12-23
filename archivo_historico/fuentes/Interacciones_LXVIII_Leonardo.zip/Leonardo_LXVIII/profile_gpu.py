"""Measure physical GPU residency and prefill; optional exact prefix reuse benchmark.
No energy extrapolation and no external network."""
import os,argparse,json,time,statistics
from pathlib import Path
from evaluate import load,choose,render,text,sha,DATA
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);p.add_argument('--limit',type=int,default=64);a=p.parse_args()
 import torch
 from transformers import AutoModelForCausalLM,AutoTokenizer
 assert torch.cuda.is_available()
 model=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16,device_map={'':0},low_cpu_mem_usage=True).eval()
 tok=AutoTokenizer.from_pretrained(a.model,local_files_only=True,trust_remote_code=False)
 def cache_bytes(c):
  if hasattr(c,'to_legacy_cache'):c=c.to_legacy_cache()
  return sum(x.numel()*x.element_size() for layer in c for x in layer if torch.is_tensor(x))
 def measure(ids,cache=None):
  torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();start=time.perf_counter()
  kwargs={} if cache is None else dict(past_key_values=cache)
  o=model(input_ids=ids,use_cache=True,**kwargs)
  torch.cuda.synchronize();seconds=time.perf_counter()-start;peak=torch.cuda.max_memory_allocated()
  end=o.logits[:,-1].detach().float().clone();c=o.past_key_values;del o
  return c,end,dict(seconds=seconds,peak_bytes=peak,kv_bytes=cache_bytes(c))
 root=Path(a.out);root.mkdir(exist_ok=True,parents=True)
 file=root/'profiles.jsonl'
 assert not file.exists(),'Use a new directory for the profile run.'
 with torch.inference_mode(),open(file,'w') as f:
  for s in choose(load(),a.limit):
   for name in ['full','A','B','C','D']:
    txt=tok.apply_chat_template([dict(role='user',content=text(s,render(s,name)))],tokenize=False,add_generation_prompt=True)
    ids=tok(txt,add_special_tokens=False,return_tensors='pt').input_ids.to('cuda')
    c,l,stats=measure(ids);n=ids.shape[1];del c
    # Controlled reuse of 75% of the exact prefix. This measures a cache-hit scenario,
    # not observed production hit rates. Input tokens and model are identical.
    k=max(1,int(n*.75));c,_,prefix=measure(ids[:,:k])
    reuse,z,warm=measure(ids[:,k:],c)
    diff=(l-z).abs().max().item();agree=int(l.argmax(-1).item()==z.argmax(-1).item())
    print(json.dumps(dict(id=s['id'],method=name,tokens=n,prefix_tokens=k,cold=stats,prefix=prefix,warm=warm,max_logit_difference=diff,top1_agreement=agree,gpu=torch.cuda.get_device_name(0))),file=f,flush=True)
    del c,reuse,l,z
 print('profile completed',file)
if __name__=='__main__':main()
