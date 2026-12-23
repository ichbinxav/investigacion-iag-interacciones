import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import os, json, time, hashlib, argparse
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import common
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
MD='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model'
HERE='/private/tmp/claude-501/s/042050857586/scratchpad/politicas'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--methods',required=True)
    ap.add_argument('--limit',type=int,required=True)
    ap.add_argument('--outdir',default=HERE+'/resultados')
    ap.add_argument('--batch',type=int,default=2)
    ap.add_argument('--budget',type=float,default=0)   # seconds; 0 = no cap
    a=ap.parse_args()
    out=a.outdir; os.makedirs(out,exist_ok=True)
    assert torch.backends.mps.is_available()
    torch.set_num_threads(2)
    tok=AutoTokenizer.from_pretrained(MD,local_files_only=True,padding_side='left')
    model=AutoModelForCausalLM.from_pretrained(MD,dtype=torch.bfloat16,local_files_only=True).eval().to('mps')
    rows=common.choose(common.load(),3205)
    t0=time.time()
    for method in a.methods.split(','):
        path=os.path.join(out,method+'.jsonl')
        done=common.read_lines(path)
        pending=[s for s in rows[:a.limit] if s['id'] not in done]
        tm=time.time()
        with open(path,'a',encoding='utf-8') as f, torch.inference_mode():
            for i in range(0,len(pending),a.batch):
                batch=pending[i:i+a.batch]
                prompts=[tok.apply_chat_template([dict(role='user',content=common.text(s,common.render(s,method)))],tokenize=False,add_generation_prompt=True) for s in batch]
                inputs=tok(prompts,return_tensors='pt',padding=True,add_special_tokens=False).to('mps')
                assert inputs.input_ids.shape[1]+32 <= model.config.max_position_embeddings
                gen=model.generate(**inputs,do_sample=False,max_new_tokens=32,pad_token_id=tok.pad_token_id)
                for s,prompt,mask,seq in zip(batch,prompts,inputs.attention_mask,gen):
                    ids=seq[inputs.input_ids.shape[1]:].tolist()
                    eos=model.generation_config.eos_token_id
                    stop=set(eos if isinstance(eos,list) else [eos])
                    ids=ids[:next((j+1 for j,t in enumerate(ids) if t in stop),len(ids))]
                    answer=tok.decode(ids,skip_special_tokens=True).strip()
                    em,f1=common.metrics(answer,s['gold'])
                    f.write(json.dumps(dict(id=s['id'],domain=s['domain'],answer=answer,em=em,f1=f1,input=int(mask.sum()),output=len(ids),prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()),ensure_ascii=False)+'\n')
                f.flush();os.fsync(f.fileno())
                if i % 50 == 0:
                    el=time.time()-t0
                    json.dump(dict(method=method,i=i+len(batch),n=len(pending),elapsed=el,
                                   s_per_q=(time.time()-tm)/(i+len(batch))),open(os.path.join(out,'progress.json'),'w'))
                if a.budget and time.time()-t0 > a.budget:
                    print('BUDGET REACHED',method,i+len(batch),flush=True); return
        print('done',method,len(pending),round(time.time()-tm,1),'s',round((time.time()-tm)/max(1,len(pending)),3),'s/q',flush=True)
    print('ALL DONE',round(time.time()-t0,1),flush=True)
main()
