import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import os, json, time, hashlib, argparse
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import common
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
MD='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model'
HERE='/private/tmp/claude-501/s/042050857586/scratchpad/politicas'

ap=argparse.ArgumentParser()
ap.add_argument('--methods',required=True)
ap.add_argument('--limit',type=int,default=3205)
ap.add_argument('--chunk',type=int,default=50)
ap.add_argument('--outdir',default=HERE+'/resultados')
ap.add_argument('--budget',type=float,default=7200)
a=ap.parse_args()
out=a.outdir; os.makedirs(out,exist_ok=True)
assert torch.backends.mps.is_available()
torch.set_num_threads(2)
tok=AutoTokenizer.from_pretrained(MD,local_files_only=True,padding_side='left')
model=AutoModelForCausalLM.from_pretrained(MD,dtype=torch.bfloat16,local_files_only=True).eval().to('mps')
rows=common.choose(common.load(),a.limit)
methods=a.methods.split(',')
done={m:common.read_lines(os.path.join(out,m+'.jsonl')) for m in methods}
t0=time.time(); nq=0
eos=model.generation_config.eos_token_id
stop=set(eos if isinstance(eos,list) else [eos])

def do(method, sel):
    global nq
    path=os.path.join(out,method+'.jsonl')
    pending=[s for s in sel if s['id'] not in done[method]]
    if not pending: return
    with open(path,'a',encoding='utf-8') as f, torch.inference_mode():
        for i in range(0,len(pending),2):
            batch=pending[i:i+2]
            prompts=[tok.apply_chat_template([dict(role='user',content=common.text(s,common.render(s,method)))],tokenize=False,add_generation_prompt=True) for s in batch]
            inputs=tok(prompts,return_tensors='pt',padding=True,add_special_tokens=False).to('mps')
            assert inputs.input_ids.shape[1]+32 <= model.config.max_position_embeddings
            gen=model.generate(**inputs,do_sample=False,max_new_tokens=32,pad_token_id=tok.pad_token_id)
            for s,prompt,mask,seq in zip(batch,prompts,inputs.attention_mask,gen):
                ids=seq[inputs.input_ids.shape[1]:].tolist()
                ids=ids[:next((j+1 for j,t in enumerate(ids) if t in stop),len(ids))]
                answer=tok.decode(ids,skip_special_tokens=True).strip()
                em,f1=common.metrics(answer,s['gold'])
                f.write(json.dumps(dict(id=s['id'],domain=s['domain'],answer=answer,em=em,f1=f1,input=int(mask.sum()),output=len(ids),prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()),ensure_ascii=False)+'\n')
                done[method][s['id']]=1
            f.flush();os.fsync(f.fileno())
            nq+=len(batch)

# Rueda: todas las politicas avanzan el mismo tramo antes de pasar al siguiente.
stopped=False
for k in range(0,a.limit,a.chunk):
    sel=rows[k:k+a.chunk]
    for m in methods:
        do(m,sel)
        el=time.time()-t0
        json.dump(dict(tramo=[k,k+len(sel)],method=m,elapsed=el,preguntas=nq,
                       s_por_pregunta=el/max(1,nq),
                       minimo_comun=min(len(v) for v in done.values())),
                  open(os.path.join(out,'progress.json'),'w'))
        if time.time()-t0 > a.budget:
            print('PRESUPUESTO AGOTADO en tramo',k,'metodo',m,flush=True); stopped=True; break
    if stopped: break
    print('tramo completo hasta',k+len(sel),round(time.time()-t0,1),'s',round((time.time()-t0)/max(1,nq),3),'s/preg',flush=True)
print('FIN',round(time.time()-t0,1),'s; generadas',nq,'; minimo comun',min(len(v) for v in done.values()),flush=True)
